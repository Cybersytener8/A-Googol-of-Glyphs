"""Generate the three-scale illustration directly from canonical geometry."""
import re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
from matplotlib.colors import Normalize
src = Path(__file__).with_name("index.html").read_text()
vertices = np.array([(int(x),int(y)) for x,y in re.findall(r'\[(\d+),(\d+)\]',re.search(r'const POLYGON = \[(.*?)\];',src,re.S)[1])])/1000
N=10**100
q=333
def F(n,b):
    h=1<<b
    return h*(n//(2*h))+max(0,n%(2*h)-h)
def coverage(lo,hi):
    w=sum(F(hi,b)-F(lo,b) for b in range(q))/(hi-lo)
    return 100*(.159239-16e-6*np.pi*w)
def glyph(rank):
    points=[*vertices,vertices[0]]
    codes=[MPath.MOVETO]+[MPath.LINETO]*(len(vertices)-1)+[MPath.CLOSEPOLY]
    # Opposite winding to the clockwise screen-coordinate polygon.
    theta=np.linspace(0,-2*np.pi,17)
    for b in range(q):
        if (rank>>b)&1:
            cx=(453+12*(b%9))/1000
            cy=(275+10*(b//9))/1000
            points.extend(np.c_[cx+.004*np.cos(theta),cy+.004*np.sin(theta)])
            codes.extend([MPath.MOVETO]+[MPath.LINETO]*15+[MPath.CLOSEPOLY])
    return MPath(np.array(points),codes)
fig,axs=plt.subplots(1,3,figsize=(11,3.7),layout='constrained')
vals=np.array([coverage(t*10**98,(t+1)*10**98) for t in range(100)]).reshape(10,10)
im=axs[0].imshow(vals,cmap='viridis',interpolation='nearest')
cb=fig.colorbar(im,ax=axs[0],orientation='horizontal',fraction=.06,pad=.06)
cb.set_label('Ink coverage (%)',fontsize=8); cb.ax.tick_params(labelsize=8)
axs[0].set_title('Depth 1 · aggregate tiles',fontsize=11)
# Deterministic sample tile with richly perforated shapes.
prefix=int('31415926535897932384626433832795028841971693993751'*2) % 10**98
base=prefix*100
for i in range(100):
    p=glyph(base+i)
    v=p.vertices+np.array([i%10,i//10])
    axs[1].add_patch(PathPatch(MPath(v,p.codes),facecolor='#203e65',edgecolor='none'))
axs[1].set(xlim=(0,10),ylim=(10,0),aspect='equal')
axs[1].set_title('Depth 49 · 100 glyphs',fontsize=11)
p=glyph(base+42)
axs[2].add_patch(PathPatch(p,facecolor='#203e65',edgecolor='none'))
axs[2].set(xlim=(0,1),ylim=(1,0),aspect='equal')
axs[2].set_title('Depth 50 · one glyph',fontsize=11)
for ax in axs: ax.set_xticks([]);ax.set_yticks([]);[sp.set_visible(False) for sp in ax.spines.values()]
fig.savefig(Path(__file__).with_name('figure1.png'),bbox_inches='tight',dpi=220)
