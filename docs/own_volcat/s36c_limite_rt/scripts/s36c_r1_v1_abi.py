import sys, numpy as np
sys.path.insert(0, r"C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\competent-leakey-eede80\docs\own_volcat\s36c_limite_rt\scripts")
import s36c_optica as O
SRF = {11: r"D:\goes_cache\rt\srf\ABI_FM4_10Mar2016_CH11.SRF", 14: r"D:\goes_cache\rt\srf\ABI_FM4_10Mar2016_CH14.SRF", 15: r"D:\goes_cache\rt\srf\ABI_FM4_10Mar2016_CH15.SRF"}
def banda(b, n=30):
    a = np.loadtxt(SRF[b]); nus = np.linspace(a[:,0].min(), a[:,0].max(), n); s = np.interp(nus, a[:,0], a[:,1]); return nus, s/s.sum()
for esp, re in (("ceniza", 2.0), ("agua", 10.0)):
  for sg in (1.5, 2.0):
    f = {}
    for b in (11, 14, 15):
        nus, s = banda(b); op = O.optica(esp, re, sg, nus, fase=False)
        f[b] = ((1 - op["w"]*op["g"]) * op["kext"] * s).sum(); 
        if b == 14: k14 = (op["kext"]*s).sum(); w14=(op["w"]*s).sum(); g14=(op["g"]*s).sum()
    print(esp, re, sg, "b(12,11)=%.3f b(8.5,11)=%.3f  kext14=%.3f m2/g w=%.2f g=%.2f" % (f[15]/f[14], f[11]/f[14], k14, w14, g14))
