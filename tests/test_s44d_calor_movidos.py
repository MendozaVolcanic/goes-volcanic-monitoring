"""La serie de calor nocturno no mezcla noches medidas en dos lugares distintos."""
import copy
import json
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

from scripts import build_calor_nocturno as S
from src.volcanos import get_volcano

AHORA = datetime(2026, 12, 26, 12, 0, tzinfo=timezone.utc)
T = "2026-12-26T04:00Z"
NOMBRES = ("Corcovado", "Tatara-San Pedro", "Lascar")
VOLS = [get_volcano(n) for n in NOMBRES]


def _serie(**extra):
    return {"cuadros": {T: {n: [0.0, 280.0, 0] for n in NOMBRES}}, "sin_granulo": [],
            "ultimo_cuadro_utc": T, **extra}


def _correr(serie, vols=VOLS):
    return S.actualizar(copy.deepcopy(serie), AHORA, vols, None, presupuesto=0)


def test_serie_sin_registro_de_lugar_suelta_los_dos_que_se_movieron():
    s = _correr(_serie())
    assert set(s["cuadros"][T]) == {"Lascar"}


def test_la_segunda_corrida_no_vuelve_a_botar_lo_ya_remedido(tmp_path):
    s = _correr(_serie())
    s["cuadros"][T]["Corcovado"] = [0.0, 279.0, 0]
    S.guardar(s, tmp_path / "c.json")
    leida = S.cargar(tmp_path / "c.json")
    assert "Corcovado" in _correr(leida)["cuadros"][T]


def test_un_cambio_de_coordenada_o_de_cota_bota_solo_ese_volcan():
    s = _correr(_serie(sitios=S._coordenadas(VOLS)))
    assert set(s["cuadros"][T]) == set(NOMBRES)
    for cambio in ({"lon": VOLS[2].lon - 0.1}, {"elevation": VOLS[2].elevation - 3000}):
        movido = [*VOLS[:2], replace(VOLS[2], **cambio)]
        assert set(_correr(s, movido)["cuadros"][T]) == set(NOMBRES[:2]), cambio


def test_un_ajuste_que_no_cambia_los_pixeles_conserva_las_noches():
    s = _correr(_serie(sitios=S._coordenadas(VOLS)))
    ajustado = [*VOLS[:2], replace(VOLS[2], elevation=VOLS[2].elevation + 1)]
    r = _correr(s, ajustado)
    assert "Lascar" in r["cuadros"][T]
    assert r["sitios"]["Lascar"][2] == VOLS[2].elevation + 1


def test_la_serie_real_pasa_por_el_descarte_sin_perder_a_los_demas():
    real = json.loads((Path(__file__).parents[1] / "data" / "calor_nocturno.json")
                      .read_text(encoding="utf-8"))
    real.pop("sitios", None)
    n = {k: set(v) for k, v in real["cuadros"].items()}
    s = S.descartar_movidos({**real}, S.volcanes_catalogo())
    for k, antes in n.items():
        assert set(s["cuadros"][k]) == antes - set(S.MOVIDOS_SIN_REGISTRO)
