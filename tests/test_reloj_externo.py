"""El reloj externo no debe lanzar encima de una corrida viva ni duplicar el schedule.

Lanzar con una corrida en espera la reemplazaría (GitHub guarda una sola en
espera por grupo), y lanzar justo después de una corrida gasta minutos sin
traer cuadros nuevos.
"""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from reloj_externo import FLUJOS, decidir  # noqa: E402

AHORA = datetime(2026, 12, 20, 6, 0, tzinfo=timezone.utc)
DIEZ = timedelta(minutes=8)


def corrida(min_atras, status="completed"):
    t = (AHORA - timedelta(minutes=min_atras)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"id": 1, "status": status, "created_at": t}


def test_lanza_si_la_ultima_es_vieja():
    assert decidir([corrida(240), corrida(500)], AHORA, DIEZ)[0]


def test_no_lanza_si_la_ultima_es_reciente():
    assert not decidir([corrida(3)], AHORA, DIEZ)[0]


def test_no_lanza_con_corrida_en_curso_o_en_espera():
    for st in ("queued", "in_progress", "waiting", "pending"):
        assert not decidir([corrida(30, st), corrida(300)], AHORA, DIEZ)[0]


def test_lanza_sin_historial():
    assert decidir([], AHORA, DIEZ)[0]


def test_animacion_es_horaria():
    assert not decidir([corrida(30)], AHORA, FLUJOS["animation_cache.yml"])[0]
    assert decidir([corrida(60)], AHORA, FLUJOS["animation_cache.yml"])[0]


def test_goes_yml_queda_fuera():
    # Apagado a proposito el 2026-05-15: su unico producto no tiene consumidor.
    assert "goes.yml" not in FLUJOS


# ── Lo que el reloj lanza tiene que ser lo mismo que lanza el schedule ────

RAIZ = Path(__file__).resolve().parents[1]


def _bash_hires(modo):
    """El `run` real del paso que arma el hi-res, con un python falso que anota."""
    import os
    import shutil
    import subprocess

    import pytest
    import yaml
    bash = shutil.which("bash")
    if not bash or "system32" in bash.lower():
        pytest.skip("sin bash de verdad en este equipo")
    wf = yaml.safe_load((RAIZ / ".github/workflows/hires_visible_cache.yml")
                        .read_text(encoding="utf-8"))
    paso = next(p for p in wf["jobs"]["build"]["steps"]
                if p.get("name") == "Build cache hi-res")
    guion = 'python() { echo "$*"; }\n' + paso["run"].replace(
        "${{ inputs.mode }}", modo)
    r = subprocess.run([bash, "-ec", guion], capture_output=True, text=True,
                       env={**os.environ}, check=True)
    return wf, [x for x in r.stdout.splitlines() if "build_hires_cache" in x]


def test_el_reloj_no_borra_el_hires_mono():
    """El release publica lo que haya en la carpeta y borra lo demás. El reloj lanza
    sin parámetros, así que GitHub pone el valor por omisión: si ése arma sólo
    `color`, cada corrida del reloj deja el mosaico sin hi-res mono."""
    wf, _ = _bash_hires("")
    # YAML 1.1 lee la clave `on` como True.
    entrada = (wf.get("on") or wf[True])["workflow_dispatch"]["inputs"]["mode"]
    _, por_reloj = _bash_hires(entrada["default"])
    _, por_schedule = _bash_hires("")
    assert por_reloj == por_schedule
    assert any("mono_05km" in x for x in por_reloj)
    assert any("--mode color" in x for x in por_reloj)


def test_pedir_un_solo_modo_a_mano_sigue_andando():
    _, armados = _bash_hires("mono_05km")
    assert len(armados) == 1 and "--mode mono_05km" in armados[0]


def _correr(monkeypatch, falla_en=()):
    import reloj_externo as r
    lanzados = []

    def api(metodo, ruta, cuerpo=None):
        flujo = ruta.split("/")[2]
        if metodo == "GET":
            return {"workflow_runs": []}
        if flujo in falla_en:
            raise OSError("403")
        lanzados.append((flujo, cuerpo))
        return None

    monkeypatch.setattr(r, "_api", api)
    return r.main(), lanzados


def test_un_lanzamiento_fallido_deja_el_reloj_en_rojo_y_sigue(monkeypatch):
    """En verde nadie mira el aviso y la serie detenida recién se nota a las 24 h."""
    monkeypatch.setenv("RAMA", "main")
    monkeypatch.setenv("SOLO_PROBAR", "false")
    codigo, lanzados = _correr(monkeypatch, falla_en=("frp_timeline.yml",))
    assert codigo == 1
    assert len(lanzados) == len(FLUJOS) - 1


def test_lanza_todos_en_la_rama_pedida(monkeypatch):
    monkeypatch.setenv("RAMA", "main")
    monkeypatch.setenv("SOLO_PROBAR", "false")
    codigo, lanzados = _correr(monkeypatch)
    assert codigo == 0
    assert lanzados == [(f, {"ref": "main"}) for f in FLUJOS]


def test_en_modo_de_prueba_no_lanza_nada(monkeypatch):
    monkeypatch.setenv("SOLO_PROBAR", "true")
    codigo, lanzados = _correr(monkeypatch)
    assert codigo == 0 and lanzados == []


def test_el_intervalo_de_diez_minutos_evita_duplicar():
    for flujo in ("frp_timeline.yml", "calor_nocturno.yml", "hires_visible_cache.yml"):
        assert not decidir([corrida(7)], AHORA, FLUJOS[flujo])[0]
        assert decidir([corrida(10)], AHORA, FLUJOS[flujo])[0]
