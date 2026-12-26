"""`scripts/deploy_hf.sh` no destruye trabajo ni publica algo que no está en GitHub.

Se corre el script REAL contra repos de juguete en una carpeta temporal; el
destino va por HF_PUSH_URL, así que nunca toca Hugging Face.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "deploy_hf.sh"


def _bash() -> str | None:
    if os.name != "nt":
        return shutil.which("bash")
    # En Windows `bash` puede ser el de WSL, que no ve estas rutas.
    git = shutil.which("git")
    for base in (Path(git).parents if git else []):
        for rel in ("bin/bash.exe", "usr/bin/bash.exe"):
            if (base / rel).exists():
                return str(base / rel)
    return None


BASH = _bash()
pytestmark = pytest.mark.skipif(BASH is None, reason="sin bash")


def _git(cwd, *args) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, text=True,
                          capture_output=True).stdout.strip()


@pytest.fixture()
def juguete(tmp_path):
    """(repo de trabajo, GitHub falso, Hugging Face falso)."""
    origen, hf, repo = (tmp_path / n for n in ("origen.git", "hf.git", "repo"))
    for d in (origen, hf):
        _git(tmp_path, "init", "-q", "--bare", "-b", "main", str(d))
    _git(tmp_path, "init", "-q", "-b", "main", str(repo))
    for k, v in (("user.name", "x"), ("user.email", "x@x"),
                 ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        _git(repo, "config", k, v)
    # Los archivos que el script agrega salen del propio script.
    bloque = re.search(r"\ngit add \\\n(.*?)\n\n", SCRIPT.read_text("utf-8"),
                       re.S)[1]
    for ruta in re.findall(r"[\w./-]+", bloque):
        p = repo / ruta
        if ruta.endswith("/"):
            p, ruta = p / "x.py", ruta + "x.py"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x\n")
    (repo / "dashboard" / "app.py").write_text('if 1:\n    BUILD_SHA = "dev"\n')
    (repo / "docs").mkdir()
    (repo / "docs" / "pesado.pdf").write_text("pdf\n")
    shutil.copy(SCRIPT, repo / "scripts" / "deploy_hf.sh")
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "uno")
    _git(repo, "remote", "add", "origin", str(origen))
    _git(repo, "push", "-q", "origin", "main")
    return repo, origen, hf


def _deploy(repo, hf):
    env = dict(os.environ, HF_TOKEN="falso", HF_PUSH_URL=hf.as_posix())
    return subprocess.run([BASH, "scripts/deploy_hf.sh"], cwd=repo, env=env,
                          text=True, capture_output=True, encoding="utf-8",
                          errors="replace", timeout=120)


def test_despliega_el_main_del_remoto_sin_tocar_la_carpeta(juguete):
    repo, _origen, hf = juguete
    _git(repo, "checkout", "-q", "-b", "otra")      # se corre desde otra rama
    (repo / "notas.txt").write_text("sin seguimiento\n")
    antes = _git(repo, "rev-parse", "HEAD")
    r = _deploy(repo, hf)
    assert r.returncode == 0, r.stdout + r.stderr
    archivos = _git(hf, "ls-tree", "-r", "--name-only", "main").splitlines()
    assert "dashboard/app.py" in archivos and "docs/pesado.pdf" not in archivos
    assert "build-" in _git(hf, "show", "main:dashboard/app.py")
    assert _git(repo, "branch", "--show-current") == "otra"
    assert _git(repo, "rev-parse", "HEAD") == antes
    assert 'BUILD_SHA = "dev"' in (repo / "dashboard" / "app.py").read_text()
    assert (repo / "notas.txt").exists()
    assert "hf-deploy" not in _git(repo, "branch")
    assert len(_git(repo, "worktree", "list").splitlines()) == 1


def test_con_cambios_sin_commit_se_niega_y_no_los_pierde(juguete):
    repo, _origen, hf = juguete
    (repo / "src" / "x.py").write_text("trabajo de horas\n")
    r = _deploy(repo, hf)
    assert r.returncode != 0 and "sin commit" in r.stdout
    assert (repo / "src" / "x.py").read_text() == "trabajo de horas\n"
    assert _git(hf, "branch") == "", "no tenía que publicar nada"


@pytest.mark.parametrize("caso", ["adelantado", "atrasado"])
def test_main_distinto_del_remoto_se_niega(juguete, caso):
    repo, _origen, hf = juguete
    (repo / "src" / "x.py").write_text("dos\n")
    _git(repo, "commit", "-qam", "dos")
    if caso == "atrasado":
        _git(repo, "push", "-q", "origin", "main")
        _git(repo, "reset", "-q", "--hard", "HEAD~1")
    r = _deploy(repo, hf)
    assert r.returncode != 0 and "origin/main" in r.stdout, r.stdout + r.stderr
    assert _git(hf, "branch") == ""


def test_si_falla_el_push_limpia_y_no_deja_rastro(juguete, tmp_path):
    repo, _origen, _hf = juguete
    r = _deploy(repo, tmp_path / "no_existe.git")
    assert r.returncode != 0
    assert _git(repo, "branch", "--show-current") == "main"
    assert "hf-deploy" not in _git(repo, "branch")
    assert len(_git(repo, "worktree", "list").splitlines()) == 1
