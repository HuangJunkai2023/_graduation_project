"""Print-scale figures. Counts are read from the validated study files. No model calls."""
from pathlib import Path
from collections import defaultdict
from io import BytesIO
import json,sys
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
O=Path(__file__).resolve().parents[1]
V=O/'validation'
def read(path):return json.loads(path.read_text(encoding='utf8'))
facts=read(V/'facts.json')
checks=read(V/'item_checks.json')
pairs=read(O.parent/'midterm-v2/research/clause_result.json')['identifier_prefix']
categories=['term','clause','edition','follow_up']
def aggregate():
    sys.path.insert(0,str(O.parent/'midterm-v2/source'))
    import midterm_checks as m
    b,g,r=m.load()
    assert b['freeze_sha256']==facts['freeze']==checks['freeze']
    agg={}
    for arm in ['B1','B2','B3']:
        d=defaultdict(lambda:[0,0,0])
        for k,row in r[arm].items():
            if row['answerable']:
                a=d[row['question_snapshot']['category']]
                a[0]+=1
                a[1]+=int(row['metrics']['recall_at_5'])
                a[2]+=g[arm,k]['correct']
        agg[arm]=dict(d)
    return {'freeze':b['freeze_sha256'],'order':['answerable','top_five_hit','fully_correct'],'category_counts':agg}
def verify():
    src=read(V/'report_categories.json')
    assert src['freeze']==facts['freeze']
    for arm,d in src['category_counts'].items():
        assert [d[k][0] for k in categories]==[12,24,16,12]
        for j,metric in enumerate(['recall_at_5','answer_correctness'],1):
            assert sum(v[j] for v in d.values())==facts['arms'][arm][metric][0]
    return src['category_counts']
blue='#164C83';teal='#006F69';ink='#162F45';muted='#405B70';rust='#984018'
pale='#E9F1F8';aqua='#E0F1EE';line='#ADC1D2';sand='#FBE9DC'
mpl.rcParams.update({'font.family':'Arial','axes.unicode_minus':False})
W=380
def new(h):
    global ax,fig
    fig=plt.figure(figsize=(W/72,h/72),dpi=180)
    ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,W);ax.set_ylim(h,0);ax.axis('off')
def rect(x,y,w,h,c):ax.add_patch(Rectangle((x,y),w,h,color=c,linewidth=0))
def label(x,y,s,size=9,c=ink,b=False,ha='center'):
    ax.text(x,y,s,size=size,ha=ha,va='center',color=c,weight='bold' if b else 'normal')
def arrow(x1,y1,x2,y2):
    ax.annotate('',(x2,y2),(x1,y1),arrowprops=dict(arrowstyle='-|>',color=muted,lw=1.1,shrinkA=0,shrinkB=0,mutation_scale=9))
def output():
    fig.canvas.draw()
    ren=fig.canvas.get_renderer()
    for t in ax.texts:
        if t.get_text():
            r=t.get_window_extent(ren)
            assert r.x0>=-1 and r.x1<=fig.bbox.width+1 and r.y0>=-1 and r.y1<=fig.bbox.height+1,t.get_text()
    buf=BytesIO();fig.savefig(buf,dpi=360,format='png',facecolor='white');plt.close(fig)
    return buf.getvalue()
def flow():
    new(112)
    for x,head,sub in [(0,'Source files','PDF and DOCX'),(134,'Passage index','3,341 text blocks'),(268,'Search indexes','BM25 and BGE-M3')]:
        rect(x,2,112,36,pale);label(x+56,13,head,10,blue,True);label(x+56,27,sub)
    arrow(114,20,131,20);arrow(248,20,265,20);arrow(324,39,324,55)
    for x,head,sub in [(268,'Select and rank','Edition, then top 5'),(134,'Evidence Gate','Coverage or cosine'),(0,'Draft and verify','DeepSeek and checks')]:
        rect(x,57,112,34,aqua);label(x+56,67,head,10,teal,True);label(x+56,81,sub)
    arrow(265,74,249,74);arrow(131,74,115,74)
    label(56,103,'Show source or flag',9,teal,True);label(190,103,'Stop if none pass',9,teal,True);label(324,103,'Clarify if ambiguous',9,teal,True)
    return output()
def timeline():
    new(63)
    rect(34,28,312,1,line)
    for i,(week,task) in enumerate(zip([11,16,17,20,24],['Index','Integration','Freeze','Evaluation','Delivery'])):
        x=34+i*78
        ax.scatter([x],[28.5],s=42,color=blue,edgecolor='white',linewidth=1,zorder=3)
        label(x,11,'Week '+str(week),10,blue,True);label(x,47,task,9.5,ink)
    return output()
def retrieval():
    new(127)
    for x,c,labeltext in [(77,blue,'Target in top five'),(226,teal,'Fully correct answer')]:
        rect(x,4,13,7,c);label(x+18,7.5,labeltext,9,c,True,'left')
    for k in [0,16,32,48,64]:
        x=74+k*4.14;rect(x,19,.48,92,line);label(x,119,k,8.7,muted)
    for j,(arm,name) in enumerate(zip(['B1','B2','B3'],['BM25','Dense','Hybrid'])):
        y=33+j*31
        label(2,y,name,10.5,ink,True,'left')
        for k,(met,c) in enumerate(zip(['recall_at_5','answer_correctness'],[blue,teal])):
            val,n=facts['arms'][arm][met];assert n==64
            left=74;w=val*4.14;yy=y-6+k*12
            rect(left,yy-4.5,w,9,c);label(left+w+5,yy,str(val),9,c,True,'left')
    return output()
def editions():
    new(106)
    for idx,ch in enumerate('ABCDEFGH'):
        x=103+idx*34.8
        label(x+16,8,ch,9.6,ink,True)
    for j,(on,year) in enumerate([(False,2010),(False,2020),(True,2010),(True,2020)]):
        y=16+19*j+(5 if on else 0)
        label(2,y+8,'Filter '+('on' if on else 'off'),9,ink,True,'left')
        label(74,y+8,year,9,muted)
        for idx,ch in enumerate('ABCDEFGH'):
            r,=[v for v in pairs['rows'] if v['year_filter']==on and v['question']==ch+str(year)]
            x=103+idx*34.8
            rect(x,y,32,17,aqua if r['target'] else rust)
            label(x+16,y+8.5,'Hit' if r['target'] else 'Miss',9,teal if r['target'] else 'white',True)
    return output()
def gate():
    c=checks['fixed_rank_gate_replay']['arms']['B3']['unanswerable']
    assert c['off']==50 and c['on']==28 and len(c['zero_input'])==6
    new(78)
    for i,(start,n,col,s) in enumerate([(0,9,blue,'Both'),(9,7,teal,'Terms'),(16,12,'#49637D','Cosine'),(28,22,rust,'Neither')]):
        x=start*7.6;wid=n*7.6
        rect(x,6,wid-.7,30,col);label(x+wid/2,21,s+'  '+str(n),9.4,'white',True)
    for x,w,col,s in [(0,212,teal,'28 retained'),(213,167,rust,'22 removed')]:
        rect(x,41,w,1.3,col);label(x+w/2,56,s,10,col,True)
    label(190,70,'Six of the 16 unanswerable questions had no candidates to screen.',8.8,muted)
    return output()
def replay():
    p=read(O.parent/'midterm-v2/research/paired_result.json')['rows']
    def ids(name):return {v['id'] for v in p if v['model']==name and v['answerable'] and v['quote_hit']}
    f=ids('deepseek-flash');pr=ids('deepseek-v4-pro')
    assert len(p)==140 and len(f)==50 and len(pr)==56 and f<=pr
    new(91)
    for i in range(64):
        x=1+i%16*11.5;y=12+i//16*17
        rect(x,y,9.6,14,blue if i<50 else (teal if i<56 else '#CCD6DF'))
    for i,(col,s) in enumerate([(blue,'Both models'),(teal,'V4 Pro only'),('#CCD6DF','Neither model')]):
        y=14+i*25
        rect(207,y,12,12,col)
        label(228,y+6,s,9.8,ink,False,'left');label(371,y+6,[50,6,8][i],11,ink,True,'right')
    return output()
def figures():
    verify()
    return {'symbol':(O.parent/'midterm-v2/source/assets/symbol.png').read_bytes(),'flow':flow(),'schedule':timeline(),'results':retrieval(),'editions':editions(),'gate':gate(),'replay':replay(),
            **{n:(O/'show'/(n+'.png')).read_bytes() for n in ['003','041','079']}}
if __name__=='__main__':
    d=aggregate()
    (V/'report_categories.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
    print({k:len(v) for k,v in figures().items()})
