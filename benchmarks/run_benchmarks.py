from generate_dataset import *
import subprocess as sp, concurrent.futures as cf
B=Path('benchmarks')
jobs=[(k,'') for k in cases]+[('p100000',m) for m in '-a -d -f -s -U --du --prune -J'.split()]+[('b500000','--du')]
env=dict(LC_ALL='C',TZ='UTC',PATH='/usr/bin:/bin')
def command(v,k,m):
    return [v+'/tree',*m.split(),str(root(k))]
def run(job):
    k,m=job
    vs={'before':['original'],'after':['optimized'],'control':['original','optimized'],'comparison':['original','optimized']}[stage]
    rows=[]
    for i in range(-3,20):
        for j,v in enumerate(vs[::-1] if i%2 else vs):
            out=sp.check_output(['benchmarks/scripts/measure',*command(v,k,m)],env=env,text=True)
            if i>=0:rows.append(f'{k},{cases[k]},{m or "default"},{v},{i},{j},'+out)
    (B/stage/(k+m+'.csv')).write_text(header+''.join(rows))
    print(stage,k,m,flush=True)
    return rows
header='case,n,mode,version,run,order,rss_kib,ms,user_ms,sys_ms,minor,major\n'
if __name__=='__main__':
    stage=sys.argv[1]
    with cf.ThreadPoolExecutor(int(os.getenv('WORKERS',6))) as pool:
        series=list(pool.map(run,sorted(jobs,key=lambda t:-cases[t[0]])))
    (B/stage/'runs.csv').write_text(header+''.join(sum(series,[])))
