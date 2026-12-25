"""Tests del guard de frescura de la serie FRP pre-cocinada (audit ago-2026).

Por qué importa (SDA): el cron `frp_timeline.yml` actualiza data/frp_timeline.json
cada 10 min en `main`, pero el deploy de HF es un snapshot. Antes de este fix la
vista leía SOLO el archivo local congelado, así que el panel mostraba el pulso
térmico del día del último deploy — y una serie de semanas atrás con 0 MW se
presentaba como "✅ Calma térmica", que para un guardia significa "no hay actividad".

`_frp_age_hours` es la pieza que decide si el dato sirve para afirmar calma. Es
pura (solo lee `last_updated_utc` del dict) y se testea sin red.
"""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from dashboard.views.heatmap_actividad import FRP_STALE_HOURS, _frp_age_hours


def _iso(hours_ago: float, suffix: str = "Z") -> str:
    ts = datetime.now(timezone.utc) - timedelta(hours=hours_ago)
    return ts.replace(microsecond=0).isoformat().replace("+00:00", "") + suffix


def test_age_reciente_no_es_stale():
    """Serie de hace 10 min → edad ~0.17 h, por debajo del umbral."""
    age = _frp_age_hours({"last_updated_utc": _iso(10 / 60)})
    assert age is not None
    assert 0 <= age < 0.5
    assert age <= FRP_STALE_HOURS


def test_age_vieja_supera_el_umbral():
    """Serie de hace 30 h (deploy viejo sin refresh) → stale."""
    age = _frp_age_hours({"last_updated_utc": _iso(30)})
    assert age is not None
    assert age > FRP_STALE_HOURS
    assert 29 < age < 31


def test_age_acepta_offset_explicito():
    """`+00:00` en vez de `Z` también parsea (formato isoformat de Python)."""
    ts = (datetime.now(timezone.utc) - timedelta(hours=5)).replace(microsecond=0)
    age = _frp_age_hours({"last_updated_utc": ts.isoformat()})
    assert age is not None and 4.5 < age < 5.5


def test_age_naive_se_asume_utc():
    """Timestamp sin tz no debe romper: se interpreta como UTC."""
    ts = (datetime.now(timezone.utc) - timedelta(hours=2)).replace(
        microsecond=0, tzinfo=None)
    age = _frp_age_hours({"last_updated_utc": ts.isoformat()})
    assert age is not None and 1.5 < age < 2.5


def test_age_none_cuando_falta_o_no_parsea():
    """Sin campo, dict vacío, None o basura → None (la vista no afirma nada)."""
    assert _frp_age_hours({}) is None
    assert _frp_age_hours(None) is None
    assert _frp_age_hours({"last_updated_utc": ""}) is None
    assert _frp_age_hours({"last_updated_utc": "no-es-fecha"}) is None


def test_umbral_es_coherente_con_la_cadencia_del_cron():
    """El umbral debe ser holgado vs la cadencia de 10 min pero detectar el
    escenario real (snapshot de días/semanas)."""
    assert 1.0 <= FRP_STALE_HOURS <= 12.0


if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-q"]))


# ── El denominador del roll-up diario ────────────────────────────────


def test_el_rollup_diario_guarda_cuantos_scans_hubo():
    """Sin denominador, "no hubo nada" y "no miramos" son el mismo pixel.

    El heatmap semanal pintaba `daily.get(volcan, 0)` y concluia "Calma
    operacional". Con solo el numerador, un dia con 60 de 144 scans bajados es
    IDENTICO a un dia completo sin detecciones: los dos dan cero. La serie real
    tenia huecos de hasta 9.7 h, asi que no es hipotetico. (audit 2026-08-30)
    """
    from src.fetch.frp_timeline import daily_rollup

    scans = [
        {"t": "2026-08-30T00:10:00Z", "n": {"Villarrica": 2}},
        {"t": "2026-08-30T00:20:00Z", "n": {"Villarrica": 0}},
        {"t": "2026-08-30T00:30:00Z", "n": {}},
        {"t": "2026-08-29T00:10:00Z", "n": {}},
    ]
    out = daily_rollup(scans)

    # el numerador sigue siendo el de siempre
    assert out["2026-08-30"]["Villarrica"] == 1

    # ...y ahora ademas se sabe sobre cuantos scans se afirma eso
    assert out["2026-08-30"]["_scans"] == 3
    assert out["2026-08-29"]["_scans"] == 1

    # un dia SIN detecciones ya no es un dict vacio indistinguible de "sin dato"
    assert out["2026-08-29"] == {"_scans": 1}


def test_el_denominador_no_se_confunde_con_un_volcan():
    """`_scans` viaja en el mismo dict que los volcanes, asi que el prefijo "_"
    es lo unico que lo separa. Si alguien lo renombra sin guion bajo, el
    heatmap lo listaria como un volcan activo llamado "scans".
    """
    from src.fetch.frp_timeline import daily_rollup
    from src.volcanos import CATALOG

    out = daily_rollup([{"t": "2026-08-30T00:10:00Z", "n": {"Lascar": 1}}])
    meta = [k for k in out["2026-08-30"] if k.startswith("_")]
    assert meta == ["_scans"], meta

    nombres = {v.name for v in CATALOG}
    for clave in out["2026-08-30"]:
        if clave.startswith("_"):
            continue
        assert clave in nombres, f"{clave} no es un volcan del catalogo"


# ── La edad es la del último scan, no la del robot ───────────────────


def _serie(horas_ultimo_scan: float, **extra) -> dict:
    fin = datetime.now(timezone.utc) - timedelta(hours=horas_ultimo_scan)
    return {"last_updated_utc": _iso(0), "window_hours": 48,
            "scans": [{"t": (fin - timedelta(minutes=10 * i)).strftime(
                "%Y-%m-%dT%H:%M:%SZ"), "frp": {}, "n": {}}
                for i in range(3)][::-1], **extra}


def test_robot_al_dia_con_scans_viejos_es_serie_vencida():
    """Si S3 falla, el robot publica igual con la hora de ahora."""
    from dashboard.views.heatmap_actividad import _serie_vencida
    assert _frp_age_hours(_serie(9)) > 8.9
    assert _serie_vencida(_serie(9)) is True
    assert _serie_vencida(_serie(0.5)) is False


def test_sin_fecha_es_vencida():
    from dashboard.views.heatmap_actividad import _serie_vencida
    for tl in ({}, None, {"scans": []}, {"scans": [{"t": "no-es-fecha"}]}):
        assert _serie_vencida(tl) is True


# ── Un día sin cobertura no se pinta igual que uno sin detección ─────


def _celda(n_scans, detecciones=0, esperados=144):
    from dashboard.views.heatmap_actividad import _estado_celda
    dia = {} if n_scans is None else {"_scans": n_scans}
    if detecciones:
        dia["Villarrica"] = detecciones
    return _estado_celda(dia, "Villarrica", esperados)


def test_estado_de_cada_dia():
    assert _celda(None) == "sin_dato"
    assert _celda(0) == "sin_dato"
    assert _celda(66) == "incompleto"
    assert _celda(144) == "sin_deteccion"
    assert _celda(66, detecciones=3) == "deteccion"
    # Hoy a las 03:00 UTC se esperan 18, no 144.
    assert _celda(18, esperados=18) == "sin_deteccion"


def test_el_mapa_pinta_distinto_cobertura_y_ausencia():
    from dashboard.views.heatmap_actividad import _build_heatmap
    hoy = datetime(2026, 12, 25, 23, 59, tzinfo=timezone.utc)
    dias = [{}, {"_scans": 66}, {"_scans": 144}, {"_scans": 144, "Villarrica": 5},
            {"_scans": 144}, {"_scans": 144}, {"_scans": 144}]
    fig = _build_heatmap(dias, hoy)
    fila = list(fig.data[0].y).index("Villarrica")

    def color(col):
        """Color con que se ve la celda: manda la traza de más arriba con dato."""
        for tr in reversed(fig.data):
            z = tr.z[fila][col]
            if z is not None:
                p = (z - tr.zmin) / (tr.zmax - tr.zmin)
                return next(c for corte, c in reversed(tr.colorscale) if corte <= p + 1e-9)
    colores = [color(i) for i in range(4)]
    assert len(set(colores)) == 4, colores
    nombres = {a.text for a in fig.layout.annotations}
    assert not nombres or all(nombres)


# ── La vista no declara calma ────────────────────────────────────────


def _app_heatmap():
    import json
    import os

    import dashboard.views.heatmap_actividad as h
    h._load_frp_timeline = lambda: json.loads(os.environ["SERIE_PRUEBA"])
    h.render()


@pytest.mark.parametrize("horas,detecta", [(0.1, False), (0.1, True), (9, False)])
def test_el_heatmap_nunca_dice_calma(monkeypatch, horas, detecta):
    import json
    AppTest = pytest.importorskip("streamlit.testing.v1").AppTest
    # La app de prueba reemplaza el lector en el módulo real: esto lo repone.
    import dashboard.views.heatmap_actividad as h
    monkeypatch.setattr(h, "_load_frp_timeline", h._load_frp_timeline)
    tl = _serie(horas)
    hoy = datetime.now(timezone.utc)
    dia = {"_scans": 144}
    if detecta:
        dia["Villarrica"] = 4
        tl["scans"][-1].update(frp={"Villarrica": 20.0}, n={"Villarrica": 1})
    tl["daily"] = {(hoy - timedelta(days=i)).strftime("%Y-%m-%d"): dia
                   for i in range(7)}
    monkeypatch.setenv("SERIE_PRUEBA", json.dumps(tl))
    at = AppTest.from_function(_app_heatmap, default_timeout=60).run()
    assert not at.exception
    texto = " ".join(x.value for t in ("success", "info", "warning", "caption")
                     for x in getattr(at, t))
    tabla = " ".join(str(d.value) for d in at.dataframe)
    for frase in ("Calma operacional", "Calma térmica", "Calmo", "✅"):
        assert frase not in texto + tabla, frase
    assert "FDCF no ve" in texto
