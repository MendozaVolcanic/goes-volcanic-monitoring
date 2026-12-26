"""Los flujos avisan cuando algo se detiene y no publican a medias.

Se ejecutan los bloques de shell REALES de los YAML contra repos de juguete y un
`gh` falso: revisar el texto no prueba que el paso falle cuando tiene que fallar.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from scripts import revisar_vigencia as RV
from tests.test_deploy_hf import BASH, _git

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parents[1]
FLUJOS = ROOT / ".github" / "workflows"
AHORA = datetime(2026, 12, 25, 20, 0, tzinfo=timezone.utc)
con_bash = pytest.mark.skipif(BASH is None, reason="sin bash")


def _yml(nombre: str) -> dict:
    return yaml.safe_load((FLUJOS / nombre).read_text("utf-8"))


def _pasos(nombre: str):
    for job in _yml(nombre)["jobs"].values():
        yield from job["steps"]


# ── Vigencia ─────────────────────────────────────────────────────────────

def _red(monkeypatch, edades_h: dict, codigo: int = 200):
    def pedir(url, timeout=60):
        nombre = next(n for n, (u, _f) in RV.FUENTES.items() if u == url)
        t = (AHORA - timedelta(hours=edades_h.get(nombre, 1))).isoformat()
        cuerpo = {"scans": [{"t": t}], "ultimo_cuadro_utc": t,
                  "scan_dt_iso": t, "updated_utc": t}
        return codigo, json.dumps(cuerpo).encode()
    monkeypatch.setattr(RV, "pedir", pedir)


def test_datos_al_dia_no_avisa(monkeypatch):
    # 21,5 h es el mayor hueco medido entre corridas: no es una serie detenida.
    _red(monkeypatch, {n: 21.5 for n in RV.FUENTES})
    assert RV.datos_vencidos(AHORA) == []


@pytest.mark.parametrize("fuente", sorted(RV.FUENTES))
def test_una_sola_serie_vieja_avisa(monkeypatch, fuente):
    _red(monkeypatch, {fuente: 30})
    malas = RV.datos_vencidos(AHORA)
    assert len(malas) == 1 and fuente in malas[0] and "30 h" in malas[0]


def test_no_poder_leer_la_edad_tambien_avisa(monkeypatch):
    _red(monkeypatch, {}, codigo=404)
    assert len(RV.datos_vencidos(AHORA)) == len(RV.FUENTES)


@pytest.mark.parametrize("portada,salud,bien", [
    (200, (200, b"ok"), True), (500, (200, b"ok"), False),
    (503, (503, b""), False), (200, (200, b"<html>"), False),
    (0, (0, b""), False)])
def test_app_caida_termina_en_error(monkeypatch, portada, salud, bien):
    monkeypatch.setattr(RV, "pedir", lambda u, timeout=60: (
        salud if u.endswith("health") else (portada, b"")))
    monkeypatch.setattr(RV.time, "sleep", lambda s: None)
    assert RV.main("app") == (0 if bien else 1)


def test_un_503_al_despertar_se_perdona(monkeypatch):
    cola = [503, 503, 503, 503, 200, 200]
    monkeypatch.setattr(RV, "pedir", lambda u, timeout=60: (cola.pop(0), b"ok"))
    monkeypatch.setattr(RV.time, "sleep", lambda s: None)
    assert RV.main("app") == 0


def test_el_keepalive_corre_las_dos_revisiones_y_no_se_traga_el_error():
    corridas = [p["run"] for p in _pasos("keepalive_hf.yml") if "run" in p]
    assert sorted(c.split()[-1] for c in corridas) == ["app", "datos"]
    assert all("||" not in c for c in corridas)
    assert not any(p.get("continue-on-error") for p in _pasos("keepalive_hf.yml"))


@con_bash
@pytest.mark.parametrize("flujo,archivo", [
    ("frp_timeline.yml", "frp_timeline.json"),
    ("calor_nocturno.yml", "calor_nocturno.json")])
@pytest.mark.parametrize("remoto_vivo", [True, False])
def test_push_fallido_deja_la_corrida_en_rojo(tmp_path, flujo, archivo, remoto_vivo):
    origen, repo = tmp_path / "o.git", tmp_path / "r"
    _git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origen))
    _git(tmp_path, "init", "-q", "-b", "main", str(repo))
    _git(repo, "config", "user.name", "x")
    _git(repo, "config", "user.email", "x@x")
    (repo / "data").mkdir()
    (repo / "data" / archivo).write_text("1")
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "uno")
    _git(repo, "remote", "add", "origin", str(origen))
    _git(repo, "push", "-q", "origin", "main")
    (repo / "data" / archivo).write_text("2")
    if not remoto_vivo:
        _git(repo, "remote", "set-url", "origin", str(tmp_path / "no.git"))
    paso = next(p["run"] for p in _pasos(flujo) if p.get("name") == "Commit JSON")
    r = subprocess.run([BASH, "-e", "-c", "sleep() { :; }\n" + paso], cwd=repo,
                       capture_output=True, text=True, timeout=60)
    assert (r.returncode == 0) is remoto_vivo, r.stdout + r.stderr


# ── Publicación al release: nunca vaciarlo por error ─────────────────────

GH_FALSO = r'''#!/bin/bash
echo "$*" >> "$REG"
case "$*" in
  *"release view"*updatedAt*) printf '%s\n' $HUERFANOS ;;
  *"release view"*.name*)     printf '%s\n' $HUERFANOS ;;
  *"release upload"*)         [ -z "$FALLA_SUBIDA" ] || exit 1 ;;
esac
'''


@pytest.fixture()
def publicar(tmp_path):
    accion = yaml.safe_load((ROOT / ".github/actions/gh-release-snapshot"
                             / "action.yml").read_text("utf-8"))
    paso = accion["runs"]["steps"][-1]["run"]
    for k, v in {"tag": "t", "dir": "sal", "batch-size": "50",
                 "sleep-between-batches": "0"}.items():
        paso = paso.replace("${{ inputs.%s }}" % k, v)
    assert "${{" not in paso
    (tmp_path / "bin").mkdir()
    (tmp_path / "sal").mkdir()
    gh = tmp_path / "bin" / "gh"
    gh.write_text(GH_FALSO, newline="\n")
    gh.chmod(0o755)

    def correr(**env):
        r = subprocess.run(
            [BASH, "-c", 'export PATH="$PWD/bin:$PATH"; sleep() { :; }\n' + paso],
            cwd=tmp_path, capture_output=True, text=True, timeout=60,
            env={**os.environ, "REG": "reg.txt", "FALLA_SUBIDA": "",
                 "HUERFANOS": "viejo.zip nuevo.zip", **env})
        reg = tmp_path / "reg.txt"
        return r, reg.read_text().splitlines() if reg.exists() else []
    return tmp_path / "sal", correr


@con_bash
def test_carpeta_vacia_no_toca_el_release(publicar):
    """Con el orden subir y después podar, una carpeta vacía haría huérfano a
    todo lo publicado."""
    _sal, correr = publicar
    r, llamadas = correr()
    assert r.returncode != 0
    assert not [c for c in llamadas if "delete-asset" in c or "upload" in c]


@con_bash
def test_solo_se_podan_los_que_ya_no_se_publican(publicar):
    sal, correr = publicar
    (sal / "nuevo.zip").write_text("x")
    r, llamadas = correr()
    assert r.returncode == 0, r.stdout + r.stderr
    borrados = [c for c in llamadas if "delete-asset" in c]
    assert borrados == ["release delete-asset t viejo.zip --yes"]
    assert any("upload" in c for c in llamadas[:llamadas.index(borrados[0])])


@con_bash
def test_si_la_subida_falla_no_se_borra_nada(publicar):
    sal, correr = publicar
    (sal / "nuevo.zip").write_text("x")
    r, llamadas = correr(FALLA_SUBIDA="1")
    assert r.returncode != 0 and not [c for c in llamadas if "delete-asset" in c]


# ── Entorno de los cron ──────────────────────────────────────────────────

def _requisitos(nombre: str) -> dict:
    out = {}
    for linea in (ROOT / nombre).read_text("utf-8").splitlines():
        m = re.match(r"([A-Za-z0-9-]+)([=<>!~].*?)?\s*(#.*)?$", linea)
        if m:
            out[m[1].lower()] = (m[2] or "").strip()
    return out


@pytest.mark.parametrize("nombre", ["requirements.txt", "requirements_actions.txt"])
def test_toda_dependencia_tiene_tope(nombre):
    req = _requisitos(nombre)
    assert len(req) >= 12
    assert not [p for p, v in req.items() if "<" not in v and "==" not in v]


def test_los_cron_usan_las_versiones_de_la_app():
    app, cron = (_requisitos(f"requirements{s}.txt") for s in ("", "_actions"))
    assert {p: v for p, v in cron.items() if app.get(p) != v} == {}


def test_todos_los_flujos_usan_el_python_de_produccion():
    pide = re.search(r'requires-python = "==(\d\.\d+)\.\*"',
                     (ROOT / "pyproject.toml").read_text("utf-8"))[1]
    assert f"FROM python:{pide}-" in (ROOT / "Dockerfile").read_text("utf-8")
    usan = {(f.name, str(p["with"]["python-version"]))
            for f in FLUJOS.glob("*.yml") for p in _pasos(f.name)
            if "setup-python" in p.get("uses", "")}
    assert len(usan) >= 8 and {v for _f, v in usan} == {pide}, usan


def test_ci_ejercita_todos_los_scripts_que_corren_los_cron():
    corridos = set()
    for f in FLUJOS.glob("*.yml"):
        y = _yml(f.name)
        if "schedule" in (y.get("on") or y.get(True) or {}):
            for p in _pasos(f.name):
                corridos |= set(re.findall(r"python scripts/(\w+)\.py", p.get("run", "")))
    prueba = " ".join(p.get("run", "") for p in _yml("tests.yml")["jobs"]["entorno-cron"]["steps"])
    assert corridos and all(s in prueba for s in corridos), corridos
