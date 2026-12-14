"""Step 2 check: closed forms t1 = asin(cos 2g / 2), a = sec t1, t2 = 90 deg - 2g, L(g), and the corner state X,
against the numerical optimum (run truncated_optimum.py first)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lif.zalgaller import phi, psi, ZETA
D = np.degrees
res = np.load("results/truncated_step1.npy", allow_pickle=True)
print(" g     t1=asin(cos2g/2)  a=sec t1 (opt)          t2=90-2g (opt)     L closed form   L numeric (2-param)   corner state X")
for g_, L2, L5, Lf, ae, x5, P in res:
    g = np.radians(g_)
    t1 = np.arcsin(np.cos(2 * g) / 2)
    L = 2 * (np.pi / 2 - 2 * g - t1) + 2 * np.sin(2 * g)
    X = np.array([-np.cos(2 * g), np.sin(2 * g)]) - 2 * np.sin(g) * np.array([np.sin(g), np.cos(g)])
    print(f"{g_:4.1f}  {D(t1):8.4f} (opt {D(x5[1]):8.4f})  {1/np.cos(t1):.5f} ({x5[0]:.5f})   {90 - 2*g_:6.2f} ({D(x5[2]):6.2f})   "
          f"{L:.7f}      {L2:.7f}   ({X[0]:+.6f}, {X[1]:+.1e})")
print("at g = psi:", D(psi), " closed form", 2 * (np.pi/2 - 2*psi - np.arcsin(np.cos(2*psi)/2)) + 2*np.sin(2*psi), " zeta", ZETA)
