import logging

from homeassistant.components.modbus import async_get_unit
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError
from homeassistant.helpers import entity_registry as er
from modbus_connection import ModbusTcpParams

from .const import (
    CONF_HOST,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_UNIT_ID,
    DOMAIN,
    MIN_SCAN_INTERVAL,
    SCAN_INTERVAL,
)
from .coordinator import PoolTechnologieConfigEntry, PoolTechnologieCoordinator
from .options_helper import get_option
from .pool_technologie_modbus import PoolTechnologieDevice

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor", "number", "binary_sensor", "switch"]


async def async_migrate_entry(hass: HomeAssistant, entry: PoolTechnologieConfigEntry) -> bool:
    """Met à jour une entrée créée par une version précédente.

    Home Assistant refuse lui-même une entrée de version majeure plus récente ;
    une version mineure plus récente reste compatible et se charge telle quelle.
    """
    if entry.minor_version < 2:
        # 1.2 : les identifiants des capteurs ne contenaient pas l'entrée, ceux
        # d'un second électrolyseur étaient donc ignorés. On les préfixe, en
        # gardant l'entity_id et l'historique de chaque capteur.
        prefix = f"{entry.entry_id}_"

        @callback
        def _prefix(entity: er.RegistryEntry) -> dict[str, str] | None:
            if entity.domain != "sensor" or entity.unique_id.startswith(prefix):
                return None
            return {"new_unique_id": prefix + entity.unique_id}

        await er.async_migrate_entries(hass, entry.entry_id, _prefix)
        hass.config_entries.async_update_entry(entry, minor_version=2)
        _LOGGER.debug("Entrée %s migrée en version 1.2", entry.title)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: PoolTechnologieConfigEntry) -> bool:
    # La connexion appartient au modbus de Home Assistant, partagée avec tout ce
    # qui joint la même passerelle par lui ; il la rouvre à la requête suivante
    # quand elle tombe, et la ferme quand le dernier détenteur se décharge.
    try:
        unit = async_get_unit(
            hass,
            entry,
            ModbusTcpParams(host=entry.data[CONF_HOST], port=entry.data[CONF_PORT]),
            entry.data[CONF_UNIT_ID],
        )
    except HomeAssistantError as err:
        # La passerelle est déjà utilisée avec d'autres paramètres de liaison.
        raise ConfigEntryNotReady(str(err)) from err

    scan_interval = get_option(entry, CONF_SCAN_INTERVAL, SCAN_INTERVAL)
    # Enregistré avant que l'assistant ne le refuse : à 0, plus aucune lecture
    # périodique ; en négatif, des lectures en continu.
    if scan_interval < MIN_SCAN_INTERVAL:
        _LOGGER.warning(
            "Intervalle de rafraîchissement invalide (%s s), remplacé par %s s : "
            "corrigez-le dans les options de l'intégration",
            scan_interval,
            SCAN_INTERVAL,
        )
        scan_interval = SCAN_INTERVAL
    coordinator = PoolTechnologieCoordinator(
        hass, entry, PoolTechnologieDevice(unit), scan_interval
    )
    entry.runtime_data = coordinator

    # Les entités déclarent leurs champs en s'ajoutant : la première lecture
    # vient après, en arrière-plan. Électrolyseur injoignable (pompe coupée la
    # nuit), le démarrage de Home Assistant n'attend pas son délai de connexion.
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_create_background_task(
        hass, coordinator.async_refresh(), f"{DOMAIN} première lecture"
    )

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: PoolTechnologieConfigEntry) -> None:
    """Recharge l'intégration quand les options changent (ex: régulation ORP)."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: PoolTechnologieConfigEntry) -> bool:
    # Rien à fermer : le modbus de Home Assistant libère la connexion.
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
