# ════════════════════════════════════════════════════════════════════
# FICHA SDA · ash_detection.py  ·  SDA: Monitoreo Volcánico GOES-19 · ID: SDA-GOES-01
# Objetivo      : detectar píxeles con ceniza volcánica para apoyar la evaluación de alerta (decisión final humana)
# Lógica        : la ceniza silicatada absorbe MÁS a 11 que a 12 µm (absorción inversa), lo contrario que el hielo
# Modelo/método : regla determinística: BTD(11,2 − 12,3 µm) < −1 K con BT(11,2) > 200 K. Sin prueba con 8,4 µm (dic-2026)
# Datos entrada : temperaturas de brillo GOES-19 ABI (NOAA, dominio público), SIN datos personales
# Variables     : BTD split-window (decide), BT mínima 200 K (filtra espacio y topes muy fríos)
# Limitaciones  : falsos positivos por cirros y nieve (30-60 % en invierno chileno); no ve plumas opacas o con
#                 mucho hielo (la BTD queda cerca de 0: Láscar 2022, Fuego 2018, Sangay 2020); no ve las plumas
#                 diarias de 1-2 km de Chillán; no detecta gas/SO₂
# Refs/datos    : Prata 1989; ATBD GOES-R VolAsh v3.0 (su prueba con 8,5 µm es en espacio β con cielo claro
#                 modelado, no la suma de BTD que se quitó); control positivo S39 (25 erupciones)
# Ficha completa: docs/FICHA_SDA_GOES.md (§A.1)
# ════════════════════════════════════════════════════════════════════
"""Detección de ceniza volcánica mediante BTD split-window.

Implementa la técnica clásica de Prata (1989) adaptada para ABI GOES-R.
La ceniza volcánica (silicatos) produce un BTD negativo entre 11.2um y 12.3um,
mientras que nubes de hielo/agua producen BTD positivo.

Por qué no hay prueba con 8,4 µm (dic-2026). Hasta esta corrección,
`detect_ash_enhanced` exigía además (BT8,4 − BT11,2) + (BT12,3 − BT11,2) < 0,
o sea 8,4 µm al menos 1 K más frío que 11,2 µm. La fórmula entró en el primer
commit sin referencia. El control positivo de S39 (25 erupciones con altura
conocida, docs/own_volcat/s39_control_positivo/) mostró que borraba la ceniza
de las plumas grandes: en ellas 8,4 µm sale igual o más tibio que 11,2 µm
(mediana +4,4 K en La Soufrière 2021) y el detector no marcó un píxel ni en las
de más de 6 km. Ninguna fuente revisada la sostiene: la prueba con 8,5 µm del
ATBD GOES-R VolAsh v3.0 (§3.4.2.4.1, Tabla 5) trabaja con β(8,5/11) y β(12/11)
contra un cielo claro modelado por píxel y acepta ceniza con β(8,5/11) de 0,8
a 10, sin pedir que 8,5 µm esté más frío; Piñón Juárez et al. 2024 (GOES-16,
Popocatépetl) usa BT8,4 − BT10,3 > 0, el signo contrario. Sin un RTM de cielo
claro la del ATBD no se reproduce, así que se quitó la prueba y queda la BTD
con su límite declarado (ficha §A.1).

Ref:
    - Prata, A.J. (1989). Observations of volcanic ash clouds using AVHRR-2.
      Int. J. Remote Sensing, 10(4-5), 751-761.
    - GOES-R ATBD for Volcanic Ash, Version 3.0, July 2012.
"""

import numpy as np
import xarray as xr

from src.config import BTD_ASH_THRESHOLD, BTD_MIN_TEMP


def compute_btd_split_window(
    bt14: xr.DataArray,
    bt15: xr.DataArray,
) -> xr.DataArray:
    """Calcular BTD split-window: BT(11.2um) - BT(12.3um).

    Interpretación:
        BTD > 0  → nubes meteorológicas (hielo/agua)
        BTD < 0  → posible ceniza volcánica (silicatos)
        BTD << 0 → ceniza volcánica probable

    Args:
        bt14: BT banda 14 (11.2 um) en K
        bt15: BT banda 15 (12.3 um) en K

    Returns:
        DataArray con BTD en Kelvin.
    """
    btd = bt14 - bt15
    btd.attrs = {
        "long_name": "Split-Window BTD (11.2 - 12.3 um)",
        "units": "K",
        "ash_threshold": BTD_ASH_THRESHOLD,
    }
    return btd


def detect_ash_basic(
    bt14: xr.DataArray,
    bt15: xr.DataArray,
) -> xr.DataArray:
    """Detección básica de ceniza: BTD split-window + filtro de temperatura.

    Criterios:
        1. BT(11.2) > 200 K (filtrar pixeles demasiado fríos / espacio)
        2. BT(11.2) - BT(12.3) < -1.0 K (señal de ceniza)

    Returns:
        DataArray booleano (True = posible ceniza).
    """
    btd = bt14 - bt15
    mask = (btd < BTD_ASH_THRESHOLD) & (bt14 > BTD_MIN_TEMP)
    mask.attrs = {
        "long_name": "Volcanic Ash Detection (basic BTD)",
        "method": "split-window",
        "btd_threshold": BTD_ASH_THRESHOLD,
        "min_temp": BTD_MIN_TEMP,
    }
    return mask


def compute_ash_confidence(
    bt14: xr.DataArray,
    bt15: xr.DataArray,
) -> xr.DataArray:
    """Nivel de la señal de ceniza en la BTD split-window (0-2).

    Niveles:
        0 = sin señal
        1 = señal débil (−1,0 K ≤ BTD < −0,5 K): no pasa el umbral de Prata
        2 = candidato a ceniza (BTD < −1,0 K): lo mismo que `detect_ash_basic`

    No hay nivel 3. El que había ("alta confianza", BTD + prueba con 8,4 µm)
    no lo alcanzó ningún píxel de pluma de las 5 erupciones grandes de S39; lo
    pasaban sobre todo píxeles con la firma de superficie despejada. Un nivel 2 NO confirma ceniza: cirros y nieve dan la
    misma BTD, y se lee junto al Ash RGB.

    Returns:
        DataArray int8 con valores 0-2.
    """
    btd = bt14 - bt15
    temp_ok = bt14 > BTD_MIN_TEMP

    confidence = xr.zeros_like(bt14, dtype=np.int8)
    confidence = confidence.where(~(temp_ok & (btd < -0.5)), 1)
    confidence = confidence.where(~(temp_ok & (btd < BTD_ASH_THRESHOLD)), 2)
    confidence.attrs = {
        "long_name": "Ash signal level (split-window BTD)",
        "flag_values": "0=none, 1=weak (-1<=BTD<-0.5 K), 2=candidate (BTD<-1 K)",
    }
    return confidence
