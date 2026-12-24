"""Print-scale figures. Counts are read from the validated study files. No model calls."""
from pathlib import Path
from collections import defaultdict
from io import BytesIO
import json,sys
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
O=Path(__file__).resolve().parents[1]
V=O/'validation'
def read(path):return json.loads(path.read_text(encoding='utf8'))
facts=read(V/'facts.json')
checks=read(V/'item_checks.json')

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

def figures():
    verify()
    assert 'test-041' in checks['retrieval_pairs']['B2']['hybrid_only']
    fig=plt.figure(figsize=(376/72,104/72),dpi=600)
    ax=fig.add_axes((0,0,1,1))
    ax.set(xlim=(0,376),ylim=(104,0))
    ax.axis('off')
    def label(x,y,content,bold=False):
        ax.text(x,y,content,ha='center',va='center',fontsize=11,
                family='Times New Roman',weight='bold' if bold else 'normal',color='black')
    label(188,9,'What accuracy must the torque instrument meet?',True)
    ax.plot([92,92,284,284],[34,24,24,34],lw=0.8,color='black')
    ax.plot([188,188],[17,24],lw=0.8,color='black')
    for x,method,what,outcome in [
        (92,'Dense','Assembly torque tolerance (N·m)','Different requirement'),
        (284,'Hybrid','Instrument accuracy (%)','Matches clause 5.6.2')]:
        ax.annotate('',(x,37),(x,30),arrowprops=dict(arrowstyle='-|>',lw=.8,color='black',shrinkB=0))
        ax.add_patch(Rectangle((x-89,38),178,60,ec='black',fc='white',lw=.8))
        label(x,50,method,True)
        label(x,68,what)
        label(x,85,outcome)
    buf=BytesIO()
    fig.savefig(buf,format='png',facecolor='white')
    plt.close(fig)
    data=BytesIO()
    Image.open(buf).convert('1',dither=Image.Dither.NONE).save(data,format='PNG')
    return {'case':data.getvalue()}

if __name__=='__main__':
    d=aggregate()
    (V/'report_categories.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
    print({k:len(v) for k,v in figures().items()})
