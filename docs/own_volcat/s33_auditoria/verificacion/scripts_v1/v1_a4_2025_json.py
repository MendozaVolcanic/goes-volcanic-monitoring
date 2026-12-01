"""V1, A4 (ID 403): disparos del anillo en 2025 por dia y mitad del dia UTC, desde el detalle por cuadro que ya esta
en s31d_sesgo_se/resultados/s31d_resultado.json (M1_M2_2025.por_cuadro: dia, hora, tajada k, y la probabilidad de que
el disparo caiga al SE segun M1 (p1, mascara real y ruido igual) y M2 (p2, cada pixel de sus propios residuos)).
Solo lectura."""
import json, os, collections
OV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
d = json.load(open(os.path.join(OV, "s31d_sesgo_se", "resultados", "s31d_resultado.json"), encoding="utf-8"))
pc = d["M1_M2_2025"]["por_cuadro"]
SE = (4, 5, 6)
por = collections.defaultdict(list)
for x in pc:
    por[(x["dia"], "12a24" if int(x["hora"][:2]) >= 12 else "00a12")].append(x)
for m in ("12a24", "00a12"):
    print("==", m, "==")
    tot = se = nd = todo = nada = 0; e1 = e2 = 0.0
    for (dia, mm), v in sorted(por.items()):
        if mm != m:
            continue
        ks = collections.Counter(x["k"] for x in v)
        nse = sum(x["k"] in SE for x in v)
        tot += len(v); se += nse; nd += 1; todo += nse == len(v); nada += nse == 0
        e1 += sum(x["p1"] for x in v); e2 += sum(x["p2"] for x in v)
        print(f"  {dia}: {len(v):2d} disparos, {v[0]['hora']} a {v[-1]['hora']}; tajadas {dict(sorted(ks.items()))}; SE {nse}; "
              f"esperado M2 {sum(x['p2'] for x in v):.1f}")
    print(f"  total {se} de {tot} al SE ({se / tot:.2f}); dias {nd}; con todo al SE {todo}; con nada al SE {nada}; "
          f"esperado M1 {e1:.1f} ({e1 / tot:.2f}); esperado M2 {e2:.1f} ({e2 / tot:.2f})")
