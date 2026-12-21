import sys,os
from pathlib import Path
sys.path.insert(0,'benchmarks')
import run_benchmarks as r
r.stage='control'
out=r.B/r.stage
out.mkdir(exist_ok=True)
rows=[]
for job in [('b500000','--du'),('w500000',''),('w100000','')]:
    rows.extend(r.run(job))
(out/'runs.csv').write_text(r.header+''.join(rows))
