"""Sensore con il prossimo evento (usato anche dalla card)."""
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers import entity_registry as er

from .const import CONF_CALENDARI, DOMAIN


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities([ProssimoEvento(entry)])


class ProssimoEvento(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_name = "Prossimo evento"
    _attr_icon = "mdi:calendar-arrow-right"
    _unrecorded_attributes = frozenset({"eventi", "calendari", "interruttori"})

    def __init__(self, entry) -> None:
        self._entry = entry
        self._notifier = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_prossimo_evento"
        self._attr_device_info = self._notifier.device_info

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._notifier.ascolta(self.async_write_ha_state))

    @property
    def native_value(self) -> str:
        eventi = self._notifier.prossimi()
        return eventi[0]["titolo"][:255] if eventi else "Nessun evento"

    @property
    def extra_state_attributes(self) -> dict:
        registro = er.async_get(self.hass)
        return {
            "eventi": [
                {
                    "titolo": e["titolo"],
                    "inizio": e["inizio"].isoformat(),
                    "fine": e["fine"].isoformat(),
                    "tutto_il_giorno": e["tutto_il_giorno"],
                    "luogo": e["luogo"],
                    "calendario": e["calendario"],
                    "annuncio": e["annuncio"].isoformat(),
                }
                for e in self._notifier.prossimi()[:40]
            ],
            "calendari": self._notifier.conf[CONF_CALENDARI],
            "interruttori": {
                c: registro.async_get_entity_id(
                    "switch", DOMAIN, f"{self._entry.entry_id}_notifica_{c}"
                )
                for c in ("google", "alexa", "push")
            },
        }
