"""I tre interruttori: Google, Alexa, Push."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.restore_state import RestoreEntity

CANALI = [
    ("google", "Notifica Google", "mdi:google-assistant"),
    ("alexa", "Notifica Alexa", "mdi:speaker"),
    ("push", "Notifica Push", "mdi:cellphone-message"),
]


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities(CanaleSwitch(entry, *c) for c in CANALI)


class CanaleSwitch(SwitchEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry, canale, nome, icona) -> None:
        self._notifier = entry.runtime_data
        self._canale = canale
        self._attr_name = nome
        self._attr_icon = icona
        self._attr_unique_id = f"{entry.entry_id}_notifica_{canale}"
        self._attr_device_info = self._notifier.device_info

    async def async_added_to_hass(self) -> None:
        if (stato := await self.async_get_last_state()) and stato.state in ("on", "off"):
            self._notifier.attivo[self._canale] = stato.state == "on"

    @property
    def is_on(self) -> bool:
        return self._notifier.attivo[self._canale]

    async def async_turn_on(self, **kwargs) -> None:
        self._notifier.attivo[self._canale] = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs) -> None:
        self._notifier.attivo[self._canale] = False
        self.async_write_ha_state()
