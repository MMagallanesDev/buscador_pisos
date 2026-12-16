"""Unifica los nombres de zona: cada portal llama a los barrios de Badajoz a su manera."""

# Nombre de pisos.com (o variante) -> nombre que usan Fotocasa y Habitaclia.
_ALIASES = {
    "Avenida de Elvas-Campus": "Avenida Elvas",
    "Centro Histórico": "Casco Antiguo",
    "Cerro Reyes": "Cerro de Reyes",
    "Golf Guadiana-Cerro Gordo": "Golf Guadiana",
    "Huerta Rosales-Valdepasillas": "Valdepasillas - La Paz - Huerta Rosales",
    "Las Vaguadas-Carretera de Valverde": "Las Vaguadas",
    "Los Montitos-Carretera de Sevilla": "Carretera de Sevilla - Los Montitos",
    "Maria Auxiliadora - Barriada de Llera": "María Auxiliadora - Barriada de Llera",
    "María Auxiliadora-Barriada de Llera": "María Auxiliadora - Barriada de Llera",
    "San Roque-Ronda Norte": "San Roque - Ronda Norte",
    "Santa Marina-La Paz": "Santa Marina",
    "San Fernando-Estación": "La Estación",
    "Poblados Norte": "Pedanías de Badajoz",
    # Nombres de yaencontre
    "Casco Antiguo - Centro": "Casco Antiguo",
    "Huerta Rosales - Valdepasillas": "Valdepasillas - La Paz - Huerta Rosales",
    "Santa Marina - La Paz": "Santa Marina",
    "Maria Auxiliadora - Barriada LLera": "María Auxiliadora - Barriada de Llera",
    "Avda. Elvas": "Avenida Elvas",
    "San Roque - Ronda norte": "San Roque - Ronda Norte",
    "Badajoz Capital": None,  # no dice nada: la web muestra "Badajoz"
}


def normalize_zone(zone):
    zone = " ".join((zone or "").split())
    if not zone:
        return None
    return _ALIASES.get(zone, zone)
