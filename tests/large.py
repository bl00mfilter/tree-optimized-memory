from pathlib import Path
import subprocess as sp,sys,hashlib,csv
sys.path.insert(0,'benchmarks')
from run_benchmarks import *
def output(cmd):
    p=sp.Popen(cmd,stdout=sp.PIPE,stderr=sp.PIPE,env=env)
    h=hashlib.sha256()
    for block in iter(lambda:p.stdout.read(1048576),b''):h.update(block)
    errors=p.stderr.read()
    return p.wait(),h.hexdigest(),hashlib.sha256(errors).hexdigest()
with open('tests/large.csv','w') as f:
    w=csv.writer(f);w.writerow(['case','mode','codeA','shaA','errA','codeB','shaB','errB','same'])
    for k,m in jobs:
        a,b=[output(command(v,k,m)) for v in ['original','optimized']]
        w.writerow([k,m or 'default',*a,*b,a==b]);f.flush()
        assert a==b and a[0]==0,(k,m,a,b)
