"""Analyze 13 Google Trends browser exports. Retain independent normalization."""
import csv
from datetime import date,timedelta
from pathlib import Path
from statistics import mean,median
from hashlib import sha256
from urllib.parse import urlencode

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"Raw_Data/Continuation"
OUT=ROOT/"Processed_Data"
END=date(2026,12,2)
WEEK=timedelta(days=7)
GEO={"WW":"Worldwide","US":"United States"}

def write(name,rows):
    with (OUT/name).open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def parse():
    metrics, points, manifest=[],[],[]
    for file in sorted(SOURCE.glob("*.csv")):
        loc,group,window=file.stem.split("_")
        begin=date(2025,12,2) if window=="12m" else date(2022,11,1)
        with file.open(encoding="utf-8-sig",newline="") as f:
            rows=list(csv.reader(f))
        assert rows[0]==["Category: All categories"],file
        header=next(i for i,row in enumerate(rows) if row and row[0]=="Week")
        assert all(f"({GEO[loc]})" in k for k in rows[header][1:]),file
        terms=[s.rsplit(": (",1)[0] for s in rows[header][1:]]
        query={"date":f"{begin} {END}","q":",".join(terms),"hl":"en-US"}
        if loc=="US": query["geo"]=loc
        manifest.append(dict(file=file.name,sha256=sha256(file.read_bytes()).hexdigest(),retrieved=END,geography=GEO[loc],query_type="Search term",search_property="Web Search",category="All categories",start=begin,end=END,source_url="https://trends.google.com/trends/explore?"+urlencode(query)))
        for i,term in enumerate(terms,1):
            data={}
            for row in rows[header+1:]:
                if not row: continue
                week=date.fromisoformat(row[0])
                if week<begin or week+timedelta(days=6)>END or not row[i]: continue
                data[week]=row[i]
            keys=sorted(data)
            assert len(keys)>=50 and all(b-a==WEEK for a,b in zip(keys,keys[1:])),(file,term)
            x=[.5 if data[k]=="<1" else int(data[k]) for k in keys]
            assert all(0<=a<=100 for a in x)
            last13,prior13=mean(x[-13:]),mean(x[-26:-13])
            last4=mean(x[-4:])
            yoy=mean(x[-65:-52]) if len(x)>=65 else None
            rolling=[mean(x[j-12:j+1]) for j in range(12,len(x))]
            peak13=max(rolling)
            allmax=max(x)
            slope=median((x[j]-x[k])/(j-k) for j in range(len(x)-13,len(x)) for k in range(len(x)-13,j))
            labels=dict(geography=GEO[loc],group=group,window=window,term=term)
            metrics.append(dict(**labels,complete_weeks=len(keys),recent_end=keys[-1]+timedelta(days=6),recent13=round(last13,2),prior13=round(prior13,2),qoq_points=round(last13-prior13,2),yoy_matched13=round(yoy,2) if yoy is not None else "",yoy_points=round(last13-yoy,2) if yoy is not None else "",recent4=round(last4,2),recent_slope_points_per_week=round(slope,2),all_time_peak=allmax,first_peak_week=keys[x.index(allmax)] if allmax else "",latest_peak_week=next((k for k,v in reversed(list(zip(keys,x))) if v==allmax),"") if allmax else "",peak13=round(peak13,2),peak13_end=keys[12+rolling.index(peak13)]+timedelta(days=6) if peak13 else "",percent_of_peak13=round(100*last13/peak13,1) if peak13>=2 else "",zero_weeks=x.count(0),percent_censored=round(100*sum(v=="<1" for v in data.values())/len(data),1)))
            points.extend(dict(**labels,week=k,index_raw=data[k],index_value=v) for k,v in zip(keys,x))
    write("Continuation_Export_Manifest.csv",manifest)
    write("Continuation_Weekly_Interest.csv",points)
    write("Continuation_Momentum.csv",metrics)
    return metrics

if __name__=="__main__":
    metrics=parse()
    for r in metrics:
        if r['window']=="long" and (r['geography']=="Worldwide" or r['term']=="Physical AI"):
            print(r['geography'],r['group'],r['term'],r['recent13'],r['prior13'],r['yoy_matched13'],r['percent_of_peak13'],r['first_peak_week'],r['recent_slope_points_per_week'])
