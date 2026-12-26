"""Single-column, print-safe figures for the school template. All counts come from verified inputs."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import font_manager as fm
import numpy as np
from design import HERE, ROOT

plt.rcParams.update({"font.family":"Calibri","font.size":9.5,"axes.spines.right":False,
    "axes.spines.top":False,"axes.labelsize":9.5,"xtick.labelsize":9,"ytick.labelsize":9.4,
    "pdf.fonttype":42,"svg.fonttype":"none","svg.hashsalt":"3801","axes.titleweight":"bold",
    "axes.linewidth":0.65,"text.color":"#162934","axes.labelcolor":"#162934","axes.edgecolor":"#576671"})
fm.findfont("Calibri", fallback_to_default=False)
NAVY = "#14354a"
TEAL = "#00695d"
MUTED = "#48606b"
FT = HERE/"figures"
ORIGINAL = json.loads((ROOT/"outputs/research/closing-experiment/measured_results.json").read_text(encoding="utf-8"))
CHECKS = json.loads((HERE/"checks/analysis.json").read_text(encoding="utf-8"))


def finish(fig, name):
    FT.mkdir(exist_ok=True)
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for text in fig.findobj(matplotlib.text.Text):
        if not text.get_text() or not text.get_visible():
            continue
        bounds=text.get_window_extent(renderer)
        if bounds.x0 < -2 or bounds.x1 > fig.bbox.x1+2 or bounds.y0 < -2 or bounds.y1 > fig.bbox.y1+2:
            raise ValueError(f"{name} clipped label {text.get_text()} at {bounds}")
    for suffix, metadata in (("png",{}),("pdf",{"CreationDate":None}),("svg",{"Date":None})):
        fig.savefig(FT/f"{name}.{suffix}", dpi=600, metadata=metadata, facecolor="white")
    svg=FT/f"{name}.svg"
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text(encoding="utf8").splitlines())+"\n",
                   encoding="utf8",newline="\n")
    plt.close(fig)


def pipeline():
    fig=plt.figure(figsize=(3.42,2.46))
    ax=fig.add_axes([0,0,1,1],xlim=(0,1),ylim=(0,1)); ax.axis("off")
    steps=[("Index the text","File ID, page or row"),
           ("Check the edition","Absent or unclear? Stop."),
           ("Rank passages","Score the first five here."),
           ("Screen evidence","No candidate left? Stop."),
           ("Generate and verify","Open each cited source.")]
    ax.text(.031,.945,"Processing",color=NAVY,weight="bold",va="center")
    ax.text(.498,.945,"Checks and actions",color=NAVY,weight="bold",va="center")
    for i,(left,right) in enumerate(steps):
        y=.811-.17*i
        ax.add_patch(Rectangle((.014,y-.057),.445,.115,fc="#e6edf1" if i!=2 else NAVY,ec="none"))
        ax.text(.032,y,left,va="center",fontsize=9.0,weight="bold",color=NAVY if i!=2 else "white")
        ax.text(.498,y,right,va="center",fontsize=8.65,color=NAVY)
        if i<4:
            ax.add_patch(FancyArrowPatch((.234,y-.058),(.234,y-.11),linewidth=.85,color=NAVY,
                                          mutation_scale=7,arrowstyle="-|>",shrinkA=0,shrinkB=0))
    finish(fig,"source-path")


def forest():
    fig=plt.figure(figsize=(3.42,1.70))
    ax=fig.add_axes([.24,.31,.74,.63])
    for i, key in enumerate(("B3_minus_B1","B3_minus_B2")):
        v=ORIGINAL["analysis"]["paired_comparisons"][key]["recall_at_5"]
        lo,hi=np.array(v["ci_95"])*100
        val=v["absolute_difference"]*100
        y=1-i
        ax.errorbar(val,y,xerr=[[val-lo],[hi-val]],color=NAVY,marker="o",ms=5,lw=1.55,capsize=3)
        txt=f"{val:+.2f}   [{lo:.2f}, {hi:.2f}]".replace("-","−")
        ax.text(-7.5,y+.32,txt,fontsize=8.6,color=NAVY,va="center",
                bbox=dict(facecolor="white",edgecolor="none",pad=.5))
    ax.axvline(0,color="#637884",zorder=-2,lw=.9,ls="--")
    ax.set_xlim(-8,36);ax.set_ylim(-.44,1.62)
    ax.set_yticks([1,0],["vs BM25","vs Dense"])
    ax.set_xticks([-5,0,10,20,30])
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y",length=0,pad=5)
    ax.tick_params(axis="x",length=2,pad=2)
    ax.set_xlabel("Hybrid gain in Recall@5 (percentage points)",labelpad=2,fontsize=9)
    finish(fig,"paired-recall")


def grid():
    fig=plt.figure(figsize=(3.42,1.69))
    ax=fig.add_axes([.415,.055,.57,.775])
    data=CHECKS["supplemental"]["initial_metrics"]
    vals=np.array([[data[g][m]["hits"] for m in ("bm25","dense","hybrid")]
                  for g in ("named-technical","named-plain","open-technical","open-plain")])
    ax.imshow(vals,cmap=LinearSegmentedColormap.from_list("tone",["#f7f9fb","#bfd6de","#133c51"]),
              aspect="auto",vmin=0,vmax=12)
    for (i,j),n in np.ndenumerate(vals):
        ax.text(j,i,f"{n}/12",va="center",ha="center",color="white" if n>=9 else "#091d27",
                fontsize=9.3,weight="bold")
    ax.set_yticks(range(4),["ID + technical","ID + everyday","No ID + technical","No ID + everyday"],fontsize=8.9)
    ax.set_xticks(range(3),["BM25","Dense","Hybrid"],fontsize=9,weight="bold")
    ax.xaxis.tick_top()
    ax.set_xticks([.5,1.5],minor=True);ax.set_yticks([.5,1.5,2.5],minor=True)
    ax.grid(which="minor",color="white",linewidth=2)
    ax.tick_params(which="both",length=0,pad=4)
    for spine in ax.spines.values():
        spine.set_visible(False)
    finish(fig,"query-conditions")


if __name__=="__main__":
    pipeline()
    forest()
    grid()
