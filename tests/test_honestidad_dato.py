"""Ausencia de dato no es ausencia de fenómeno, y un dato viejo no es un dato actual.

Si estas reglas estuvieran rotas, las pruebas fallan: cada una afirma lo que se le
dice al operador con la fuente caída o atrasada. La línea base roja se obtuvo sobre
el código anterior.
"""

import ast
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

AHORA = datetime(2026, 11, 9, 12, 0, tzinfo=timezone.utc)
VISTAS = Path(__file__).resolve().parents[1] / "dashboard" / "views"


def _hace(minutos):
    return AHORA - timedelta(minutes=minutos)


# ── estado_hotspots ──────────────────────────────────────────────────────────

def test_cero_con_scan_reciente_es_verde():
    from dashboard.map_helpers import estado_hotspots
    est = estado_hotspots([], _hace(12), ahora=AHORA, crater="visto")
    assert est["valor"] == "0"
    assert est["color"] == "#44dd88"


def test_cero_con_scan_vencido_no_es_verde_ni_afirma_calma():
    from dashboard.map_helpers import estado_hotspots
    est = estado_hotspots([], _hace(150), ahora=AHORA)
    assert est["color"] != "#44dd88"
    assert "150" in est["detalle"]
    assert "no descarta" in est["detalle"]


def test_sin_scan_nunca_es_un_cero():
    from dashboard.map_helpers import estado_hotspots
    est = estado_hotspots([], None, ahora=AHORA)
    assert est["valor"] != "0"
    assert est["verificado"] is False


# ── KPI del hot spot más cercano ─────────────────────────────────────────────

def test_kpi_cercano_con_fdcf_caido_no_queda_verde():
    from dashboard.map_helpers import kpi_hotspot_cercano
    color, valor, detalle = kpi_hotspot_cercano(None, float("inf"), None, ahora=AHORA)
    assert color != "#44dd88"
    assert valor != "sin hotspots"
    assert "no consultable" in detalle


def test_kpi_cercano_sin_hotspots_con_scan_reciente_es_verde():
    from dashboard.map_helpers import kpi_hotspot_cercano
    color, valor, _ = kpi_hotspot_cercano(None, float("inf"), _hace(12),
                                          ahora=AHORA, crater="visto")
    assert color == "#44dd88"
    assert valor == "sin hotspots"


def test_kpi_cercano_con_hotspot_a_5_km_es_rojo():
    from dashboard.map_helpers import kpi_hotspot_cercano
    hs = SimpleNamespace(temp_k=400.0, frp_mw=12.5)
    color, valor, detalle = kpi_hotspot_cercano(hs, 5.0, _hace(12), ahora=AHORA)
    assert color == "#ff4444"
    assert valor == "5 km"
    assert "12.5" in detalle


# ── Frases que afirman calma ─────────────────────────────────────────────────

def test_frase_nacional_no_dice_lo_normal_si_no_hubo_scan():
    from dashboard.map_helpers import frase_hotspots_chile
    assert frase_hotspots_chile(0, None) is None


def test_frase_nacional_con_scan_y_cero_no_afirma_calma():
    from dashboard.map_helpers import frase_hotspots_chile
    frase = frase_hotspots_chile(0, "2026-11-09T11:50:00")
    assert "11:50" in frase
    assert "No equivale a calma" in frase


def test_frase_nacional_con_detecciones_da_el_conteo():
    from dashboard.map_helpers import frase_hotspots_chile
    assert "3 hot spot" in frase_hotspots_chile(3, "2026-11-09T11:50:00")


def test_tira_de_altura_no_afirma_sin_hot_spot_si_fdcf_cayo():
    from dashboard.map_helpers import aviso_altura_sin_disparo
    texto = aviso_altura_sin_disparo(None, "78 MB")
    assert "Sin hot spot" not in texto
    assert "no consultable" in texto
    assert "78 MB" in texto


def test_tira_de_altura_dice_sin_hot_spot_si_noaa_miro():
    from dashboard.map_helpers import aviso_altura_sin_disparo
    assert "Sin hot spot" in aviso_altura_sin_disparo(_hace(12), "78 MB")


@pytest.mark.parametrize("crater, motivo", [
    ("nube", "nube"), ("no_procesado", "no procesa"), ("sin_lectura", "no procesó"),
    (None, "no se sabe")])
def test_la_tira_de_altura_dice_si_el_crater_estaba_tapado(crater, motivo):
    """"Sin hot spot en el encuadre" a secas se leía como cráter frío aunque NOAA no lo
    hubiera podido ver."""
    from dashboard.map_helpers import aviso_altura_sin_disparo
    texto = aviso_altura_sin_disparo(_hace(12), "78 MB", crater=crater)
    assert motivo in texto and "no descarta" in texto
    visto = aviso_altura_sin_disparo(_hace(12), "78 MB", crater="visto")
    assert "cráter a la vista" in visto and "no descarta" not in visto


def test_la_tira_de_altura_le_pasa_el_estado_del_crater():
    arbol = ast.parse((VISTAS / "modo_guardia_volcan.py").read_text(encoding="utf-8"))
    llamada, = [n for n in ast.walk(arbol) if isinstance(n, ast.Call)
                and getattr(n.func, "id", "") == "aviso_altura_sin_disparo"]
    assert [ast.unparse(k.value) for k in llamada.keywords if k.arg == "crater"] == [
        "crater_del_encuadre(hotspots)"]


def test_vaa_caido_no_se_lee_como_condiciones_normales():
    from dashboard.map_helpers import mensaje_vaa
    texto = mensaje_vaa(None)
    assert "normales" not in texto
    assert "no se pudo" in texto.lower()


def test_vaa_consultado_y_vacio_no_se_lee_como_volcan_normal():
    """Un volcán puede emitir ceniza a diario sin que nadie emita un VAA."""
    from dashboard.map_helpers import mensaje_vaa
    texto = mensaje_vaa({"features": []})
    assert "Sin Volcanic Ash Advisories activos" in texto
    assert "normales" not in texto
    assert "no dice nada del estado del volcán" in texto


# ── Escena en caché ──────────────────────────────────────────────────────────

def test_escena_ash_vieja_no_conserva_el_banner_verde():
    from dashboard.map_helpers import resumen_escena_ash
    ts = (AHORA - timedelta(days=217)).isoformat()
    texto, estado = resumen_escena_ash("Sin actividad significativa", "ok", ts, ahora=AHORA)
    assert estado != "ok"
    assert "Sin actividad" not in texto
    assert "217" in texto


def test_escena_ash_reciente_conserva_su_diagnostico():
    from dashboard.map_helpers import resumen_escena_ash
    ts = _hace(12).isoformat()
    assert resumen_escena_ash("Sin actividad", "ok", ts, ahora=AHORA) == ("Sin actividad", "ok")


def test_escena_ash_sin_fecha_legible_no_es_ok():
    from dashboard.map_helpers import resumen_escena_ash
    _, estado = resumen_escena_ash("Sin actividad", "ok", "basura", ahora=AHORA)
    assert estado != "ok"


# ── Imagen atrasada ──────────────────────────────────────────────────────────

def test_alerta_de_edad_callada_con_imagen_al_dia():
    from dashboard.map_helpers import alerta_edad
    assert alerta_edad(16) == ""


def test_alerta_de_edad_avisa_con_imagen_atrasada():
    from dashboard.map_helpers import alerta_edad
    assert "atrasada" in alerta_edad(35)


def test_alerta_de_edad_respeta_la_latencia_propia_de_volcat():
    from dashboard.map_helpers import alerta_edad
    assert alerta_edad(45, limite_min=120) == ""
    assert "atrasada" in alerta_edad(130, limite_min=120)


def test_alerta_de_edad_sin_edad_no_inventa_nada():
    from dashboard.map_helpers import alerta_edad
    assert alerta_edad(None) == ""


def test_clase_del_banner_de_loop_depende_de_la_edad():
    from dashboard.map_helpers import clase_banner_edad
    assert clase_banner_edad(16) == "ok"
    assert clase_banner_edad(200) == "warn"
    assert clase_banner_edad(None) == "warn"


# ── Defectos puntuales ───────────────────────────────────────────────────────

def test_volcat_zona_sur_contiene_villarrica_y_llaima():
    from dashboard.views.volcat_viewer import sector_y_encuadre_zona
    sector, _instr, vista = sector_y_encuadre_zona("Sur")
    assert sector == "Chile_Central_2_km"
    for lat, lon in ((-39.42, -71.93), (-38.69, -71.73)):
        assert vista["lat_min"] <= lat <= vista["lat_max"]
        assert vista["lon_min"] <= lon <= vista["lon_max"]


def test_volcat_zona_austral_usa_el_sector_sur():
    from dashboard.views.volcat_viewer import sector_y_encuadre_zona
    sector, _instr, vista = sector_y_encuadre_zona("Austral")
    assert sector == "Chile_South_2_km"
    assert vista["lat_max"] <= -40.0


# ── Guarda de familia ────────────────────────────────────────────────────────

# Nadie. El panel de mapa estuvo exceptuado porque "la cabecera avisa", y la pared
# `tv=volcan` va sin cabecera: quedaba sin diamantes y sin aviso (dic-2026).
DESCARTE_PERMITIDO: set = set()


def _descartes_de_scan():
    """Lecturas ``x, _ = _hotspots_*()`` por archivo y función, y total de lecturas."""
    descartes, total = set(), 0
    for ruta in VISTAS.glob("*.py"):
        arbol = ast.parse(ruta.read_text(encoding="utf-8"))
        for funcion in ast.walk(arbol):
            if not isinstance(funcion, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for nodo in ast.walk(funcion):
                if not (isinstance(nodo, ast.Assign)
                        and isinstance(nodo.value, ast.Call)
                        and isinstance(nodo.value.func, ast.Name)
                        and nodo.value.func.id.startswith("_hotspots_")
                        and isinstance(nodo.targets[0], ast.Tuple)):
                    continue
                total += 1
                segundo = nodo.targets[0].elts[1]
                if isinstance(segundo, ast.Name) and segundo.id == "_":
                    descartes.add((ruta.name, funcion.name))
    return descartes, total


def test_ninguna_vista_descarta_la_hora_del_scan_de_hot_spots():
    descartes, total = _descartes_de_scan()
    assert total >= 6, "la guarda no encontró las lecturas: revisar el patrón"
    assert descartes <= DESCARTE_PERMITIDO, sorted(descartes - DESCARTE_PERMITIDO)


# ── altura propia sin máscara ────────────────────────────────────────────────

def test_altura_sin_mascara_no_se_presenta_como_calma():
    """Sin píxeles de máscara no hay altura, pero eso no quiere decir que no haya pluma: la pluma
    diaria de Nevados de Chillán no baja la BTD de -1 K (S40). El mensaje decía "Sin pluma activa
    de ceniza esto es lo esperado", que se lee como calma."""
    fuente = (VISTAS / "volcat_viewer.py").read_text(encoding="utf-8")
    assert "esto es lo esperado" not in fuente
    assert "no quiere decir que no haya pluma" in fuente


@pytest.mark.parametrize("so2_px, so2_min", [
    (0, None), (5, -3.1), (6, -3.1), (26, -5.1), (63, -4.1), (7863, -9.6),
])
def test_sin_mascara_siempre_advierte_que_puede_haber_pluma(so2_px, so2_min):
    """La rama del SO2 tapaba esta advertencia: con señal en 8,4 µm no aparecía nunca."""
    from dashboard.views.volcat_viewer import mensaje_sin_ceniza
    texto = mensaje_sin_ceniza("25-12 16:50 UTC", 1.0, so2_px, so2_min)
    assert "no quiere decir que no haya pluma" in texto
    assert "25-12 16:50 UTC" in texto


@pytest.mark.parametrize("so2_px, so2_min", [(6, -3.1), (26, -5.1), (7863, -9.6)])
def test_senal_en_84_no_se_afirma_como_pluma_de_gas(so2_px, so2_min):
    """BT 8,4 - 11,2 µm < -3 K también sale de suelo seco y de nube: el 25-12-2026 a las 16:50 UTC
    pasó el mínimo de 6 píxeles en el mar, el campo, la estepa y el desierto (7.863 píxeles en
    Atacama), sin volcán emisor. El texto decía "nuestra detección marcó pluma de SO2/gas"."""
    from dashboard.views.volcat_viewer import mensaje_sin_ceniza
    texto = mensaje_sin_ceniza("25-12 16:50 UTC", 1.0, so2_px, so2_min)
    assert "marcó" not in texto and "pluma de SO₂" not in texto
    assert "no confirma gas" in texto
    assert "suelo seco" in texto and "nube" in texto
    assert str(so2_px) in texto and f"{so2_min:.1f}" in texto


def test_bajo_el_minimo_de_pixeles_no_se_menciona_el_gas():
    from dashboard.views.volcat_viewer import mensaje_sin_ceniza
    for px, mn in ((0, None), (5, -3.1)):
        assert "SO₂" not in mensaje_sin_ceniza("x", 1.0, px, mn)


def test_la_vista_usa_el_mensaje_probado():
    """Si la vista vuelve a armar el texto a mano, las pruebas de arriba no la cubren."""
    arbol = ast.parse((VISTAS / "volcat_viewer.py").read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(arbol) if isinstance(n, ast.FunctionDef)
              and n.name == "_render_acha_indicative_section")
    llamadas = [n for n in ast.walk(fn) if isinstance(n, ast.Call)
                and getattr(n.func, "id", "") == "mensaje_sin_ceniza"]
    assert len(llamadas) == 1


# ── SO2 en la vista Ash + BTD ────────────────────────────────────────────────

@pytest.mark.parametrize("px", [1, 26, 7863])
def test_titulo_so2_con_senal_no_afirma_gas(px):
    """Decía "N pixeles con SO2 probable": el mismo umbral se cumple en mar, estepa y desierto."""
    from dashboard.views.ash_viewer import titulo_senal_so2
    titulo = titulo_senal_so2(px)
    assert f"{px:,}" in titulo and "no confirma SO2" in titulo
    assert "probable" not in titulo and "con SO2" not in titulo


def test_titulo_so2_sin_senal_no_afirma_ausencia_de_gas():
    from dashboard.views.ash_viewer import titulo_senal_so2
    titulo = titulo_senal_so2(0)
    assert "Sin det" not in titulo and "sin SO2" not in titulo
    assert "-3 K" in titulo


def test_los_dos_paneles_de_so2_usan_el_titulo_probado():
    arbol = ast.parse((VISTAS / "ash_viewer.py").read_text(encoding="utf-8"))
    llamadas = [n for n in ast.walk(arbol) if isinstance(n, ast.Call)
                and getattr(n.func, "id", "") == "titulo_senal_so2"]
    assert len(llamadas) == 2


def test_la_leyenda_de_so2_describe_la_senal_y_no_el_gas(monkeypatch):
    """La leyenda va al lado del título: si dice "SO2 probable", el panel se contradice."""
    import dashboard.style as estilo
    salida = []
    monkeypatch.setattr(estilo.st, "markdown", lambda html, **k: salida.append(html))
    estilo.so2_legend()
    html = "".join(salida)
    assert "señal" in html
    for frase in ("SO2 probable", "SO2 posible", "SO2 intenso", "sin SO2"):
        assert frase not in html


# ── Latencia de RAMMB: un aviso que está siempre no avisa nada ───────────────

def test_la_latencia_normal_medida_no_enciende_el_aviso():
    """Sondeo del 25-12-2026, una lectura por minuto: GeoColor y Ash 16 a 27
    min, SO2 21 a 31,5. Con el corte en 15 min el cartel estaba siempre."""
    from dashboard.map_helpers import alerta_edad, nivel_latencia
    for edad in (16, 22, 27, 31):
        assert nivel_latencia(edad) == "normal", edad
        assert alerta_edad(edad) == "", edad


def test_un_scan_perdido_si_avisa_y_dos_ya_es_atraso():
    from dashboard.map_helpers import nivel_latencia
    assert nivel_latencia(37) == "elevada"      # 27 + un scan que no llegó
    assert nivel_latencia(47) == "atrasado"
    assert nivel_latencia(None) == "sin_dato"


def test_las_vistas_no_vuelven_a_poner_su_propio_corte():
    for vista in ("live_viewer.py", "modo_guardia.py", "zonas_fullscreen.py"):
        fuente = (VISTAS / vista).read_text(encoding="utf-8")
        assert "age_min < 15" not in fuente, vista
        assert "nivel_latencia(age_min)" in fuente, vista


@pytest.mark.parametrize("edad, color, frase", [
    (25, "#3fb950", "al día"), (37, "#d29922", "RAMMB lento"),
    (60, "#ff4444", "datos atrasados"), (None, "#888888", "Sin scan disponible")])
def test_el_banner_de_las_4_zonas_usa_los_cortes_medidos(monkeypatch, edad, color, frase):
    """Tenía sus propios cortes de 15 y 30 min: con la demora normal de RAMMB (16 a 27)
    salía "RAMMB lento" casi siempre, y a los 31 ya decía "datos atrasados"."""
    from datetime import datetime, timedelta, timezone

    from dashboard.views import zonas_fullscreen as zf

    class _Basta(Exception):
        pass

    ts = "malo" if edad is None else (
        datetime.now(timezone.utc) - timedelta(minutes=edad, seconds=5)
    ).strftime("%Y%m%d%H%M%S")
    salida = []

    def _markdown(html, **k):
        salida.append(html)
        raise _Basta      # el banner es lo primero que se dibuja: no hace falta más

    monkeypatch.setattr(zf, "_recent_ts", lambda *a, **k: [ts])
    monkeypatch.setattr(zf.st, "markdown", _markdown)
    with pytest.raises(_Basta):
        zf._render_4_zonas_inner("eumetsat_ash", True, True, "2x2", 400)
    assert color in salida[0] and frase in salida[0], salida[0]


def test_el_badge_de_sala_usa_el_mismo_corte():
    from dashboard.map_helpers import render_scan_status_badge
    assert "#3fb950" in render_scan_status_badge(_hace(25), 60, now=AHORA)
    assert "#d29922" in render_scan_status_badge(_hace(37), 60, now=AHORA)
    assert "#ff4444" in render_scan_status_badge(_hace(60), 60, now=AHORA)


def test_el_selector_de_volcanes_cuenta_el_catalogo():
    from src.volcanos import CATALOG
    from dashboard.views import live_viewer as lv
    n = sum(v.zone != "test" for v in CATALOG)
    assert lv.CAPA_TODOS == f"Todos ({n})"
    assert "43+" not in (VISTAS / "live_viewer.py").read_text(encoding="utf-8")
