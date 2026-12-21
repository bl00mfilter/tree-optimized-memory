from pathlib import Path
import re,sys,shutil
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import t
B=Path('benchmarks')
single='before' in sys.argv
stages=['before'] if single else ['before','after','comparison']
out=B/'before'/'graphs' if single else B/'graphs'
out.mkdir(exist_ok=True)
def stats(stage):
    data=pd.read_csv(B/stage/'runs.csv')
    if not single: shutil.copy(B/stage/'runs.csv','results/raw/'+stage+'.csv')
    key=['case','mode','n','version']
    g=data.groupby(key,sort=False)
    rows=[]
    for ids,d in g:
        assert sorted(d.run)==list(range(20))
        for metric in data.columns[6:]:
            x=d[metric];a=x.mean();err=x.std()*t.ppf(.975,len(x)-1)/np.sqrt(len(x))
            rows.append([*ids,metric,a,x.median(),x.min(),x.max(),x.std(),a-err,a+err])
    pd.DataFrame(rows,columns=key+'metric mean median min max sd low95 high95'.split()).to_csv(B/stage/'stats.csv',index=False)
    if stage in ['comparison','control']:
        paired=data.pivot(index=['case','mode','run'],columns='version',values=data.columns[6:])
        diff=paired.xs('optimized',level=1,axis=1)-paired.xs('original',level=1,axis=1)
        gg=diff.groupby(level=[0,1])
        dd=gg.mean().stack().to_frame('delta')
        e=gg.std().stack()*t.ppf(.975,19)/np.sqrt(20)
        dd['low95']=dd.delta-e;dd['high95']=dd.delta+e
        dd.rename_axis(['case','mode','metric']).to_csv(B/stage/'paired.csv')
    return data
for stage in stages:data=stats(stage)
if not single and (B/'control'/'runs.csv').exists():stats('control')
colors=['#bf363c','#128154']
labels=['Оригинал','Оптимизация']
def save(name,y,x='',legend=True):
    ax=plt.gca();ax.set_ylabel(y);ax.set_xlabel(x)
    ax.grid(axis='y',alpha=.25);ax.spines[['right','top']].set_visible(False)
    if legend:ax.legend(frameon=False,fontsize=9)
    plt.tight_layout()
    for ext in ['png','svg']:plt.savefig(out/(name+'.'+ext),dpi=170)
    plt.close()
def figure(w=8,h=3.35):plt.figure(figsize=(w,h))
sets=[];figdata=[]
for i,v in enumerate(['original','optimized'][:1 if single else 2]):
    d=data[data.version==v]
    ds=B/stages[i]
    p=pd.read_csv(ds/'profile.csv')
    p['alloc']=p.malloc+p.calloc+p.realloc
    a=d.groupby(['case','mode','n'])[list(data.columns[6:])].mean().reset_index().merge(p,on=['case','mode'])
    a['id']=a['case']+a['mode'].replace({'default':''})
    a=a.set_index('id')
    base=a.loc['w0','rss_kib']
    a['B_per_object']=(a.rss_kib-base)*1024/a.n.replace(0,np.nan)
    a['heap_B_per_object']=(a.peak_B-a.loc['w0','peak_B'])/a.n.replace(0,np.nan)
    sets.append(a)
    m=ds.joinpath('massif.out').read_text()
    f=pd.DataFrame([(int(u),int(z)) for u,z in re.findall(r'time=(\d+)\nmem_heap_B=(\d+)',m)],columns=['ms','bytes'])
    f.to_csv(ds/'massif.csv',index=False);figdata.append(f)
    if not single:shutil.copy(ds/'profile.csv','results/raw/'+stages[i]+'-profile.csv')
def fmt(i):return dict(label=labels[i],color=colors[i])
figure()
for i,f in enumerate(figdata):plt.plot(f.ms,f.bytes/1048576,**fmt(i))
save('timeline','Куча Massif, МиБ','Время под Valgrind, мс · один запуск на 10 000 файлов')
for prefix,col,name,unit,k in [('w','rss_kib','rss','Пиковый RSS, МиБ',1024),('w','peak_B','heap','Пик кучи tree, МиБ',1048576),('w','ms','time','Время, мс',1),('w','alloc','alloc','Выделения, вызовы',1),('w','B_per_object','per_file','RSS сверх базы, байт/файл',1),('d','rss_kib','depth','Пиковый RSS, МиБ',1024),('n','rss_kib','length','Пиковый RSS, МиБ',1024)]:
    figure()
    for i,a in enumerate(sets):
        b=a[a.index.str.fullmatch(prefix+'[1-9][0-9]*')].copy()
        b['x']=b.index.str[1:].astype(int);b=b.sort_values('x')
        err=None
        if col in ['ms','rss_kib','B_per_object']:
            sd=data[data.version==['original','optimized'][i]].groupby('case')['ms' if col=='ms' else 'rss_kib'].std().reindex(b.index)
            err=sd*1024/b.n if col=='B_per_object' else sd/k
        plt.errorbar(b.x,b[col]/k,yerr=err,capsize=3,marker='o',**fmt(i))
    if prefix=='w':plt.xscale('log')
    save(name,unit,dict(w='Число файлов',d='Глубина, уровни',n='Длина имени, байт')[prefix]+(' · ±σ' if err is not None else ' · один профиль'))
if single:sys.exit()
a,b=sets
s=a[['case','mode','n']].copy()
cols={}
for c in a.columns[3:]:
    cols[c+'_before']=a[c];cols[c+'_after']=b[c];cols[c+'_delta']=b[c]-a[c]
    cols[c+'_pct']=100*(b[c]-a[c])/a[c].replace(0,np.nan)
s=s.join(pd.DataFrame(cols))
s['saving_pct']=-s.rss_kib_pct
s.to_csv(B/'summary.csv');shutil.copy(B/'summary.csv','results')
keys=[k for k in a.index if k!='w0'];x=np.arange(len(keys))
for c,name,y,k in [('rss_kib','scenarios','RSS, МиБ',1024),('ms','runtime','Время, мс',1),('alloc','calls','Число выделений',1),('rss_kib','savings','Экономия RSS, %',1024)]:
    figure(11,4.5)
    for i,z in enumerate(sets):
        val=z.loc[keys,c]/k
        d=data[data.version==['original','optimized'][i]].copy()
        d['id']=d['case']+d['mode'].replace({'default':''})
        err=d.groupby('id')[c].std().reindex(keys)/k if c!='alloc' else None
        if name=='savings':
            if i==0:plt.axhline(0,**fmt(i));continue
            val=s.loc[keys,'saving_pct']
            err=d.groupby('id').rss_kib.std().reindex(keys)*100/a.loc[keys,'rss_kib']
            plt.bar(x,val,yerr=err,capsize=2,**fmt(i))
        else:plt.bar(x+(i-.5)*.38,val,.38,yerr=err,capsize=2,**fmt(i))
    plt.xticks(x,keys,rotation=60,ha='right',fontsize=8)
    save(name,y,'Один профиль' if c=='alloc' else ('±σ после / среднее до' if name=='savings' else 'Среднее ±σ'))
shutil.copytree(out,'results/graphs',dirs_exist_ok=True)
