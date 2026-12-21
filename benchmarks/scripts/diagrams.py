import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path
def start(h):
    global ax
    f,ax=plt.subplots(figsize=(10,h))
    ax.set(xlim=(0,10),ylim=(0,h));ax.axis('off')
def box(x,y,w,s,c='#174866',fill='#ebf4f8',size=11):
    ax.add_patch(FancyBboxPatch((x,y),w,.64,boxstyle='round,pad=0.015,rounding_size=.06',edgecolor=c,facecolor=fill))
    ax.text(x+w/2,y+.32,s,ha='center',va='center',fontsize=size,color=c)
def arrow(a,b,c,d):
    ax.annotate('',xy=(c,d),xytext=(a,b),arrowprops=dict(arrowstyle='->',color='#36556a',lw=1.6))
def save(n):
    plt.tight_layout(pad=.1)
    for d in ['benchmarks/graphs','results/graphs']:
        for e in ['png','svg']:plt.savefig(Path(d)/(n+'.'+e),dpi=170,bbox_inches='tight')
    plt.close()
start(3.55)
box(.15,1.43,2,'main\nфлаги и пути')
box(2.85,2.67,2.86,'Обычный обход\nread_dir')
box(2.85,.23,2.86,'Полное дерево\nunix_getfulltree')
box(6.4,2.67,3.4,'Список одного каталога\nи списки предков')
box(6.4,.23,3.4,'Вложенные списки\nс итогами поддеревьев')
box(6.4,1.43,3.4,'listdir · печать и рекурсия\nfree_dir при возврате','#116961','#ecf6f0')
for y in [2.99,.55]:
    arrow(2.15,1.75,2.85,y);arrow(5.71,y,6.4,y)
arrow(8.1,2.67,8.1,2.07);arrow(8.1,.87,8.1,1.43)
save('walk')
start(3.15)
for y,t in [(2.35,'До'),(1.3,'После'),(.25,'Полная запись')]:
    ax.text(.06,y+.32,t,ha='left',va='center',fontsize=11,weight='bold')
    box(1.9,y,1.25,'слот · 8 Б')
    arrow(3.15,y+.32,3.76,y+.32)
box(3.76,2.35,3.65,'_info · 168 Б','#9f3440','#fcf1f2')
box(8.1,2.35,1.75,'имя · 17 Б','#9f3440','#fcf1f2')
arrow(7.41,2.67,8.1,2.67)
box(3.76,1.3,2.6,'_info · 112 Б','#116961','#eaf6ee')
box(6.37,1.3,1.77,'имя · 17 Б','#116961','#c9ebd8')
box(3.76,.25,2.6,'_info · 112 Б')
box(6.37,.25,1.35,'meta · 56 Б',size=10)
box(8.4,.25,1.45,'имя · 17 Б',size=10)
arrow(7.72,.57,8.4,.57)
save('layout')
