"""System-language labels for native HA calendar events.

The dashboard separately localizes structured metadata per user. These
short labels must match the corresponding source dashboard catalog keys.
"""
LEG_LABELS = {
    "da": {"outbound": "Udrejse", "return": "Returrejse"},
    "de": {"outbound": "Hinfahrt", "return": "Rückfahrt"},
    "en": {"outbound": "Outbound", "return": "Return"},
    "es": {"outbound": "Ida", "return": "Regreso"},
    "fr": {"outbound": "Aller", "return": "Retour"},
    "it": {"outbound": "Andata", "return": "Ritorno"},
    "nb": {"outbound": "Utreise", "return": "Retur"},
    "sv": {"outbound": "Utresa", "return": "Returresa"},
}


def leg_label(language, leg):
    primary = (language or "en").strip().lower().replace("_", "-").split("-", 1)[0]
    if primary in ("nn", "no"):
        primary = "nb"
    return LEG_LABELS.get(primary, LEG_LABELS["en"])[leg]
