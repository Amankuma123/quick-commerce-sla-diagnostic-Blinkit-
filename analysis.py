"""A3, B3-B5 and X3 reproducible pandas analysis."""
import sqlite3
import math
import pandas as pd

CATS = ["Grocery & Staples", "Fruits & Vegetables", "Dairy & Bakery",
        "Snacks & Beverages", "Ice Cream & Frozen", "Personal Care & Household"]

def add_fields(df):
    d = df[df.status.eq("delivered")].copy()
    d["on_time"] = d.delivery_minutes.le(10)
    d["late"] = d.delivery_minutes.gt(10)
    d["hour"] = d.order_ts.dt.hour
    d["week"] = ((d.order_ts.dt.day - 2) // 7 + 1).astype(int)
    d["day_part"] = pd.cut(d.hour, bins=[6,10,14,18,21,23],
        labels=["Morning","Midday","Afternoon","Evening","Night"], include_lowest=True)
    return d

def stats(g):
    return pd.Series({"orders":len(g), "late_orders":int(g.late.sum()),
        "compliance_pct":100*g.on_time.mean()})

def ci(a,b):
    n1,n2=len(a),len(b)
    gap=a.mean()-b.mean()
    se=math.sqrt(a.std(ddof=1)**2/n1+b.std(ddof=1)**2/n2)
    return gap, gap-1.96*se, gap+1.96*se

def main():
    clean = pd.read_csv("orders_clean.csv", parse_dates=["order_ts"])
    d=add_fields(clean)
    overall=stats(d)
    overall_late=d.late.mean()
    print("A2 KPI / BASELINE")
    print(f"Delivered={len(d):,}; on_time={int(d.on_time.sum()):,}; exactly_10={int(d.delivery_minutes.eq(10).sum()):,}")
    print(f"Compliance <=10: {100*d.delivery_minutes.le(10).mean():.2f}%")
    print(f"Compliance <10: {100*d.delivery_minutes.lt(10).mean():.2f}%")
    print(f"Overall baseline: {overall.compliance_pct:.2f}%")

    print("\nA3 PANDAS BY CITY")
    city=d.groupby("city").apply(stats, include_groups=False).round(2)
    print(city.to_string())
    con=sqlite3.connect("qc.db")
    d.to_sql("orders_clean",con,if_exists="replace",index=False)
    sql=pd.read_sql_query("""SELECT city, COUNT(*) orders,
      SUM(CASE WHEN delivery_minutes<=10 THEN 1 ELSE 0 END) on_time,
      ROUND(100.0*SUM(CASE WHEN delivery_minutes<=10 THEN 1 ELSE 0 END)/COUNT(*),2) compliance_pct
      FROM orders_clean GROUP BY city ORDER BY city""",con)
    print("\nA3 SQL/PANDAS AGREEMENT")
    print(sql.to_string(index=False))
    print("Agreement:", bool(all(abs(sql.loc[i,"compliance_pct"]-city.loc[sql.loc[i,"city"],"compliance_pct"])<0.011 for i in range(len(sql)))))

    print("\nB1 DAY-PART")
    day=d.groupby("day_part",observed=False).apply(stats,include_groups=False).round(2)
    print(day.to_string())

    print("\nB2 CLUSTER RANKS (worst to best within city)")
    cl=d.groupby(["city","cluster"]).apply(stats,include_groups=False).reset_index()
    cl["late_rate"]=cl.late_orders/cl.orders
    cl["rank"]=cl.groupby("city").late_rate.rank(method="dense",ascending=False).astype(int)
    print(cl.sort_values(["city","rank"]).to_string(index=False,formatters={"compliance_pct":"{:.2f}".format,"late_rate":"{:.4f}".format}))

    print("\nB3 CATEGORY COMPLIANCE")
    cat=d.groupby("category").apply(stats,include_groups=False).round(2).sort_values("compliance_pct")
    print(cat.to_string())
    weak=list(cat.head(2).index)
    print("\nB3 TWO WEAKEST SPLIT BY CITY")
    print(d[d.category.isin(weak)].pivot_table(index="category",columns="city",values="on_time",aggfunc="mean",observed=False).mul(100).round(2).to_string())
    print("\nB3 TWO WEAKEST EVENING VS OTHER")
    d["period"]=d.hour.between(19,21).map({True:"Evening",False:"Other"})
    print(d[d.category.isin(weak)].pivot_table(index="category",columns="period",values="on_time",aggfunc="mean").mul(100).round(2).to_string())

    print("\nB4 TOP IMPACT PATTERN IN EACH FAMILY")
    patterns=[]
    def add_pattern(family,label,g):
        n=len(g); late=int(g.late.sum()); excess=late-n*overall_late
        patterns.append({"family":family,"segment":label,"orders":n,"late":late,
                         "compliance_pct":100*g.on_time.mean(),"excess_late":excess,
                         "minutes":g.delivery_minutes})
    for name,g in d.groupby("day_part",observed=False): add_pattern("Day-part",str(name),g)
    for (city,cluster),g in d.groupby(["city","cluster"]): add_pattern("Cluster",f"{city} / {cluster}",g)
    for (city,category),g in d.groupby(["city","category"]): add_pattern("City x category",f"{city} / {category}",g)
    top=[]
    for fam in ["Day-part","Cluster","City x category"]:
        top.append(max([p for p in patterns if p["family"]==fam],key=lambda p:p["excess_late"]))
    top=sorted(top,key=lambda p:p["excess_late"],reverse=True)
    for i,p in enumerate(top,1):
        print(f"{i}. {p['family']} | {p['segment']} | orders={p['orders']} | compliance={p['compliance_pct']:.2f}% | excess_late={p['excess_late']:.2f}")

    print("\nB5 95% CONFIDENCE INTERVALS (minutes; segment minus comparison)")
    for p in top:
        if p["family"]=="Day-part": comp=d[d.day_part.astype(str).ne(p["segment"])]
        elif p["family"]=="Cluster":
            city,cluster=p["segment"].split(" / ",1); comp=d[~((d.city==city)&(d.cluster==cluster))]
        else:
            city,category=p["segment"].split(" / ",1); comp=d[(d.city==city)&(d.category.ne(category))]
        gap,lo,hi=ci(p["minutes"],comp.delivery_minutes)
        print(f"{p['family']} {p['segment']}: gap={gap:.3f}, CI=({lo:.3f}, {hi:.3f}), includes_zero={lo<=0<=hi}")
    ice=d[d.category.eq("Ice Cream & Frozen")].delivery_minutes
    gro=d[d.category.eq("Grocery & Staples")].delivery_minutes
    gap,lo,hi=ci(ice,gro)
    print(f"Ice Cream vs Grocery all hours: gap={gap:.3f}, CI=({lo:.3f}, {hi:.3f}), includes_zero={lo<=0<=hi}")
    noeve=d[~d.hour.between(19,21)]
    gap,lo,hi=ci(noeve[noeve.category.eq("Ice Cream & Frozen")].delivery_minutes,
                 noeve[noeve.category.eq("Grocery & Staples")].delivery_minutes)
    print(f"Ice Cream vs Grocery outside Evening: gap={gap:.3f}, CI=({lo:.3f}, {hi:.3f}), includes_zero={lo<=0<=hi}")

    print("\nX3 EVENING SHARE AND COMPLIANCE BY WEEK")
    x=d.assign(period=d.hour.between(19,21).map({True:"Evening",False:"Outside Evening"}))
    for w,g in x.groupby("week"):
        share=100*g.period.eq("Evening").mean()
        vals=g.groupby("period").on_time.mean()*100
        print(f"Week {w}: delivered={len(g)}, evening_share={share:.2f}%, evening_compliance={vals.get('Evening',float('nan')):.2f}%, outside_compliance={vals.get('Outside Evening',float('nan')):.2f}%")
    con.close()

if __name__=="__main__": main()
