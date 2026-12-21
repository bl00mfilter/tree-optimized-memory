import random,os,sys
from pathlib import Path
SEED=731
def root(k):
    return Path(os.getenv('TREE_DATA','/tmp/tree-lab') if k.startswith(('b','p','x')) else os.getenv('TREE_WIDE','/dev/shm/tree-lab'))/k
sizes={'w':[0,100,1000,10000,50000,100000,500000],'d':[50,100,300,500],'b':[10000,100000,500000],'n':[16,64,128,240],'p':[100000],'x':[100000]}
cases={t+str(j):100000 if t=='n' else j for t,L in sizes.items() for j in L}
def create(k,n):
    a=root(k); t=k[0]; rng=random.Random(SEED)
    a.parent.mkdir(parents=True,exist_ok=True)
    if a.exists():
        if not (a.parent/(k+'.done')).exists(): raise RuntimeError(f'Incomplete {a}')
        return
    a.mkdir()
    def files(d,m,width=16,ext='.txt'):
        order=list(range(m));rng.shuffle(order)
        for i in order:
            os.close(os.open(d/(str(i).zfill(width-len(ext))+ext),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600))
    if t in 'wn': files(a,n,int(k[1:]) if t=='n' else 16)
    if t=='d':
        for _ in range(n): a=a/'d';a.mkdir()
    if t=='b':
        dirs=[a]
        for i in range(1,n//100+1):
            d=dirs[(i-1)//10]/str(i);d.mkdir();dirs.append(d);files(d,99)
    if t=='p':
        for i in range(1000):
            d=a/f'module{i}';d.mkdir()
            for name,ext in [('src','.kt'),('build','.class'),('deps','.jar'),('src/internal','.java')]:
                (d/name).mkdir();files(d/name,23,16,ext)
            (d/'empty').mkdir();(d/'.env').touch();(d/'current').symlink_to('src')
    if t=='x':
        for i in range(100):
            files(a,999);a=a/'z';a.mkdir()
    root(k).with_suffix('.done').write_text(str(SEED))
if __name__=='__main__':
    for k in sys.argv[1:] or cases: create(k,cases[k])
