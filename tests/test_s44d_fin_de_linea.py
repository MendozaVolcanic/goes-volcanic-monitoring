"""Los .sh se bajan con LF también en Windows: con CRLF bash no corre el despliegue."""
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_los_sh_salen_con_lf():
    r = subprocess.run(["git", "check-attr", "eol", "scripts/deploy_hf.sh"], cwd=RAIZ,
                       capture_output=True, text=True, check=True)
    assert r.stdout.strip().endswith("eol: lf")


def test_los_ps1_son_ascii():
    """PowerShell 5.1 lee un .ps1 sin BOM en ANSI: una raya larga termina en comilla y
    corta la cadena. setup_localhost.ps1 no llegaba ni a partir."""
    for p in (RAIZ / "scripts").glob("*.ps1"):
        assert p.read_bytes().isascii(), p.name
