"""Analyze original Google Trends CSVs without treating censored values as exact."""
import csv
import hashlib
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, median
from urllib.parse import urlencode
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
START=date(2022,11,1)
END=date(2026,12,2)
WEEK=timedelta(days=7)
ANCHOR_THRESHOLD=5
LOW_BASELINE=2

def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.reader(f))
    assert rows[0]==["Category: All categories"], path
    header=next(i for i,r in enumerate(rows) if r and r[0]=="Week")
    terms=[label.rsplit(": (",1)[0] for label in rows[header][1:]]
    geo=rows[header][1].rsplit(": (",1)[1].rstrip(")")
    series={t:{} for t in terms}
    for row in rows[header+1:]:
        if not row:
            continue
        assert len(row)==len(terms)+1, path
        d=date.fromisoformat(row[0])
        if d<START or d+timedelta(days=6)>END:
            continue
        for term, val in zip(terms,row[1:]):
            if val:
                assert val=="<1" or 0<=int(val)<=100, (path,row)
                series[term][d]=val
    return geo,series

def numeric(raw):
    return 0.5 if raw=="<1" else int(raw)

def change(recent,prior):
    return round(100*(recent/prior-1),1) if prior>=LOW_BASELINE else ""

def write(name, rows):
    rows=list(rows)
    with (ROOT/"Processed_Data"/name).open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def main():
    bundles={}
    metrics, long, manifest, anchors=[],[],[],[]
    for path in sorted((ROOT/"Raw_Data").glob("*_timeline.csv")):
        geo,series=read(path)
        group=path.name.split("_")[1]
        bundles[geo,group]=series
        link="https://trends.google.com/trends/explore?"+urlencode({"date":f"{START} {END}","q":",".join(series),**({"geo":"US"} if geo=="United States" else {}),"hl":"en-US"})
        manifest.append(dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),export_date=END,geography=geo,query_kind="Search term",search_type="Web Search",category="All categories",start=START,end=END,frequency="Week",source_url=link))
        for term, points in series.items():
            vals={d:numeric(v) for d,v in points.items()}
            end=max(vals)
            recent_dates=[end-i*WEEK for i in range(13)]
            avg=lambda ds: mean(vals[d] for d in ds)
            latest=avg(recent_dates)
            prior_y=avg([d-52*WEEK for d in recent_dates])
            two_y=avg([d-104*WEEK for d in recent_dates])
            prev_q=avg([d-13*WEEK for d in recent_dates])
            growth=change(latest,prior_y)
            past_growth=change(prior_y,two_y)
            peak=max(vals.values())
            metrics.append(dict(geography=geo,group=group,search_term=term,complete_weeks=len(vals),overall_mean=round(mean(vals.values()),2),recent_13_week_start=min(recent_dates),recent_13_week_end=end+timedelta(days=6),recent_mean=round(latest,2),prior_year_matched_mean=round(prior_y,2),yoy_index_point_change=round(latest-prior_y,2),yoy_percent_change=growth,yoy_growth_acceleration_pp=round(growth-past_growth,1) if growth!="" and past_growth!="" else "",sequential_13_week_point_change=round(latest-prev_q,2),peak_index=peak,first_peak_week=next((d.isoformat() for d,v in vals.items() if v==peak),"") if peak>0 else "",peak_ties=sum(v==peak for v in vals.values()) if peak>0 else "",zero_weeks=sum(v=="0" for v in points.values()),censored_lt1_weeks=sum(v=="<1" for v in points.values()),overall_mean_lt1_zero=round(mean(int(v) if v!="<1" else 0 for v in points.values()),2),overall_mean_lt1_one=round(mean(int(v) if v!="<1" else 1 for v in points.values()),2)))
            long.extend(dict(geography=geo,group=group,search_term=term,week=d,index_raw=v,index_midpoint=numeric(v)) for d,v in points.items())
    for geo in ["Worldwide","United States"]:
        base=bundles[geo,"direction"]
        for group in ["B","C","D","E","S"]:
            series=bundles[geo,group]
            for anchor in sorted(set(base)&set(series)):
                pts=[(numeric(base[anchor][d]),numeric(series[anchor][d])) for d in base[anchor].keys()&series[anchor].keys()]
                ratios=[x/y for x,y in pts if min(x,y)>=ANCHOR_THRESHOLD]
                ratio=median(ratios) if ratios else ""
                spread=median(abs(x-ratio) for x in ratios)/ratio if ratio else ""
                anchors.append(dict(geography=geo,comparison_group=group,baseline="direction",anchor=anchor,matched_weeks=len(pts),weeks_both_at_least_5=len(ratios),median_ratio=round(ratio,4) if ratio else "",relative_median_abs_deviation=round(spread,4) if spread!="" else "",passes_diagnostic=bool(len(ratios)>=26 and spread<=0.15),rescaling_applied=False))
    write("Weekly_Interest.csv",long)
    write("Window_Metrics.csv",metrics)
    write("Anchor_Diagnostics.csv",anchors)
    write("Export_Manifest.csv",manifest)
    geographic=ROOT/"Raw_Data/WW_direction_regions.csv"
    with geographic.open(encoding="utf-8-sig",newline="") as f:
        geo_rows=list(csv.reader(f))
    idx=next(i for i,row in enumerate(geo_rows) if row and row[0]=="Country")
    geod=[]
    for row in geo_rows[idx+1:]:
        if row:
            for term,value in zip(geo_rows[idx][1:],row[1:]):
                if value:
                    geod.append(dict(country=row[0],search_term=term.split(": (",1)[0],comparison_share_raw=value))
    write("Geographic_Comparison.csv",geod)
    related=[]
    for p in sorted((ROOT/"Raw_Data").glob("*_related.csv")):
        with p.open(encoding="utf-8-sig",newline="") as f:
            rows=list(csv.reader(f))
        term=rows[1][0].split(": (",1)[0]
        kind=""
        for row in rows[2:]:
            if row and row[0] in {"TOP","RISING"}:
                kind=row[0]
            if len(row)==2 and kind:
                related.append(dict(search_term=term,list_type=kind,query=row[0],reported_value=row[1],original_file=p.name))
    if related:
        write("Related_Queries.csv",related)
    colors={"Large Quantitative Models":"#B93539","AI for Science":"#007576","Scientific Foundation Models":"#70549E","Scientific Machine Learning":"#9A5709","Agentic AI":"#285181","Quantitative AI":"#237957","Scientific AI Agents":"#586473"}
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"pdf.fonttype":42,"svg.fonttype":"none"})
    fig,axes=plt.subplots(2,2,figsize=(12,6.6),sharex=True)
    for row,geo in enumerate(["Worldwide","United States"]):
        for col,group in enumerate(["direction","S"]):
            ax=axes[row,col]
            for i,(term,pts) in enumerate(bundles[geo,group].items()):
                ax.plot(list(pts),[numeric(v) for v in pts.values()],label=term,color=colors[term],lw=1.25,ls="--" if term in {"Large Quantitative Models","Scientific AI Agents","Scientific Machine Learning"} else "-")
            ax.set_title(geo+" · "+("Candidate directions" if col==0 else "Low-volume sensitivity"),loc="left")
            ax.set_ylim(-2,103)
            ax.set_xlim(START,END)
            ax.set_yticks([0,25,50,75,100])
            ax.grid(axis="y",color="#dddddd",lw=.6)
            ax.spines[["top","right"]].set_visible(False)
            ax.xaxis.set_major_locator(mdates.YearLocator())
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
            if row==0:
                ax.legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
            if col==0:
                ax.set_ylabel("Relative interest index (0–100)")
    fig.suptitle("Web search interest for candidate review terminology",x=.075,ha="left",fontweight="bold",fontsize=15)
    fig.text(.075,.025,"Source: Google Trends exports, December 2, 2026. Each panel has its own scale. Weeks outside the full query interval are omitted. <1 is plotted at 0.5.",fontsize=8)
    fig.tight_layout(rect=(0,.055,1,.94))
    for ext in ["svg","pdf","png"]:
        (ROOT/"Figures").mkdir(exist_ok=True)
    fig.savefig(ROOT/"Figures"/f"Figure_01_Google_Trends.{ext}",dpi=350)
    print(f"{len(manifest)} timelines, {len(metrics)} term-series, {len(long)} rows, {len(geod)} nonblank geographic cells, {len(related)} related-query rows")
    for m in metrics:
        if m["group"] in {"direction","S"}: print(m["geography"],m["group"],m["search_term"],m["overall_mean"],m["recent_mean"],m["prior_year_matched_mean"],m["peak_index"],m["first_peak_week"],m["zero_weeks"],m["censored_lt1_weeks"])
if __name__=="__main__":
    main()

