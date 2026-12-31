"""Configurazione: una sola schermata."""
from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector as s

from .const import (
    CONF_ALEXA,
    CONF_ALTRI,
    CONF_CALENDARI,
    CONF_GOOGLE,
    CONF_NOME,
    CONF_PUSH,
    CONF_TTS,
    DOMAIN,
)


def _campi(v: dict) -> dict:
    def entita(dominio, multiple=True):
        return s.EntitySelector(s.EntitySelectorConfig(domain=dominio, multiple=multiple))

    return {
        vol.Optional(CONF_CALENDARI, description={"suggested_value": v.get(CONF_CALENDARI, [])}): entita("calendar"),
        vol.Optional(CONF_GOOGLE, description={"suggested_value": v.get(CONF_GOOGLE, [])}): entita("media_player"),
        vol.Optional(
            CONF_TTS, description={"suggested_value": v.get(CONF_TTS)}
        ): entita("tts", False),
        vol.Optional(CONF_ALEXA, description={"suggested_value": v.get(CONF_ALEXA, [])}): entita("media_player"),
        vol.Optional(CONF_PUSH, description={"suggested_value": v.get(CONF_PUSH, [])}): s.DeviceSelector(
            s.DeviceSelectorConfig(integration="mobile_app", multiple=True)
        ),
        vol.Optional(CONF_ALTRI, description={"suggested_value": v.get(CONF_ALTRI, [])}): s.SelectSelector(
            s.SelectSelectorConfig(options=[], multiple=True, custom_value=True)
        ),
    }


def _errori(dati: dict) -> dict:
    errori = {}
    if not dati.get(CONF_CALENDARI):
        errori[CONF_CALENDARI] = "nessun_calendario"
    if dati.get(CONF_GOOGLE) and not dati.get(CONF_TTS):
        errori[CONF_TTS] = "manca_tts"
    return errori


class CalendarNotifyConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errori = {}
        if user_input is not None and not (errori := _errori(user_input)):
            dati = dict(user_input)
            return self.async_create_entry(title=dati.pop(CONF_NOME), data=dati)
        v = user_input or {}
        if CONF_TTS not in v and (motori := self.hass.states.async_entity_ids("tts")):
            v = {**v, CONF_TTS: motori[0]}
        schema = {vol.Required(CONF_NOME, default=v.get(CONF_NOME, "Calendar Notify")): str}
        return self.async_show_form(
            step_id="user", data_schema=vol.Schema({**schema, **_campi(v)}), errors=errori
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return CalendarNotifyOptionsFlow()


class CalendarNotifyOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        errori = {}
        if user_input is not None and not (errori := _errori(user_input)):
            # un campo svuotato non arriva: va azzerato, altrimenti resta il valore iniziale
            vuoti = {CONF_GOOGLE: [], CONF_TTS: None, CONF_ALEXA: [], CONF_PUSH: [], CONF_ALTRI: []}
            return self.async_create_entry(title="", data={**vuoti, **user_input})
        v = user_input or {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(
            step_id="init", data_schema=vol.Schema(_campi(v)), errors=errori
        )
