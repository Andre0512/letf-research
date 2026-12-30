import sys,json,csv,os,glob
a,b=sys.argv[1:]; bad=0; n=0
def det(p):
    o={}
    for f in glob.glob(p+"/*.csv"):
        for r in csv.DictReader(open(f)): o[r["label"]]=r
    return o
for d in sorted(set(os.listdir(a))|set(os.listdir(b))):
    try: ma,mb=[json.load(open(f"{x}/{d}/metrics.json")) for x in(a,b)]
    except Exception as e: print(d,"FEHLT",e); bad+=1; continue
    k=[x for x in set(ma)|set(mb) if ma.get(x,"-")!=mb.get(x,"-")]
    da,db=det(f"{a}/{d}"),det(f"{b}/{d}"); L=[]
    for l in sorted(set(da)|set(db)):
        n+=1
        if l not in da or l not in db: L.append((l,"nur "+("a" if l in da else "b"))); continue
        x,y=da[l],db[l]
        try: wr=abs(float(x["worst_ratio"])-float(y["worst_ratio"]))>1e-6
        except ValueError: wr=x["worst_ratio"]!=y["worst_ratio"]
        if wr or any(x[c]!=y[c] for c in("starts","misses","worst_start")): L.append((l,tuple(x.values())[1:],tuple(y.values())[1:]))
    print(d,"gleich" if not k and not L else f"ABWEICHUNG metrics={k[:6]} detail={len(L)} {L[:3]}"); bad+=bool(k or L)
print("Zeilen",n,"Läufe mit Abweichung",bad)
sys.exit(1 if bad else 0)
