"""v12b: non-saturating version + the stagnation objection to floor-focused rules."""
import random, statistics
from s02_values_01_base import make_population, bottom_decile_mean, objective, gini, N

def p_broad(pop):   return [w+0.10*(10-w)/10 for w in pop]        # diminishing, no ceiling hit
def p_floor(pop):
    thr=sorted(pop)[int(len(pop)*0.15)]
    return [w+0.9 if w<=thr else max(0.2,w-0.05) for w in pop]
def p_omelas(pop):
    return [max(0.2,w-2.2) if random.random()<0.08 else w+0.45 for w in pop]
def p_elite(pop):
    thr=sorted(pop)[int(len(pop)*0.70)]
    return [w+0.7 if w>=thr else w for w in pop]
def p_bigbet(pop):
    """BIG collective gain to everyone, but temporarily worsens the worst-off 3%
    (e.g. a construction programme that displaces some people for a decade)"""
    return [max(0.2,w-1.2) if random.random()<0.03 else w+0.85 for w in pop]
def p_sq(pop): return list(pop)

POL=[("broad",p_broad),("floor",p_floor),("OMELAS",p_omelas),("elite",p_elite),
     ("big-bet(3% harmed)",p_bigbet),("status quo",p_sq)]

def run(rule, periods=40, seed=5):
    random.seed(seed); pop=make_population(); ch={}
    for _ in range(periods):
        best=None;bs=-1e9;bp=None
        for name,fn in POL:
            random.seed(hash((rule,name,_))%99999)
            c=fn(pop); s=objective(c,rule)
            if s>bs: best,bs,bp=name,s,c
        ch[best]=ch.get(best,0)+1; pop=bp
    return pop,ch

print("="*96); print("NON-SATURATING RUN (40 periods)"); print("="*96)
print(f"{'objective':<15}{'mean':>7}{'bottom10%':>11}{'worst':>7}{'gini':>7}   choices")
for rule in ["MEAN","MEDIAN","PRIORITARIAN","BOTTOM-DECILE","MAXIMIN"]:
    pop,ch=run(rule)
    picks=", ".join(f"{k} x{v}" for k,v in sorted(ch.items(),key=lambda x:-x[1])[:3])
    print(f"{rule:<15}{statistics.mean(pop):>7.2f}{bottom_decile_mean(pop):>11.2f}"
          f"{min(pop):>7.2f}{gini(pop):>7.3f}   {picks}")

print("\n"+"="*96)
print("THE STAGNATION OBJECTION: does floor-focus block a large collective gain")
print("that temporarily harms 3%? (the classic critique of maximin)")
print("="*96)
base=make_population()
random.seed(42); bb=p_bigbet(base)
print(f"{'objective':<15}{'status quo':>12}{'big-bet':>10}{'chooses big-bet?':>19}")
for rule in ["MEAN","PRIORITARIAN","BOTTOM-DECILE","MAXIMIN"]:
    s0,s1=objective(base,rule),objective(bb,rule)
    print(f"{rule:<15}{s0:>12.4f}{s1:>10.4f}{('YES' if s1>s0 else 'NO — blocked'):>19}")
print("\n(big-bet: +0.85 wellbeing for 97%, -1.2 for 3%)")
