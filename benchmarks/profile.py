from run_benchmarks import *
import tempfile,collections,re
stage=sys.argv[1]
v='original' if stage=='before' else 'optimized'
dst=B/stage
vg=dict(env,**{k:z for k,z in os.environ.items() if k.startswith('VALGRIND') or k=='PATH'})
def one(j):
    k,m=j
    cmd=command(v,k,m)
    vals=sp.run([exe,*cmd[1:]],stdout=sp.DEVNULL,stderr=sp.PIPE,check=True,text=True,env=env).stderr.strip()
    assert len(vals.split(','))==9,vals
    with tempfile.TemporaryFile() as f:
        sp.run(['valgrind','--tool=none','--trace-syscalls=yes',*cmd],stdout=sp.DEVNULL,stderr=f,check=True,env=vg)
        f.seek(0)
        counts=collections.Counter(line.split()[1].decode() for line in f if line.startswith(b'SYSCALL[') and b') ...' not in line)
    (dst/(k+m+'.sys')).write_text(''.join(f'{a} {n}\n' for a,n in sorted(counts.items())))
    print(k,m,vals,flush=True)
    return f'{k},{m or "default"},{vals},{sum(counts.values())}\n'
with tempfile.TemporaryDirectory() as tmp:
    exe=tmp+'/instrumented'
    sp.check_call(['gcc','-O2','profiling/heap.c',*Path(v).glob('*.o'),'-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=free','-o',exe])
    with cf.ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(one,sorted(jobs,key=lambda t:-cases[t[0]])))
    (dst/'profile.csv').write_text('case,mode,peak_B,total_B,malloc,calloc,realloc,free,live_B,unreachable_blocks,unreachable_B,syscalls\n'+''.join(rows))
