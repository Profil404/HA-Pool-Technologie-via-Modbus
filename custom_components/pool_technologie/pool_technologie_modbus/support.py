"""Modèles connus et statut de chaque champ par modèle.

Le mapping Modbus est le même d'un modèle à l'autre d'après le forum HACF
(https://forum.hacf.fr/t/electrolyseur-pool-technologie-via-le-port-rs485-justsalt-ibaregul-duo/),
mais tous les registres n'ont pas été vérifiés sur tous les modèles :

- ``CONFIRMED`` : vérifié sur ce modèle ;
- ``UNSUPPORTED`` : vérifié non fonctionnel sur ce modèle ;
- ``UNTESTED`` : pas encore vérifié (le cas par défaut).
"""

from __future__ import annotations

from enum import Enum, StrEnum


class Model(StrEnum):
    """Les modèles connus ; la valeur est la clé enregistrée en configuration."""

    IBASEL_DUO = "ibasel_duo"
    WATERAIR_SALT_GOLD_DUO = "waterair_salt_gold_duo"
    POOLSQUAD_UV = "poolsquad_uv"
    JUST_SALT_PRO = "just_salt_pro"
    RACER = "racer"
    SERENE_DUO = "serene_duo"


MODEL_NAMES: dict[Model, str] = {
    Model.IBASEL_DUO: "Ibiza iBasel Duo",
    Model.WATERAIR_SALT_GOLD_DUO: "WaterAir Salt Gold Duo",
    Model.POOLSQUAD_UV: "Poolsquad UV",
    Model.JUST_SALT_PRO: "Just Salt Pro",
    Model.RACER: "Racer",
    Model.SERENE_DUO: "SERENE DUO",
}


class Support(Enum):
    """Le statut d'un champ sur un modèle."""

    CONFIRMED = "confirmed"
    UNTESTED = "untested"
    UNSUPPORTED = "unsupported"


ALL_MODELS = frozenset(Model)

# SERENE DUO (boulaya66, issue #15 : tableau V3 et relevés du 26/05 au 05/11,
# comparés à ePool). Ajouté après les autres modèles : il n'est confirmé que
# champ par champ, jamais d'office par ``ALL_MODELS``.
_SERENE = frozenset({Model.SERENE_DUO})
_ALL_BUT_SERENE = ALL_MODELS - _SERENE

# Diagnostics cellule (heures de fonctionnement 4463 ; l'inversion 4170 a son
# propre statut plus bas).
# L'iBasel Duo est exclu : l'iBaRegul (boîtier de régulation) ne remonte pas ces
# données depuis l'iBaSel (boîtier séparé qui pilote la cellule).
_CELL_DIAGNOSTICS_CONFIRMED = frozenset({Model.POOLSQUAD_UV, Model.JUST_SALT_PRO})
_CELL_DIAGNOSTICS_UNSUPPORTED = frozenset({Model.IBASEL_DUO})

_CONFIRMED: dict[str, frozenset[Model]] = {
    # SERENE DUO : pH, température et sel conformes à ePool sur les relevés.
    "ph": ALL_MODELS,
    "water_temperature": ALL_MODELS,
    "salt": ALL_MODELS,
    # SERENE DUO sans sonde ORP : ORP non vérifiable.
    "orp": _ALL_BUT_SERENE,
    # SERENE DUO : lecture jugée bonne par boulaya66 (11/11), écriture non essayée.
    "reported_pool_volume": ALL_MODELS,
    "reported_ph_setpoint": ALL_MODELS,
    "reported_orp_setpoint": _ALL_BUT_SERENE,
    "ph_setpoint": _ALL_BUT_SERENE,
    "orp_setpoint": _ALL_BUT_SERENE,
    # Même mapping que la consigne pH, confirmé sur tous les modèles. SERENE
    # DUO : écriture essayée avec Modpoll et vérifiée dans ePool (16/11).
    "ph_corrector_concentration": ALL_MODELS,
    # SERENE DUO : démarrage, pause et arrêt essayés avec Modpoll (06/11) ;
    # l'état (4188 > 0 et drapeau levé) correspond à ePool sur les 7 relevés.
    "boost_remaining": ALL_MODELS,
    "boost_flag": ALL_MODELS,
    # SERENE DUO : écriture non essayée.
    "ph_regulation": _ALL_BUT_SERENE,
    # Poolsquad UV (Pierre_Brdn) et Racer (nadlio, issue #4).
    "cell_voltage": frozenset({Model.POOLSQUAD_UV, Model.RACER}),
    # Racer (nadlio, issue #4) et Poolsquad UV (pierrebaridon63, issue #8).
    "cell_current": frozenset({Model.POOLSQUAD_UV, Model.RACER}),
    "cell_power": frozenset({Model.POOLSQUAD_UV, Model.RACER}),
    # Poolsquad UV (cedricrosse, issue #13) : 100 volet ouvert, 20 volet fermé,
    # pour une consigne à 100. SERENE DUO (boulaya66, issue #15) : égal à la
    # consigne (80), 125 en boost et 0 production arrêtée, comme ePool sur les
    # 7 relevés.
    "actual_production": frozenset({Model.POOLSQUAD_UV, Model.SERENE_DUO}),
    # Poolsquad UV (pierrebaridon63, issue #9), valeurs identiques à l'appli.
    "electrolysis_ratio": frozenset({Model.POOLSQUAD_UV}),
    "uv_ratio": frozenset({Model.POOLSQUAD_UV}),
    "operating_hours": _CELL_DIAGNOSTICS_CONFIRMED,
    # Non confirmé : sur plusieurs modèles (SERENE S4 DUO, WaterAir, Premium Pro),
    # la valeur brute est les heures × 256, alors que l'intégration lit et écrit
    # les heures directement (issue #15). Aucun modèle n'est confirmé pour l'instant.
    "cell_inversion_interval": frozenset(),
    # Poolsquad UV (Pierre_Brdn) et Racer (nadlio, issue #4).
    "electrolysis_setpoint": frozenset({Model.POOLSQUAD_UV, Model.RACER}),
    # Just Salt Pro (Locodice67, PR #5) et Poolsquad UV en écriture
    # (pierrebaridon63, issue #8).
    "pool_volume": frozenset({Model.POOLSQUAD_UV, Model.JUST_SALT_PRO}),
}

_UNSUPPORTED: dict[str, frozenset[Model]] = {
    # L'iBaRegul Duo ne communique pas cette donnée depuis l'iBaSel : registre
    # à 0 en permanence, confirmé par test.
    "cell_voltage": frozenset({Model.IBASEL_DUO}),
    "operating_hours": _CELL_DIAGNOSTICS_UNSUPPORTED,
    # SERENE DUO : heures × 256, l'intégration lirait et écrirait les heures
    # directement (issue #15).
    "cell_inversion_interval": _CELL_DIAGNOSTICS_UNSUPPORTED | _SERENE,
    # SERENE DUO : à 0 sur les 7 relevés, dont 6 cellule en marche.
    "electrolysis_ratio": _SERENE,
    "uv_ratio": _SERENE,
    # Registre figé quelle que soit la valeur écrite sur l'iBasel Duo, confirmé
    # par test direct.
    "electrolysis_setpoint": frozenset({Model.IBASEL_DUO}),
}


def support(model: str, field: str) -> Support:
    """Le statut de ``field`` sur ``model``.

    Lève ``ValueError`` pour un modèle inconnu et ``KeyError`` pour un champ
    inconnu.
    """
    known = Model(model)
    if field not in _CONFIRMED:
        raise KeyError(field)
    if known in _UNSUPPORTED.get(field, ()):
        return Support.UNSUPPORTED
    if known in _CONFIRMED[field]:
        return Support.CONFIRMED
    return Support.UNTESTED
