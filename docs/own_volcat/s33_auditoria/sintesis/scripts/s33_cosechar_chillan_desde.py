r"""S33: sigue la cosecha VOLCAT de Chillán (Chile_Central_2_km) de S32c después del 28-11.

Por qué existe: la verificación de S33 (hallazgo 902, V1) abre una prueba por día que necesita días con y sin VOLCAT
posteriores al 27-11. SSEC guarda unos 30 días: lo que no se baja se pierde. El script de S32c tiene la ventana fija
hasta el 28-11; éste reúsa su lógica tal cual (mismo manifiesto, misma carpeta
D:\goes_notas\s32\s32c\volcat\Chile_Central_2_km\, fuera del repositorio) y sólo mueve la ventana. No clasifica nada
y no mira los cuadros: guardar no es medir.

Uso: python -I -B s33_cosechar_chillan_desde.py [--desde 2026-11-29] [--piso-gb 6.5]
"""
import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "s32c_chillan_congelado" / "scripts"))
import s32c_cosechar_volcat as K  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", default="2026-11-29")
    ap.add_argument("--piso-gb", default="6.5")
    a = ap.parse_args()
    K.DESDE, K.HASTA = f"{a.desde}_00-00-00", "2099-12-31_23-59-59"
    sys.argv = [sys.argv[0], "--piso-gb", a.piso_gb]
    sys.exit(K.main())
