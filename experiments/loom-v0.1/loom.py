"""Loom of Turns v0.1: observed motif compression, not a task solver.
Run: python loom.py --seeds 8 --ticks 240 (requires numpy).
"""
import argparse, json, math, random
from collections import defaultdict, deque
import numpy as np

OPS = ('OPEN','CLOSE','BIND','SPLIT','FOLD')

class World:
    def __init__(self, seed, ticks):
        self.rng = np.random.default_rng(seed); self.ticks=ticks; self.t=0
        self.lock=set(); self.history=[]; self.source=0; self.sink=15
    def finish(self, delivery, hazard, edge):
        # Local one-hop continuation proxy, not an estimate of true reachability.
        v=edge[1]; ports=[self.strength[e] for _,e in self.neighbors(v) if e not in self.lock]
        margin=float(np.mean(ports)) if ports else 0.
        score=float(delivery-hazard+0.03*margin)
        self.history.append((float(delivery),float(hazard),margin,score)); self.t+=1
        return score, float(hazard)
    def neighbors(self, u):
        return [(b if a==u else a,(a,b)) for a,b in self.edges if u in (a,b)]
    def intervention(self): return self.t == self.ticks//2

class Oscillators(World):
    def __init__(self,seed,ticks):
        super().__init__(seed,ticks)
        self.edges=[(i,i+d) for i in range(16) for d in (1,4) if i+d<16 and (d==4 or i%4!=3)]
        self.strength={e:float(self.rng.uniform(.10,.35)) for e in self.edges}
        self.x=self.rng.normal(0,.02,16); self.v=np.zeros(16); self.d=np.full(16,.12); self.d[15]=.5
        self.dead=tuple(self.rng.choice([5,6,9,10],2,replace=False))
        self.ii,self.jj=np.array(self.edges).T
    def act(self, op, u, v, e):
        # Local actuator only. FOLD is an edge-scaffold lock, not coarse-graining.
        if op=='SPLIT': self.lock.discard(e); self.strength[e]*=.25
        elif e not in self.lock:
            if op=='OPEN': self.d[v]=max(.04,self.d[v]*.75); self.strength[e]=min(1.,self.strength[e]+.12)
            elif op=='CLOSE': self.d[v]=min(1.5,self.d[v]+.25); self.strength[e]*=.5
            elif op=='BIND': self.strength[e]=min(1.,self.strength[e]+.3)
            elif op=='FOLD': self.lock.add(e)
        if self.intervention(): self.d[list(self.dead)]*=3
        # Nonlinear damped spring network, sinusoidal drive, fixed dissipative sink.
        delivered=0.; hazard=0.; k=np.array([self.strength[a] for a in self.edges]); dt=.04
        for j in range(15):
            f=-.7*self.x-.12*self.x**3-self.d*self.v
            f[0]+=1.1*math.sin((self.t*15+j)*dt*.85)
            q=k*(self.x[self.jj]-self.x[self.ii]); np.add.at(f,self.ii,q); np.add.at(f,self.jj,-q)
            self.v+=dt*f; self.x+=dt*self.v
            delivered+=.5*self.v[15]**2/15
            hazard+=np.mean(np.maximum(0,(self.x[1:15]**2+self.v[1:15]**2)-2.))/15
        return self.finish(min(1.,delivered),min(1.,hazard),(u,v))

class ConstraintGraph(World):
    def __init__(self,seed,ticks):
        super().__init__(seed,ticks)
        # A permuted ring plus random chords; unlike the oscillator lattice.
        p=[0]+list(self.rng.permutation(np.arange(1,16))); es={tuple(sorted((p[i],p[(i+1)%16]))) for i in range(16)}
        while len(es)<28: es.add(tuple(sorted(map(int,self.rng.choice(16,2,replace=False)))))
        self.edges=sorted(es); self.strength={e:float(self.rng.uniform(.1,.45)) for e in self.edges}
        self.capacity=self.rng.uniform(.4,1.,16); self.queue=np.zeros(16); self.hub=max(range(1,15),key=lambda u:len(self.neighbors(u)))
        self.bound=set(); self.exclusive=False
    def act(self,op,u,v,e):
        if op=='SPLIT': self.lock.discard(e); self.bound.discard(e); self.strength[e]*=.25
        elif e not in self.lock:
            if op=='OPEN': self.strength[e]=min(1.,self.strength[e]+.2)
            elif op=='CLOSE': self.strength[e]=0.; self.bound.discard(e)
            elif op=='BIND': self.bound.add(e); self.strength[e]=min(1.,self.strength[e]+.25)
            elif op=='FOLD': self.lock.add(e)
        if self.intervention(): self.exclusive=True
        self.capacity=np.clip(self.capacity+self.rng.normal(0,.025,16),.25,1.)
        self.queue[0]+=1.; incoming=defaultdict(list); outgoing=defaultdict(list)
        # Physical-like local pressure routing; no shortest paths or destination distances.
        for a,b in self.edges:
            if self.queue[a]<self.queue[b]: a,b=b,a
            key=tuple(sorted((a,b))); delta=self.queue[a]-self.queue[b]
            amount=min(self.strength[key]*delta*.22,self.capacity[b]); amount*=1. if key in self.bound else .6
            if amount>0: incoming[b].append((a,amount)); outgoing[a].append(amount)
        change=np.zeros(16); interference=0.
        for b,ins in incoming.items():
            if self.exclusive and b==self.hub: ins=[max(ins,key=lambda x:x[1])]
            total=sum(q for _,q in ins); factor=min(1.,self.capacity[b]/max(total,1e-9)); interference+=max(0,total-self.capacity[b])
            for a,q in ins:
                q*=factor*min(1.,self.queue[a]/max(sum(outgoing[a]),1e-9)); change[a]-=q; change[b]+=q
        self.queue+=change; delivery=self.queue[15]; self.queue[15]=0.
        overflow=np.maximum(self.queue-6,0); self.queue=np.minimum(self.queue,6.)
        return self.finish(min(1.,delivery),min(1.,(interference+overflow.sum())/16),(u,v))

class Engine:
    def __init__(self,seed,mode='learn',dictionary=()):
        self.rng=random.Random(seed); self.mode=mode; self.verbs=list(dictionary) if mode!='bag' else []; self.bag=[o for v in dictionary for o in v]; self.stats=defaultdict(lambda:[0,0.]); self.motifs=defaultdict(lambda:[0,0.]); self.recent=deque(maxlen=4); self.events=[]
    def choose(self):
        if self.mode=='bag': return (self.rng.choice(self.bag or OPS),)
        pool=[(o,) for o in OPS]+self.verbs
        if self.rng.random()<.30: return self.rng.choice(pool)
        total=sum(s[0] for s in self.stats.values())+1
        return max(pool,key=lambda p:(self.stats[p][1]/max(1,self.stats[p][0])+.025*math.sqrt(math.log(total+1)/(self.stats[p][0]+1))))
    def observe(self,op,delta,t):
        self.recent.append((op,delta))
        if self.mode!='learn': return
        for length in (2,3,4):
            if len(self.recent)<length: continue
            win=list(self.recent)[-length:]; seq=tuple(o for o,_ in win)
            if len(set(seq))<2: continue
            s=self.motifs[seq]; s[0]+=1; s[1]+=sum(d for _,d in win)/length
            if s[0]>=3 and s[1]/s[0]>.001 and seq not in self.verbs and len(self.verbs)<8:
                self.verbs.append(seq); self.events.append({'tick':t,'learned':seq,'mean_delta':s[1]/s[0]})
    def run(self,world):
        u=world.source; last=0.; calls=0; aborted=0
        while world.t<world.ticks:
            verb=self.choose(); calls+=1; rewards=[]
            for op in verb:
                if world.t>=world.ticks: break
                # Same task-agnostic random local walk in both worlds. No sink coordinate.
                v,e=self.rng.choice(world.neighbors(u)); score,hazard=world.act(op,u,v,e); u=v
                delta=score-last; last=score; rewards.append(delta); self.observe(op,delta,world.t)
                if len(verb)>1 and self.mode=='learn' and (delta<-.035 or hazard>.25):
                    # Interrupt the remaining sequence; retain the primitive vocabulary.
                    aborted+=1; self.events.append({'tick':world.t,'interrupt':verb,'at':op}); break
            s=self.stats[verb]; s[0]+=1; s[1]+=sum(rewards)/max(1,len(rewards))
        h=np.array(world.history); half=world.ticks//2
        return {'delivery':float(h[:,0].mean()),'hazard':float(h[:,1].mean()),'score':float(h[:,3].mean()),'pre':float(h[:half,3].mean()),'post':float(h[half:,3].mean()),'calls':calls,'primitive_ticks':world.t,'interrupts':aborted,'verbs':[list(v) for v in self.verbs], 'events':self.events}

def experiment(seeds,ticks):
    worlds={'oscillator':Oscillators,'graph':ConstraintGraph}; libraries={}; train={}
    for name,cls in worlds.items():
        count=defaultdict(int); train[name]=[]
        for s in range(seeds):
            eng=Engine(100+s); r=eng.run(cls(1000+s,ticks)); train[name].append(r)
            for v in eng.verbs: count[v]+=1
        libraries[name]=sorted(count,key=lambda v:(-count[v],v))[:6]
    rows=[]
    for target,cls in worlds.items():
        source=next(n for n in worlds if n!=target); lib=libraries[source]; shuffled=[]
        rng=random.Random(42)
        for v in lib:
            v=list(v); rng.shuffle(v); shuffled.append(tuple(v))
        for s in range(seeds):
            for label,mode,d in [('atomic','atomic',()),('learn_local','learn',()),('transfer_frozen','frozen',lib),('transfer_adaptive','learn',lib),('shuffled_frozen','frozen',shuffled),('bag_atomic','bag',lib)]:
                r=Engine(9000+s,mode,d).run(cls(2000+s,ticks)); rows.append(dict(target=target,seed=s,condition=label,**r))
    summary={}
    for target in worlds:
        summary[target]={}
        for label in ('atomic','learn_local','transfer_frozen','transfer_adaptive','shuffled_frozen','bag_atomic'):
            group=[r for r in rows if r['target']==target and r['condition']==label]; base=[r for r in rows if r['target']==target and r['condition']=='atomic']
            summary[target][label]={k:round(float(np.mean([r[k] for r in group])),6) for k in ('delivery','hazard','score','pre','post','calls','interrupts')}
            summary[target][label]['paired_score_delta']=round(float(np.mean([r['score']-b['score'] for r,b in zip(group,base)])),6)
    return dict(config={'seeds_per_direction':seeds,'primitive_ticks':ticks},libraries=libraries,summary=summary,training=train,heldout=rows)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--seeds',type=int,default=8); p.add_argument('--ticks',type=int,default=240); p.add_argument('--output',default='results.json'); a=p.parse_args(); assert a.seeds>0 and a.ticks>=20
    r=experiment(a.seeds,a.ticks); open(a.output,'w').write(json.dumps(r,indent=2)); print(json.dumps({k:r[k] for k in ('config','libraries','summary')},indent=2))
