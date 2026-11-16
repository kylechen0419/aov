import numpy as np,glob,sys
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
def run(flags):
    best=c=0
    for x in flags: c=c+1 if x else 0;best=max(best,c)
    return best
def f(fn):
    g=np.asarray(Image.open(fn).convert('L').resize((400,560)),dtype=np.float32)
    H,W=g.shape;paper=np.percentile(g,90);ink=g<paper-70
    rows=[]
    for b in range(0,H-8,8):
        cols=np.where(ink[b:b+8].sum(0)>1)[0]
        rows.append((cols[0],cols[-1],len(cols)) if len(cols)>25 else None)
    tx=[r for r in rows if r]
    if len(tx)<15: return None
    mL=np.median([r[0] for r in tx]);mR=np.median([r[1] for r in tx])
    L=run([bool(r) and r[0]>mL+30 for r in rows]);R=run([bool(r) and r[1]<mR-30 and r[2]>60 for r in rows])
    return int(fn.split('/p')[1][:3]),L,R
for bk in sys.argv[1:]:
    with ProcessPoolExecutor() as ex: r=[x for x in ex.map(f,sorted(glob.glob(bk+'/book/p*.jpg'))) if x]
    print(bk,[(k,l,rr) for k,l,rr in r if l>=4 or rr>=5])
