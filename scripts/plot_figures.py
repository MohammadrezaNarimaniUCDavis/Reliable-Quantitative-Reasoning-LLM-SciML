"""Rebuild Figures 1, 2 and 3 of the review from the archived CSV files in data/."""
from collections import Counter
from datetime import date
import csv
from pathlib import Path
from statistics import mean
from textwrap import fill

import sys,os

if os.name=='nt' and (Path(sys.prefix)/'Library/bin').exists(): dll=os.add_dll_directory(str(Path(sys.prefix)/'Library/bin'))
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

ROOT=Path(__file__).resolve().parents[1]/'data'
OUT=ROOT.parent/'figures'/'generated'
INK="#172D46"
MUTED="#465A70"
PALE="#F2F5F9"
TEAL="#007D76"
BROWN="#A85621"
BLUE="#3156A3"
PURPLE="#6B5290"
RED="#A63E42"
LINE="#CDD7E2"
SOFT=[PALE,"#E7F4F1","#FCF0E7","#EBF0FD","#F1ECF7"]
palette=[TEAL,BLUE,BROWN,PURPLE,RED,"#48657A"]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":INK,"axes.labelcolor":MUTED,"xtick.color":MUTED,"ytick.color":MUTED,"axes.edgecolor":LINE,"pdf.fonttype":42,"svg.fonttype":"none"})
import seaborn as sns
import pandas as pd
import numpy as np
sns.set_style("white")
FILES=[]
CAPTIONS=[]

def load(relative):
    with (ROOT/relative).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def canvas(title,subtitle,height=5.7):
    fig=plt.figure(figsize=(10.8,height),facecolor="white")
    fig.text(.045,.948,title,fontsize=17,fontweight="bold",va="top")
    fig.text(.045,.884,subtitle,fontsize=9.2,color=MUTED,va="top")
    fig.add_artist(Rectangle((.045,.971),.91,.004,transform=fig.transFigure,color="#cddde3"))
    fig.add_artist(Rectangle((.045,.971),.16,.004,transform=fig.transFigure,color=TEAL))
    fig.text(.955,.943,"",ha="right",va="top",fontsize=13,color=TEAL,weight="bold")
    return fig

def save(fig,n,slug,source,detail):
    name=f"Figure_{n}_{slug}"
    fig.text(.045,.036,fill(source,140),fontsize=7.5,color=MUTED,va="bottom")
    for extension in ["pdf","svg","png"]:
        fig.savefig(OUT/f"{name}.{extension}",dpi=320,facecolor="white")
    plt.close(fig)
    FILES.append(name)
    CAPTIONS.append((n,name,detail))

def figure1():
    df=pd.DataFrame(load("03_Google_Trends/Processed_Data/Continuation_Weekly_Interest.csv"))
    df=df[(df.geography=='Worldwide')&(df.window=='long')&df.group.isin(['P','G','S'])].copy()
    df.index=pd.to_datetime(df.week)
    q=df.index.to_period('Q')
    a=df.index_value.astype(float).groupby([df.term,q]).mean().unstack().loc[:,'2024Q1':'2026Q3']
    a=a.div(a.max(axis=1),axis=0)*100
    a=a.loc[a.iloc[:,-1].sort_values(ascending=False).index]
    fig=canvas("When did search interest crest?","Worldwide Google Trends   /   Each row is scaled to its own strongest quarter in the period shown.",8.4)
    ax=fig.add_axes([.19,.14,.605,.67])
    sns.heatmap(a,ax=ax,cmap=sns.light_palette(TEAL,as_cmap=True),annot=True,fmt=".0f",linewidths=1,cbar=False,annot_kws=dict(size=9))
    ax.set(xlabel='',ylabel='')
    ax.set_xticklabels([str(x)[2:] for x in a.columns],rotation=0,fontsize=8)
    ax.tick_params(axis='y',labelsize=9,rotation=0)
    b=fig.add_axes([.815,.14,.15,.67])
    for i,(_,row) in enumerate(a.iterrows()):
        b.plot(range(len(row)),i+.85-row*.007,color=BLUE,lw=1.9)
        b.scatter(row.values.argmax(),i+.15,s=23,color=BROWN,zorder=4)

        b.axhline(i+1,color=LINE,lw=.5)
    b.set_xlim(-.45,10.5)
    b.set_ylim(len(a),0);b.axis('off')
    peak_quarters=a.idxmax(axis=1)
    peak=peak_quarters.iloc[0]
    label=f'First peak: {peak.year} Q{peak.quarter}' if peak_quarters.nunique()==1 else 'First peak by term'
    fig.text(.814,.828,label,fontsize=8,color=BROWN)
    save(fig,1,"Search_Momentum","Google Trends  /  Retrieved 2 December 2026. Rounded indices. Dots mark the first maximum.","Quarterly averages of weekly observations by week start, normalized within each term. The last complete quarter is July–September 2026. Search volumes cannot be compared across rows.")
def figure2():
    df=pd.DataFrame(load("04_Bibliometrics/Processed_Data/Annual_Publication_Counts.csv"))
    a=df.pivot(index="phrase",columns="year",values="indexed_records").astype(int).sort_values('2025',ascending=False)
    fig=canvas("Publication activity by terminology","OpenAlex title and abstract searches   /   Cells show indexed works. Color follows a logarithmic scale.",6.6)
    for x,w,v,c in [(.32,.54,a.iloc[:,:-1],BLUE),(.88,.075,a.iloc[:, -1:],BROWN)]:
        ax=fig.add_axes([x,.16,w,.64])
        sns.heatmap(np.log1p(v),annot=v,fmt=",d",annot_kws=dict(size=8),ax=ax,linewidths=1,cbar=False,cmap=sns.light_palette(c,as_cmap=True),vmin=0,vmax=np.log1p(a.max().max()),yticklabels=x<.4)
        ax.set(xlabel="",ylabel="")
        ax.tick_params(rotation=0,labelsize=8)
        if x>.4:ax.set_xticklabels(["2026*"])
    save(fig,2,"Publication_Activity","OpenAlex  /  * Partial year. Queries overlap and should not be summed.","Counts are shown for individual search phrases. The separate amber column contains incomplete 2026 observations.")
def figure4():
    df=pd.DataFrame(load("review/Version_audit.csv"))
    a=pd.crosstab(df.year.astype(int).clip(lower=2019),df.decision)[['Original publication','Published version','Preprint retained']]
    fig=canvas("From reviewed copies to cited editions","One record per cited work   /   The evidence workbook preserves the link to the copy used for extraction.",5.9)
    colors=[BLUE,TEAL,"#D38C47"]
    ax=fig.add_axes([.03,.24,.38,.54])
    ax.pie(a.sum(),colors=colors,startangle=90,wedgeprops=dict(width=.24,edgecolor="white",linewidth=2))
    ax.text(0,.06,str(len(df)),fontsize=30,ha="center",weight="bold",color=INK)
    ax.text(0,-.19,"distinct works",ha="center",fontsize=9)
    b=fig.add_axes([.47,.26,.47,.5])
    a.plot.bar(stacked=True,ax=b,color=colors,legend=False,width=.69,rot=0)
    for i,n in enumerate(a.sum(axis=1)):b.text(i,n+1,str(n),ha='center',fontsize=9)
    b.set_xticklabels(['≤2019']+list(a.index[1:]),fontsize=8)
    b.set(xlabel="",ylabel="Works by cited year",ylim=(0,a.sum(axis=1).max()*1.15))
    sns.despine(ax=b);b.set_axisbelow(True);b.grid(axis="y",color=PALE)
    for i,(label,n) in enumerate(a.sum().items()):fig.text(.09+i*.31,.13,f"●  {n}   {label}",color=colors[i],weight="bold",fontsize=10)
    save(fig,3,"Publication_Versions","Source  /  Citation reconciliation and version audit. Conference and workshop papers are included.","Original publications were cited as reviewed. Published versions replace earlier preprint citations. Retained preprints lack a confirmed replacement in this audit.")

OUT.mkdir(parents=True,exist_ok=True)
figure1();figure2();figure4()
print('Figures written to', OUT)
