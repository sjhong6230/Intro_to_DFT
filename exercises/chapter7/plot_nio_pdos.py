from pathlib import Path
import re
import matplotlib.pyplot as plt
import numpy as np

def fermi(path):
    match=re.search(r"EFermi\s*=\s*([-+0-9.Ee]+)",path.read_text().splitlines()[0])
    if not match: raise ValueError(f"Cannot read EFermi from {path}")
    return float(match.group(1))

def read(path):
    a=np.loadtxt(path,comments="#")
    return a[:,0],a[:,1]+a[:,2]

def projected(folder,pattern):
    paths=sorted(folder.glob(pattern))
    if not paths: raise FileNotFoundError(folder/pattern)
    e,y=read(paths[0])
    for path in paths[1:]:
        e2,y2=read(path)
        if not np.allclose(e,e2): raise ValueError(f"Inconsistent grid: {path}")
        y+=y2
    return e,y

fig,axes=plt.subplots(2,1,figsize=(7.2,7.0),sharex=True,constrained_layout=True)
for ax,(name,title) in zip(axes,[("U0",r"PBE ($U=0$)"),("U4",r"PBE+$U$ ($U=4$ eV)")]):
    folder=Path(name); ef=fermi(folder/"NiO.dos")
    e,total=read(folder/"NiO.dos")
    e2,nid=projected(folder,"NiO.pdos_atm#*(Ni*)_wfc#*(d)")
    e2,op=projected(folder,"NiO.pdos_atm#*(O)_wfc#*(p)")
    e-=ef
    e2-=ef
    ax.plot(e,total,"k",lw=1.4,label="Total DOS")
    ax.plot(e2,nid,color="#D1495B",lw=1.4,label=r"Ni $3d$")
    ax.plot(e2,op,color="#2166AC",lw=1.4,label=r"O $2p$")
    ax.axvline(0,color="0.35",ls="--",lw=.9)
    ax.set(xlim=(-8,8),ylim=(0,12))
    ax.set_yticks([0,4,8,12], [0,4,8,12], fontsize=20)

axes[1].set_xticks([-8,-4,0,4,8], [-8,-4,0,4,8], fontsize=20)
axes[0].set_title(r"PBE ($U=0$)", fontsize=25)
axes[1].set_title(r"PBE+$U$ ($U=4$ eV)", fontsize=25)
axes[0].legend(frameon=False,loc="upper right",bbox_to_anchor=(1.0,1.1),fontsize=25)
axes[-1].set_xlabel(r"$E-E_{\rm F}$ (eV)", fontsize=25)
fig.supylabel("DOS (states/eV)", fontsize=25)
fig.savefig("NiO_DOS_PDOS.pdf",bbox_inches="tight")
