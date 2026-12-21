import os,sys,subprocess as sp,tempfile,shlex,hashlib,csv
from pathlib import Path
bins=[Path(x).resolve() for x in (sys.argv[1:] or ['original/tree','optimized/tree'])]
assert len(bins)==2
cases=['','-a','-d','-f','-L 2','-s','-h','-p','-u','-g','-D','-F','-r','-t','-U','-I *.tmp','-P *.c','--du','--prune','--dirsfirst','-J','-X','-H .','-aFf','-afL 2 -J','--du --prune -ah','-pugsDF --inodes --device','-X -a --inodes --device -pugsD','-J -a --inodes --device -pugsD','-D -c -r','-l -L 5','--sort=ctime --filesfirst','--sort=mtime --dirsfirst','--sort=size -r','--sort=version','--sort=none','--matchdirs -P src --prune','--filelimit 2','-C -F','-i -q','-N -Q','--condense','--du -l -L 4','--du -J --sort=size','-H . -a -D -pugs','-J --prune','-X --prune','-L 0','--bad-argument','--version','-t --dirsfirst -r','--timefmt %Y','--si -s','-a --gitignore','--info','-a --prune --condense']
def digest(b):return hashlib.sha256(b).hexdigest()
def check(w,args,locale):
    env=dict(LC_ALL=locale,TZ='UTC',PATH='/usr/bin:/bin',ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='halt_on_error=1')
    a,b=[sp.run([x,*args],env=env,capture_output=True,timeout=30) for x in bins]
    ok=(a.returncode,a.stdout,a.stderr)==(b.returncode,b.stdout,b.stderr) and a.returncode>=0
    w.writerow([locale,shlex.join(args),a.returncode,b.returncode,digest(a.stdout),digest(b.stdout),digest(a.stderr),digest(b.stderr),ok])
    if not ok:
        print(locale,args,a.returncode,b.returncode,a.stderr[:200],b.stderr[:200])
        for i,(x,y) in enumerate(zip(a.stdout,b.stdout)):
            if x!=y:print(a.stdout[max(i-40,0):i+80],b.stdout[max(i-40,0):i+80]);break
    return int(not ok)
bad=0
with open(os.getenv('DIFF_OUT','tests/results.csv'),'w') as out,tempfile.TemporaryDirectory() as tmp:
    w=csv.writer(out);w.writerow('locale argv original optimized stdout_A stdout_B stderr_A stderr_B equal'.split())
    here=os.getcwd();os.chdir(tmp)
    root=Path('data')
    for n in ['empty','src/lib/foo','noaccess','hidden/.nested','wide']: (root/n).mkdir(parents=True)
    for i,n in enumerate(['src/a.c','b.tmp','src/lib/foo/привет мир.c','a&<"\t','a\nb','.dot','noaccess/private','run','x'*240]):
        (root/n).write_text('x'*i);os.utime(root/n,(1600000000+i,)*2)
    for i in range(350):(root/'wide'/str(i)).touch()
    (root/'run').chmod(0o755)
    (root/'noaccess').chmod(0)
    (root/'link').symlink_to('src');(root/'broken').symlink_to('missing');(root/'src/back').symlink_to('..')
    os.mkfifo(root/'fifo')
    (root/'.gitignore').write_text('*.tmp\n')
    Path('input').write_text('aaa/bbb/ccc\naaa/ddd\nzzz\n')
    path=Path('deep');path.mkdir()
    for i in range(36):path=path/('z'*96);path.mkdir()
    (path/'end').touch()
    for loc in ['C','C.UTF-8']:
        for arg in cases:
            for target in ['data','data/wide']:
                bad+=check(w,shlex.split(arg)+[target],loc)
        for arg in ['data/empty','data/noaccess','missing','data/src/a.c','data/empty missing data/src','-f deep','--du deep','--fromfile input','--fromfile -J -D --inodes input','--fromfile --condense input','--fromfile -t input','--fromfile -X -pugsD input','-l data/src','-d data/']:
            bad+=check(w,shlex.split(arg),loc)
    (root/'noaccess').chmod(0o700)
    os.chdir(here)
print('differences:',bad)
sys.exit(bool(bad))
