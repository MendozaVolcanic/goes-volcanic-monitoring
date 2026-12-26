"""Textos de las vistas: tú, sin guiones largos, y sin prometer lo que no ocurre."""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
DASH = RAIZ / "dashboard"
ARCHIVOS = [DASH / n for n in ("app.py", "navegacion.py", "style.py",
                               "colores_rgb.py", "manuals.py")]
ARCHIVOS += [p for p in sorted((DASH / "views").glob("*.py"))
             if p.name not in ("modo_guardia_volcan.py", "volcat_viewer.py")]

# Voseo que se escribe sin tilde y por eso no lo ve `test_espanol_chile.py`.
VOSEO_SIN_TILDE = {"proba", "apreta", "destilda", "sumale", "copiala", "reintenta vos"}


def _textos(ruta):
    """(línea, texto) de lo que se muestra: sin docstrings, CSS ni registros."""
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    fuera = set()
    for n in ast.walk(arbol):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body:
            d = n.body[0]
            if isinstance(d, ast.Expr) and isinstance(d.value, ast.Constant):
                fuera.add(id(d.value))
        if isinstance(n, ast.Call) and getattr(n.func, "attr", "") in (
                "exception", "warning", "error", "info", "debug"):
            dueno = getattr(getattr(n.func, "value", None), "id", "")
            if dueno in ("logger", "_logging"):
                fuera |= {id(x) for x in ast.walk(n)}
    for n in ast.walk(arbol):
        if (isinstance(n, ast.Constant) and isinstance(n.value, str)
                and id(n) not in fuera):
            t = re.sub(r"/\*.*?\*/|(?m:^\s*//.*$)", "", n.value, flags=re.S)
            yield n.lineno, t


@pytest.mark.parametrize("ruta", ARCHIVOS, ids=lambda p: p.name)
def test_sin_guiones_largos_ni_medios_en_pantalla(ruta):
    malos = [(i, t[:80]) for i, t in _textos(ruta)
             if re.search("[\u2013\u2014]|&[mn]dash;", t)
             # Series: el aviso de la métrica espera una decisión, no se toca.
             and "firma de ceniza' filtra" not in t]
    assert not malos, malos


@pytest.mark.parametrize("ruta", ARCHIVOS, ids=lambda p: p.name)
def test_sin_voseo_escrito_sin_tilde(ruta):
    malos = [(i, p) for i, t in _textos(ruta)
             for p in re.findall(r"[a-záéíóúñ]+", t.lower()) if p in VOSEO_SIN_TILDE]
    assert not malos, malos


def test_ninguna_vista_promete_un_cuadro_cada_30_min():
    """El proceso corre cuando GitHub quiere: se midieron 1 o 2 cuadros en 12 h."""
    for nombre in ("rammb_viewer.py", "mosaico_chile.py"):
        for i, t in _textos(DASH / "views" / nombre):
            assert "30 min" not in t, (nombre, i, t)


def test_operacional_dice_su_cadencia_real_y_el_paralaje_al_sur():
    fuente = " ".join(t for _i, t in _textos(DASH / "views" / "live_viewer.py"))
    codigo = (DASH / "views" / "live_viewer.py").read_text(encoding="utf-8")
    assert '@st.fragment(run_every="60s")' in codigo
    assert "Busca un scan nuevo cada 60 s" in fuente
    assert "Auto-refresh cada 10 min" not in fuente
    assert "al este" not in fuente
    assert fuente.count("hacia el sur") >= 3      # las dos ayudas y la regla


def test_el_contador_no_se_queda_en_cero():
    """La página sólo se redibuja con un scan nuevo: el contador da la vuelta."""
    codigo = (DASH / "views" / "live_viewer.py").read_text(encoding="utf-8")
    assert "60 - (elapsed % 60)" in codigo


def test_volcat_vacio_o_pintado_no_se_explica_al_reves():
    """También pinta sistemas meteorológicos: no "sólo pinta si detecta ceniza"."""
    from dashboard.manuals import _MANUALS
    manual = re.sub(r"\s+", " ", _MANUALS["volcat"][1])
    guardia = " ".join(t for _i, t in _textos(DASH / "views" / "modo_guardia.py"))
    assert "sólo pinta cuando detecta ceniza" not in manual
    assert "salen vacíos" not in guardia
    assert "nube" in manual and "nubes" in guardia


def test_la_app_enlaza_su_ficha_y_no_dice_que_todo_sale_de_aws():
    fuente = " ".join(t for _i, t in _textos(DASH / "app.py"))
    enlace = re.search(r"goes-volcanic-monitoring/blob/main/(\S+?\.md)", fuente)
    assert enlace and (RAIZ / enlace[1]).is_file()
    assert "RAMMB/CIRA" in fuente and "SSEC" in fuente


def test_cada_manual_trae_las_siglas(monkeypatch):
    import contextlib
    from dashboard import manuals
    dicho = []
    monkeypatch.setattr(manuals.st, "markdown", lambda t, **k: dicho.append(t))
    monkeypatch.setattr(manuals.st, "expander", lambda *a, **k: contextlib.nullcontext())
    for clave in manuals._MANUALS:
        dicho.clear()
        manuals.render_manual(clave)
        texto = " ".join(dicho)
        for sigla in ("BTD", "FDCF", "FRP", "VAA", "L1b", "RGB"):
            assert f"**{sigla}**" in texto, (clave, sigla)


def test_el_manual_avisa_de_la_luz_fija_de_villarrica():
    from dashboard.manuals import _MANUALS
    t = re.sub(r"\s+", " ", _MANUALS["operacional"][1])
    assert "capa fija" in t and "Villarrica" in t[t.index("capa fija"):][:400]
