r"""S36d post hoc (no decide): la misma medida con el filtro de calidad relajado.

Por qué: la línea base roja no pasó porque casi ningún día de MOUNTS en Planchón-Peteroa era evaluable con
qa_value > 0,5. En el día más fuerte (26-10-2025, 1.970 t) los píxeles junto al volcán tienen 3,5 a 4 DU pero
qa_value 0,49. Desde la versión 2 el qa_value incluye nubes, nieve o hielo y "posible contaminación por SO2
volcánico" (Readme 2.10, sección 3.1), así que el filtro recomendado puede sacar justo la pluma o la cumbre nevada.
Aquí se repite todo (umbral de controles incluido) con qa_value > 0,2 y > 0 (todo píxel procesado), para ver si el
método recupera los días de MOUNTS y qué pasa entonces con Chillán. Es post hoc: no cambia la lectura del criterio.

Uso: python -I s36d_posthoc_qa.py   (con S36D_L2 si los recortes no están en D:)
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36d_medir as M  # noqa: E402

if __name__ == "__main__":
    for qa in (20, 0):
        M.QA_MIN = qa
        print(f"===== post hoc qa_value > {qa / 100:.1f} =====")
        M.main(salida=f"s36d_posthoc_qa{qa:02d}.json")
