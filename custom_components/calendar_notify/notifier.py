"""Legge i calendari e, quando un evento inizia, lo notifica su Google, Alexa e push."""
from __future__ import annotations

from datetime import datetime, timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util, slugify

from .const import (
    CONF_ALEXA,
    CONF_ALTRI,
    CONF_CALENDARI,
    CONF_GOOGLE,
    CONF_PUSH,
    CONF_TTS,
    DOMAIN,
    GIORNI,
    ORA_TUTTO_IL_GIORNO,
    TOLLERANZA,
    VERSION,
)

_LOGGER = logging.getLogger(__name__)


class CalendarNotifier:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.conf = {**entry.data, **entry.options}
        self.attivo = {"google": True, "alexa": True, "push": True}
        self.eventi: list[dict] = []
        self._per_calendario: dict[str, list[dict]] = {}
        self._fatti: dict[str, str] = {}
        self._store: Store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.annunciati")
        self._listeners: set = set()
        self._unsubs: list = []
        self.device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="DomHouse.it",
            model="Calendar Notify",
            sw_version=VERSION,
            entry_type=DeviceEntryType.SERVICE,
        )

    # ---------------------------------------------------------------- avvio
    async def async_start(self) -> None:
        self._fatti = await self._store.async_load() or {}
        self._unsubs = [
            async_track_time_change(self.hass, self._ogni_minuto, second=0),
            async_track_state_change_event(
                self.hass, self.conf[CONF_CALENDARI], self._calendario_cambiato
            ),
            async_at_started(self.hass, self._avviato),
        ]

    @callback
    def stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs = []

    async def _avviato(self, _hass) -> None:
        await self.async_leggi()
        await self.async_controlla()

    async def _calendario_cambiato(self, _event) -> None:
        await self.async_leggi()
        await self.async_controlla()

    async def _ogni_minuto(self, now: datetime) -> None:
        await self.async_controlla()
        if now.minute % 5 == 3:
            await self.async_leggi()
        self._aggiorna_entita()

    @callback
    def ascolta(self, cb):
        self._listeners.add(cb)
        return lambda: self._listeners.discard(cb)

    @callback
    def _aggiorna_entita(self) -> None:
        for cb in list(self._listeners):
            cb()

    # ---------------------------------------------------------------- lettura
    async def async_leggi(self) -> None:
        inizio = dt_util.start_of_local_day()
        for cal in self.conf[CONF_CALENDARI]:
            try:
                risposta = await self.hass.services.async_call(
                    "calendar",
                    "get_events",
                    {
                        "entity_id": cal,
                        "start_date_time": inizio.isoformat(),
                        "end_date_time": (inizio + timedelta(days=GIORNI)).isoformat(),
                    },
                    blocking=True,
                    return_response=True,
                )
                self._per_calendario[cal] = [
                    self._evento(cal, e) for e in risposta[cal]["events"]
                ]
            except Exception as err:  # noqa: BLE001 - calendario offline: resta l'ultima lettura
                _LOGGER.warning("Lettura di %s non riuscita: %s", cal, err)
        self.eventi = sorted(
            (e for lista in self._per_calendario.values() for e in lista),
            key=lambda e: e["inizio"],
        )
        self._aggiorna_entita()

    @staticmethod
    def _evento(cal: str, e: dict) -> dict:
        tutto_il_giorno = "T" not in e["start"]

        def data(testo: str) -> datetime:
            if "T" in testo:
                return dt_util.as_local(dt_util.parse_datetime(testo))
            return dt_util.start_of_local_day(dt_util.parse_date(testo))

        inizio = data(e["start"])
        return {
            "titolo": (e.get("summary") or "Evento").strip(),
            "inizio": inizio,
            "fine": data(e["end"]),
            "tutto_il_giorno": tutto_il_giorno,
            "luogo": (e.get("location") or "").strip(),
            "calendario": cal,
            "annuncio": (
                inizio.replace(hour=ORA_TUTTO_IL_GIORNO.hour, minute=ORA_TUTTO_IL_GIORNO.minute)
                if tutto_il_giorno
                else inizio
            ),
        }

    def prossimi(self) -> list[dict]:
        now = dt_util.now()
        return [e for e in self.eventi if e["fine"] > now]

    # ---------------------------------------------------------------- annuncio
    async def async_controlla(self) -> None:
        now = dt_util.now()
        da_dire = []
        for e in self.eventi:
            chiave = f"{e['calendario']}|{e['titolo']}|{e['inizio'].isoformat()}"
            if e["annuncio"] <= now < e["annuncio"] + TOLLERANZA and chiave not in self._fatti:
                self._fatti[chiave] = now.isoformat()
                da_dire.append(e["titolo"])
        if not da_dire:
            return
        limite = now - timedelta(days=2)
        self._fatti = {
            k: v for k, v in self._fatti.items() if dt_util.parse_datetime(v) > limite
        }
        await self._store.async_save(self._fatti)
        # eventi alla stessa ora: un solo messaggio, così le voci non si accavallano
        await self.async_notifica(". ".join(da_dire))

    def servizi_push(self) -> list[str]:
        registro = dr.async_get(self.hass)
        servizi = []
        for dev_id in self.conf.get(CONF_PUSH, []):
            dev = registro.async_get(dev_id)
            if dev and dev.name:
                servizi.append(f"mobile_app_{slugify(dev.name)}")
        servizi += [
            s.strip().removeprefix("notify.") for s in self.conf.get(CONF_ALTRI, []) if s.strip()
        ]
        return list(dict.fromkeys(servizi))

    async def async_notifica(self, messaggio: str) -> None:
        if self.attivo["push"]:
            for servizio in self.servizi_push():
                await self._chiama(
                    "notify", servizio, {"title": "📅 Calendar Notify 📅", "message": messaggio}
                )
        if self.attivo["google"] and self.conf.get(CONF_GOOGLE) and self.conf.get(CONF_TTS):
            await self._chiama(
                "tts",
                "speak",
                {
                    "entity_id": self.conf[CONF_TTS],
                    "media_player_entity_id": self.conf[CONF_GOOGLE],
                    "message": messaggio,
                },
            )
        if self.attivo["alexa"] and self.conf.get(CONF_ALEXA):
            await self._chiama(
                "notify",
                "alexa_media",
                {
                    "target": self.conf[CONF_ALEXA],
                    "message": messaggio,
                    "data": {"type": "announce", "method": "spoken"},
                },
            )

    async def _chiama(self, dominio: str, servizio: str, dati: dict) -> None:
        """Se un canale non risponde gli altri partono comunque."""
        try:
            await self.hass.services.async_call(dominio, servizio, dati, blocking=False)
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Notifica con %s.%s non riuscita: %s", dominio, servizio, err)
