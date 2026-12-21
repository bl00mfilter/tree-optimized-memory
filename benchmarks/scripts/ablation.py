import sys,csv,os,subprocess as sp,tempfile
from pathlib import Path
sys.path.insert(0,'benchmarks')
from run_benchmarks import *
with tempfile.TemporaryDirectory() as d, open('profiling/'+sys.argv[1]+'.csv','w') as f:
    v=sys.argv[2]
    exe=d+'/tracked'
    sp.check_call(['gcc','-O2','profiling/heap.c',*Path(v).glob('*.o'),'-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=free','-o',exe])
    print('case,peak_B,total_B,malloc,calloc,realloc,free,live_B,unreachable_blocks,unreachable_B,run,rss_kib,ms,user_ms,sys_ms,minor,major',file=f)
    for k in ('w10000','w50000'):
        cmd=command(v,k,'')
        vals=sp.run([exe,*cmd[1:]],stdout=sp.DEVNULL,stderr=sp.PIPE,check=True,text=True,env=env).stderr.strip()
        for i in range(-3,20):
            out=sp.check_output(['benchmarks/scripts/measure',*cmd],env=env,text=True)
            if i>=0:f.write(f'{k},{vals},{i},'+out)
