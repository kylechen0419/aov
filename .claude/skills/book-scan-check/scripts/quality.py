import numpy as np,glob,sys,json
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
def f(fn):
    im=Image.open(fn).convert('RGB');a=np.asarray(im.resize((300,420)),dtype=np.float32)
    L=a.mean(2);paper=np.percentile(L,92)
    # shadow: paper brightness per cell
    cells=[np.percentile(L[i*105:(i+1)*105,j*75:(j+1)*75],90) for i in range(4) for j in range(4)]
    shadow=float(paper-min(cells))
    # tint
    tint=0
    for i in range(4):
        for j in range(4):
            c=a[i*105:(i+1)*105,j*75:(j+1)*75];Lc=c.mean(2);q=c[Lc>np.percentile(Lc,60)];mu=q.mean(0);tint=max(tint,float(mu.max()-mu.min()))
    # ghost: faint gray fraction vs dark ink
    faint=((L>paper-55)&(L<paper-18)).mean();dark=(L<paper-90).mean()
    ghost=float(faint/(dark+0.01))
    # blur: weakest text cell sharpness at full-ish res
    g=np.asarray(im.convert('L').resize((707,1000)),dtype=np.float32)[80:920,50:657]
    l=np.abs(4*g[1:-1,1:-1]-g[:-2,1:-1]-g[2:,1:-1]-g[1:-1,:-2]-g[1:-1,2:])
    s=[]
    for i in range(6):
        for j in range(3):
            gc=g[i*140:(i+1)*140,j*202:(j+1)*202];ink=(gc<gc.max()-80).mean()
            if np.median(gc)<190 or ink<.04 or ink>.3: continue
            s.append(float(np.percentile(l[i*140:(i+1)*140,j*202:(j+1)*202],99)))
    blur=min(s) if len(s)>=3 else None
    return int(fn.split('/p')[1][:3]),shadow,tint,ghost,blur
bk=sys.argv[1]
with ProcessPoolExecutor() as ex: r=list(ex.map(f,sorted(glob.glob(bk+'/book/p*.jpg'))))
json.dump(r,open(bk+'/q.json','w'))
med=lambda i:np.median([x[i] for x in r if x[i] is not None])
ms,mt,mg,mb=med(1),med(2),med(3),med(4)
out={}
for k,sh,t,gh,b in r:
    why=[]
    if sh>ms+35: why.append('影')
    if t>mt+6: why.append('色')
    if gh>mg*2.2 and gh>1: why.append('透')
    if b is not None and b<mb*0.62: why.append('糊')
    if why: out[k]=''.join(why)
print(bk,len(r),'med',round(ms),round(mt,1),round(mg,2),round(mb),len(out));print(out)
