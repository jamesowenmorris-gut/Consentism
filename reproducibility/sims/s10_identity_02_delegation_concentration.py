"""v23b: delegation concentration, optimised (counter-based caps)."""
import random, statistics
N=20000; TOPICS=40; ROUNDS=120

def run(delegation=True, cap=None, transitive=True, decay=None, seed=5):
    rng=random.Random(seed)
    interest=[set(rng.sample(range(TOPICS), 14 if rng.random()<0.15 else 2)) for _ in range(N)]
    prom=[rng.paretovariate(1.6) for _ in range(N)]
    deleg={}; counts={}
    wh=[]; th=[]
    for r in range(ROUNDS):
        topic=rng.randrange(TOPICS)
        direct=[i for i in range(N) if topic in interest[i] and rng.random()<0.75]
        if not direct: continue
        if delegation:
            wts=[prom[i] for i in direct]; cum=[]; s=0
            for w in wts: s+=w; cum.append(s)
            for i in range(N):
                if topic in interest[i] or (i,topic) in deleg: continue
                if rng.random()<0.55:
                    x=rng.random()*s
                    lo,hi=0,len(cum)-1
                    while lo<hi:
                        mid=(lo+hi)//2
                        if cum[mid]<x: lo=mid+1
                        else: hi=mid
                    c=direct[lo]
                    if cap is None or counts.get((c,topic),0)<cap:
                        deleg[(i,topic)]=c; counts[(c,topic)]=counts.get((c,topic),0)+1
        if decay and r%decay==0 and r>0:
            keep={}; counts={}
            for k,v in deleg.items():
                if rng.random()<0.5:
                    keep[k]=v; counts[(v,k[1])]=counts.get((v,k[1]),0)+1
            deleg=keep
        w={i:1 for i in direct}
        for (voter,t),d in deleg.items():
            if t!=topic: continue
            if transitive:
                seen=set(); cur=d; hops=0
                while (cur,topic) in deleg and cur not in seen and hops<20:
                    seen.add(cur); cur=deleg[(cur,topic)]; hops+=1
                d=cur
            if d in w: w[d]+=1
        tot=sum(w.values())
        if tot:
            top=sorted(w.values(),reverse=True)
            wh.append((top[0]/tot, sum(top[:max(1,len(top)//10)])/tot)); th.append(tot/N)
    return dict(top1=statistics.mean(x[0] for x in wh),
                top10=statistics.mean(x[1] for x in wh),
                turnout=statistics.mean(th))

print("="*90)
print("DELEGATION: does it fix fatigue, and what does it concentrate?")
print("="*90)
print(f"{'design':<42}{'effective turnout':>19}{'top voter':>12}{'top 10%':>11}")
r=run(delegation=False); print(f"{'direct only (no delegation)':<42}{r['turnout']:>19.1%}{r['top1']:>12.2%}{r['top10']:>11.1%}")
r=run(cap=None,transitive=True); print(f"{'liquid, uncapped, transitive':<42}{r['turnout']:>19.1%}{r['top1']:>12.2%}{r['top10']:>11.1%}")
print()
for lab,kw in [("cap 500 per person",dict(cap=500)),
               ("cap 100 per person",dict(cap=100)),
               ("no transitive (single hop)",dict(cap=None,transitive=False)),
               ("cap 100 + single hop",dict(cap=100,transitive=False)),
               ("cap 100 + single hop + decay/20",dict(cap=100,transitive=False,decay=20))]:
    r=run(**kw)
    print(f"{lab:<42}{r['turnout']:>19.1%}{r['top1']:>12.2%}{r['top10']:>11.1%}")
print("\nbaseline for one-person-one-vote: top 10% hold exactly 10.0%")
