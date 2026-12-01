"""V1, A1: (a) el mismo recuento de corrimiento.py pero con la tabla que uso S27a (S26a, percentil 4,75, zona);
(b) correlacion entre pixeles del corrimiento de noche y de tarde (cifras de v1_a1_forma_salida.txt).
Solo lectura."""
import csv
import numpy as np
from scipy import stats

r = [x for x in csv.DictReader(open(r"D:\goes_notas\s26\s26a\tabla_2026.csv")) if x["ev_z"] == "1" and x["S_z"] not in ("", "nan")]
h = lambda x: int(x["hora"][:2])
for nombre, sel in (("noche 03-09 UTC", lambda x: 3 <= h(x) < 9), ("tarde 15-21 UTC", lambda x: 15 <= h(x) < 21)):
    q = [x for x in r if sel(x) and x["clase"] != "P"]
    S = np.array([float(x["S_z"]) for x in q]); U = np.array([float(x["U_z"]) for x in q]); F = np.array([int(x["F_z"]) for x in q])
    print(nombre, "n", len(q), "F_z", int(F.sum()), round(F.mean(), 3), "S<=U", round(float(np.mean(S <= U)), 3))
    for d in (0.10, 0.20, 0.24, 0.30):
        print("   quitando", d, "K:", round(float(np.mean(S + d <= U)), 3))
noche = [.007, -.157, -.142, -.029, -.049, -.166, -.199, -.064, -.217, -.275, -.287]
tarde = [-.117, -.086, -.212, -.246, -.351, -.234, .027, -.054, -.274, -.118, -.247]
print("corrimiento por pixel, noche contra tarde (11 pixeles): Pearson", np.round(stats.pearsonr(noche, tarde), 3),
      "Spearman", np.round(stats.spearmanr(noche, tarde), 3))
