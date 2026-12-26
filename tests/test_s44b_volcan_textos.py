"""S44b: lo que afirma la vista de un volcán, sólo si se miró."""
from datetime import datetime, timedelta, timezone

import pytest

AHORA = datetime(2026, 12, 26, 3, 30, tzinfo=timezone.utc)


# ── Calor nocturno: la vara no ve la nube baja ──────────────────────────────

@pytest.mark.parametrize("estado", ["encendido", "bajo_limite"])
def test_el_calor_nocturno_no_dice_que_el_crater_estaba_a_la_vista(estado):
    from dashboard.map_helpers import estado_calor_nocturno
    e = estado_calor_nocturno({"estado": estado, "n_visibles": 12,
                               "n_sobre_umbral": 0, "vrp_max_mw": 0.0})
    texto = f"{e['titulo']} {e['detalle']}"
    assert "visible" not in texto and "a la vista" not in texto
    assert "sin nube fría" in texto and "12 cuadros" in texto


def test_bajo_el_limite_avisa_de_la_nube_baja():
    from dashboard.map_helpers import estado_calor_nocturno
    e = estado_calor_nocturno({"estado": "bajo_limite", "n_visibles": 12})
    assert "nube baja" in e["detalle"]
    assert not e["titulo"].startswith("Sin calor")
