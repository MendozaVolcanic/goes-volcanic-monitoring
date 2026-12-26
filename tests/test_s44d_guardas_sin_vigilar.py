"""Guardas que se podían romper sin que ninguna prueba se pusiera roja (mutaciones de
noviembre y las mismas ideas sobre el código de diciembre)."""
import ast
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pytest

RAIZ = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("lat,lon", [(-23.37, -67.73), (-39.42, -71.93), (-45.90, -72.97)])
def test_rammb_se_reproyecta_con_goes19_en_75_oeste(lat, lon):
    """X20. Un punto puesto donde el satélite lo ve tiene que volver a su lat/lon. La
    posición sale de la geometría de vrp_nocturno, que no comparte código. Con la
    longitud de GOES-16 (75,2) todo Chile queda corrido más de 10 km."""
    from src.fetch.rammb_slider import _ABI_MAX_DEFAULT, get_tile_size, reproject_to_latlon
    from src.process.vrp_nocturno import latlon_a_xy
    zoom, x, y = 4, *latlon_a_xy(lat, lon)
    centro = 2 ** zoom * get_tile_size(zoom) / 2
    col = centro + x / _ABI_MAX_DEFAULT * centro
    fila = centro - y / _ABI_MAX_DEFAULT * centro
    c0, f0 = int(col) - 100, int(fila) - 100
    img = np.zeros((200, 200, 3), np.uint8)
    img[round(fila) - f0, round(col) - c0] = 255
    b = {"lat_min": lat - .5, "lat_max": lat + .5, "lon_min": lon - .5, "lon_max": lon + .5}
    out = reproject_to_latlon(img, c0, f0, out_bounds=b, out_size=(201, 201), zoom=zoom)
    pf, pc = (np.array(np.nonzero(out[..., 0] > 0)) @ np.ones(np.count_nonzero(out[..., 0]))
              / np.count_nonzero(out[..., 0]))
    dy = (100 - pf) / 200 * 111.2
    dx = (pc - 100) / 200 * 111.2 * np.cos(np.radians(lat))
    assert np.hypot(dx, dy) < 3.0, (dx, dy)


@pytest.fixture
def frp(monkeypatch, tmp_path):
    from scripts import build_frp_timeline as F
    monkeypatch.setattr(F, "OUTPUT_PATH", tmp_path / "frp.json")
    monkeypatch.setattr(sys, "argv", ["x", "--window-hours", "3", "--backfill-hours", "1"])
    return F


@pytest.mark.parametrize("falla", ["sin_dato", "excepcion"])
def test_la_serie_frp_no_rellena_con_cero_lo_que_no_se_leyo(frp, monkeypatch, falla):
    """X21. Un scan ilegible es un hueco; un cero ahí se dibuja como calma."""
    def leer(t, bounds=None):
        if falla == "excepcion":
            raise OSError("S3")
        return [], None
    monkeypatch.setattr(frp, "fetch_scan_sliced", leer)
    frp.main()
    d = json.loads(frp.OUTPUT_PATH.read_text())
    assert d["scans"] == []
    assert all("_scans" not in v for v in d["daily"].values())


def test_la_serie_frp_si_guarda_el_cero_verificado(frp, monkeypatch):
    monkeypatch.setattr(frp, "fetch_scan_sliced", lambda t, bounds=None: ([], t))
    frp.main()
    s = json.loads(frp.OUTPUT_PATH.read_text())["scans"]
    assert len(s) >= 17 and all(v == 0 for x in s for v in x["n"].values())


def test_ningun_cliente_de_red_se_salta_la_sesion_con_reintentos():
    culpables = []
    for py in (RAIZ / "src" / "fetch").glob("*.py"):
        for n in ast.walk(ast.parse(py.read_text(encoding="utf-8"))):
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr in ("get", "post") and isinstance(n.func.value, ast.Name)
                    and n.func.value.id == "requests"):
                culpables.append(f"{py.name}:{n.lineno}")
    assert not culpables


def test_calor_nocturno_no_mezcla_c07_y_c14_de_dos_scans(monkeypatch):
    from scripts import build_calor_nocturno as S
    t = datetime(2026, 12, 20, 5, 0, tzinfo=timezone.utc)

    def key(cuando, banda):
        c = cuando + (timedelta(minutes=10) if banda == 14 else timedelta())
        return f"x/OR_ABI-L1b-RadF-M6C{banda:02d}_G19_s{c:%Y%j%H%M%S}0_e_c.nc"
    monkeypatch.setattr(S, "_key", key)
    monkeypatch.setattr(S, "_leer_banda", lambda *a: ({}, ()))
    with pytest.raises(OSError, match="scans distintos"):
        S.leer_s3(t, {})


# ── Releases: un solo camino de publicación (C08, C10, M6, M7) ───────────────

ACCION = RAIZ / ".github" / "actions" / "gh-release-snapshot" / "action.yml"


def _codigo(p: Path) -> str:
    """El YAML sin sus comentarios: nombrar un comando en uno no es usarlo."""
    return "\n".join(l for l in p.read_text(encoding="utf-8").splitlines()
                     if not l.lstrip().startswith("#"))


def test_ningun_workflow_toca_un_release_sin_la_accion():
    """Quien publica a mano se salta el grupo, la subida antes de podar y la guarda de
    carpeta vacía."""
    import re
    patron = re.compile(r"gh\s+release\s+(upload|create|delete|edit)|gh\s+api\s[^\n]*releases"
                        r"|softprops/action-gh-release|actions/create-release")
    culpables = [p.name for p in (RAIZ / ".github" / "workflows").glob("*.yml")
                 if patron.search(_codigo(p))]
    assert not culpables


def test_la_accion_no_borra_el_release_entero_y_poda_solo_lo_viejo():
    import re
    codigo = _codigo(ACCION)
    assert not re.search(r"gh\s+release\s+delete\s", codigo)
    assert not re.search(r"gh\s+api\b", codigo)
    poda = codigo[codigo.index("gh release delete-asset"):]
    assert 'select(.updatedAt < \\"$SINCE\\")' in poda, (
        "sin la condición de frescura se borra lo recién subido si la API cambia un nombre")


def test_el_perfil_gfs_archivado_pone_cada_valor_en_su_nivel(monkeypatch):
    """P05. Sin red ni eccodes: cada mensaje dice de qué variable y nivel es."""
    from src.fetch import gfs_archive as G
    niveles = [p for p in G.GFS_LEVELS_HPA if p != 500]  # uno que el archivo no trae
    recs = [{"var": v, "level": f"{p} mb", "start": 0, "end": 1}
            for p in niveles for v in ("TMP", "HGT")]
    monkeypatch.setattr(G, "_get_s3", lambda: None)
    monkeypatch.setattr(G, "_resolve", lambda s3, dt: (recs, "g", 9, dt, 0.0))
    monkeypatch.setattr(G, "_read_range", lambda *a: b"")
    monkeypatch.setattr(G, "_decode_values_at_point", lambda *a: [
        {"TMP": 200.0 + float(r["level"][:-3]) / 10,
         "HGT": 20000.0 - 19 * float(r["level"][:-3])}[r["var"]] for r in recs])
    r = G.fetch_gfs_profile_archive(-23.4, -67.7, datetime(2026, 12, 1, tzinfo=timezone.utc))
    assert {n["p_hPa"] for n in r["levels"]} == set(niveles)
    for n in r["levels"]:
        assert n["T_K"] == pytest.approx(200 + n["p_hPa"] / 10)
        assert n["z_m"] == pytest.approx(20000 - 19 * n["p_hPa"])


@pytest.mark.parametrize("desfase_min,hay", [(0, True), (10, False)])
def test_la_cizalla_no_mezcla_bandas_de_dos_scans(synthetic_s3, monkeypatch, desfase_min, hay):
    """H19. La máscara sale de restar C14 y C15: de scans distintos, inventa pluma."""
    import src.fetch.goes_s3 as goes_s3
    from src.process.wind_shear_height import _ash_mask_at
    from src.volcanos import get_volcano
    t = datetime(2026, 7, 1, 12, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(goes_s3, "_scan_start", lambda n: t + timedelta(
        minutes=desfase_min if "C15" in n else 0))
    assert (_ash_mask_at(t, get_volcano("Lascar"), 0.4) is not None) is hay


def test_ningun_robot_que_publica_se_cancela_a_medio_camino():
    """C07. Cancelar una corrida mientras sube deja el release con cuadros de dos builds."""
    yaml = pytest.importorskip("yaml")
    for p in (RAIZ / ".github" / "workflows").glob("*.yml"):
        if "gh-release-snapshot" in _codigo(p) or "git push" in _codigo(p):
            c = yaml.safe_load(p.read_text(encoding="utf-8")).get("concurrency") or {}
            assert c.get("cancel-in-progress", False) is False, p.name


def test_el_frp_de_un_volcan_no_suma_focos_lejanos():
    """X13. Sin el radio, un incendio a 200 km aparece como calor del volcán."""
    from types import SimpleNamespace as N

    from src.fetch.frp_timeline import sum_frp_per_volcano
    v = N(name="V", lat=-39.42, lon=-71.93)
    km = 1 / 111.0
    focos = [N(lat=v.lat + d * km, lon=v.lon, frp_mw=10.0) for d in (0, 49, 51, 200)]
    assert sum_frp_per_volcano(focos, [v], radius_km=50.0) == ({"V": 20.0}, {"V": 2})
