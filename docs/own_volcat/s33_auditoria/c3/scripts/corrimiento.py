import csv, numpy as np
r=[x for x in csv.DictReader(open(r"D:\goes_notas\s25\s25a\tabla_2026.csv")) if x['evaluado']=='1' and x['S'] not in ('','nan') and x['U'] not in ('','nan')]
def h(x): return int(x['hora'][:2])
for nombre,sel in (("noche 03-09 UTC",lambda x:3<=h(x)<9),("tarde 15-21 UTC",lambda x:15<=h(x)<21)):
    q=[x for x in r if sel(x) and x['clase']!='P']
    S=np.array([float(x['S']) for x in q]);U=np.array([float(x['U']) for x in q]);F=np.array([int(x['F']) for x in q])
    print(nombre,"n",len(q),"F (2 seguidos)",round(F.mean(),3),"S<=U",round(np.mean(S<=U),3))
    for d in (0.10,0.20,0.24,0.30):
        print("   quitando un corrimiento de",d,"K: S+d<=U",round(np.mean(S+d<=U),3))
    print("   mediana S-U",round(float(np.median(S-U)),3))
