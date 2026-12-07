r"""S36c: líneas HITRAN que faltan para C13 y para el SO2 (criterio.md §2).

Por qué: la tabla de H3 (`h3_h7/scripts_h3/lineas_hitran.py`) bajó líneas de 729 a 981 cm-1, que no alcanzan el borde
alto de C13 (la SRF FM4 llega a 1019 cm-1; con el ala de 25 cm-1 hacen falta líneas hasta 1045). Ahí está además la
banda de 9,6 µm del ozono. El SO2 no estaba: absorbe en la banda ν1 (~8,6 µm, C11) y débil en 2ν2 (~1035 cm-1, C13).

Mismo método que H3: hapi.fetch (hitran.org, sin cuenta), corte S >= 1e-27 cm-1/(molec cm-2) a 296 K, mismas
columnas. Datos crudos en D:\goes_notas\s36\s36c\rt_insumos\hitran.
Uso: python -I s36c_lineas.py   -> rt_insumos\lineas_ext.npz (H2O, CO2, O3, N2O, CH4 de 981 a 1045) y lineas_so2.npz
"""
import os

import numpy as np

INS = r"D:\goes_notas\s36\s36c\rt_insumos"
DL = os.path.join(INS, "hitran")
os.makedirs(DL, exist_ok=True)
import hapi  # noqa: E402

SMIN = 1e-27
ISOS = {1: (1, 2, 3, 4), 2: (1, 2, 3, 4), 3: (1,), 4: (1,), 6: (1, 2)}   # los mismos que H3
ISOS_SO2 = {9: (1, 2)}
COLS = ("nu", "sw", "gamma_air", "gamma_self", "n_air", "delta_air", "elower")


def bajar(isos, rangos, salida):
    hapi.db_begin(DL)
    cols = {k: [] for k in COLS + ("M", "I", "molmass")}
    for M, Is in isos.items():
        for I in Is:
            for a, b in rangos:
                name = f"M{M}_I{I}_{int(a)}_{int(b)}"
                if os.path.exists(os.path.join(DL, name + ".vacio")):
                    continue
                if not os.path.exists(os.path.join(DL, name + ".data")):
                    try:
                        hapi.fetch(name, M, I, a, b)
                    except Exception as e:  # noqa: BLE001  HITRAN responde error si el rango no tiene líneas
                        print(name, "sin lineas / error:", e, flush=True)
                        open(os.path.join(DL, name + ".vacio"), "w").write(str(e))
                        continue
                else:
                    hapi.storage2cache(name)
                v = hapi.getColumns(name, list(COLS))
                nu, sw = np.asarray(v[0]), np.asarray(v[1])
                k = sw >= SMIN
                for key, x in zip(COLS, v):
                    cols[key].append(np.asarray(x, dtype="float64")[k])
                cols["M"].append(np.full(k.sum(), M))
                cols["I"].append(np.full(k.sum(), I))
                cols["molmass"].append(np.full(k.sum(), hapi.molecularMass(M, I)))
                print(name, "lineas", len(nu), "con S>=1e-27:", int(k.sum()), flush=True)
    out = {k: np.concatenate(v) for k, v in cols.items()}
    np.savez_compressed(os.path.join(INS, salida), **out)
    print(salida, "total", len(out["nu"]), flush=True)


if __name__ == "__main__":
    bajar(ISOS, [(981.0, 1045.0)], "lineas_ext.npz")
    bajar(ISOS_SO2, [(729.0, 1045.0), (1094.0, 1271.0)], "lineas_so2.npz")
