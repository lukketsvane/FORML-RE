// Prøve 5 (forehandsregistrering-modellen.md, 2026-12-11T05:58:48Z): same køyr som sortledger4.js, kvart køyr lagra.
// Ingen tilpassing her; modellval og rest i modell5.py.
// Byggjer på sortledger3.js; legg til minne-port-boble (alg 'm', k) og minnelasta mu.
// Kalibrering: boble mot boble(p, D), port-boble(k) og minne-port-boble(k). Levin-blandingar: boble+utval, boble+innsetjing.
// Modell: E = c0 + c1 L + c2 L^2 + c3 dt + c4 dt^2 + c5 dk + c6 dm. Rest med bootstrap (4000).
const NN=+process.argv[2]||50, RUNS=+process.argv[3]||400, B=4000;
function rng(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const R=rng(20261205);
function aggOf(tt){const N=tt.length;let c=0;for(let i=0;i<N;i++){const l=i>0?tt[i-1]===tt[i]:true,r=i<N-1?tt[i+1]===tt[i]:true;if(l&&r)c++}return c/N}
function shuffle(a){for(let i=a.length-1;i>0;i--){const j=(R()*(i+1))|0;[a[i],a[j]]=[a[j],a[i]]}return a}
function run(spec,N=NN,cap=20000){
  const vals=shuffle(Array.from({length:N},(_,i)=>i+1));
  let cells=vals.map(v=>({v,lab:R()<.5?0:1,ideal:0,ok:false}));
  const labs=cells.map(c=>c.lab);let ch=0;for(let k=0;k<200;k++)ch+=aggOf(shuffle(labs.slice()));ch/=200;
  const stepMov=[];let cur=[0,0],T=0;const span=[0,0],tries=[0,0],mem=[0,0];
  const swap=(i,j)=>{const d=Math.abs(i-j);cur[cells[i].lab]+=d;[cells[i],cells[j]]=[cells[j],cells[i]]};
  function act(i){const c=cells[i],s=spec[c.lab];if(T<(s.D||0))return;if(R()>=s.p)return;
    tries[c.lab]++;
    if(s.alg==='m'){if(!c.ok){span[c.lab]+=Math.min(s.k,i)+2;for(let k=Math.max(0,i-s.k);k<i-1;k++)if(cells[k].v>cells[k+1].v)return;c.ok=true}else{span[c.lab]+=2;mem[c.lab]+=Math.min(s.k,i)}
      if(i>0&&c.v<cells[i-1].v)swap(i,i-1);else if(i<N-1&&c.v>cells[i+1].v)swap(i,i+1);return}
    span[c.lab]+=s.alg==='b'?2:s.alg==='s'?1:s.alg==='i'?Math.max(0,i-1):(Math.min(s.k,i)+2);
    if(s.alg==='s')mem[c.lab]+=Math.min(c.ideal,i);
    if(s.alg==='g'){for(let k=Math.max(0,i-s.k);k<i-1;k++)if(cells[k].v>cells[k+1].v)return;if(i>0&&c.v<cells[i-1].v)swap(i,i-1);else if(i<N-1&&c.v>cells[i+1].v)swap(i,i+1);return}
    if(s.alg==='b'){if(i>0&&c.v<cells[i-1].v)swap(i,i-1);else if(i<N-1&&c.v>cells[i+1].v)swap(i,i+1)}
    else if(s.alg==='i'){if(i>0&&c.v<cells[i-1].v){let ok=true;for(let k=0;k<i-1;k++)if(cells[k].v>cells[k+1].v){ok=false;break}if(ok)swap(i,i-1)}}
    else{if(c.ideal<i){if(c.v<cells[c.ideal].v)swap(i,c.ideal);else c.ideal++}}}
  let aggSum=aggOf(cells.map(c=>c.lab));
  while(T<cap){const order=shuffle([...Array(N).keys()]),ids=cells.slice();cur=[0,0];
    for(const k of order){const i=cells.indexOf(ids[k]);act(i)}stepMov.push(cur);T++;
    aggSum+=aggOf(cells.map(c=>c.lab));
    let mono=0;for(let i=0;i<N-1;i++)if(cells[i].v>cells[i+1].v){mono=1;break}if(!mono)break}
  const nl=[0,1].map(l=>Math.max(1,cells.filter(c=>c.lab===l).length)),W=Math.max(1,Math.ceil(T/2));
  const mob=[0,1].map(l=>{let s=0;for(let t=0;t<W;t++)s+=stepMov[t][l];return(s+.5)/nl[l]/W});
  const tau=[0,1].map(l=>{let s=0,w=0;for(let t=0;t<T;t++){s+=(t+.5)*stepMov[t][l];w+=stepMov[t][l]}return w>0?s/w/T:1});
  const kap=[0,1].map(l=>tries[l]?span[l]/tries[l]/N:0);
  const mu=[0,1].map(l=>tries[l]?mem[l]/tries[l]/N:0);
  return{T,ex:aggSum/(T+1)-ch,L:Math.abs(Math.log(mob[0]/mob[1])),dt:Math.abs(tau[0]-tau[1]),dk:Math.abs(kap[0]-kap[1]),dm:Math.abs(mu[0]-mu[1]),done:T<cap};
}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
// T_b(N)
let tb=0;for(let k=0;k<200;k++)tb+=run([{alg:'b',p:1},{alg:'b',p:1}]).T;tb/=200;
const conds=[];
for(const p of[1,.5,.15])for(const f of[0,.5,1])conds.push({name:`b+b p=${p} D=${f}Tb`,fam:true,spec:[{alg:'b',p:1},{alg:'b',p,D:Math.round(f*tb)}]});
for(const f of[0,1/8,1/4,1/2,1])conds.push({name:`b+g k=${f}N`,fam:true,spec:[{alg:'b',p:1},{alg:'g',p:1,k:Math.round(f*NN)}]});
for(const f of[0,1/8,1/4,1/2,1])conds.push({name:`b+m k=${f}N`,fam:true,spec:[{alg:'b',p:1},{alg:'m',p:1,k:Math.round(f*NN)}]});
conds.push({name:'b+s (Levin)',fam:false,spec:[{alg:'b',p:1},{alg:'s',p:1}]});
conds.push({name:'b+i (Levin)',fam:false,spec:[{alg:'b',p:1},{alg:'i',p:1}]});
for(const c of conds){c.rs=[];for(let k=0;k<RUNS;k++)c.rs.push(run(c.spec))}
const out={N:NN,runs:RUNS,Tb:tb,conds:conds.map(c=>({name:c.name,fam:c.fam,done:c.rs.filter(r=>r.done).length,rs:c.rs.map(r=>[r.ex,r.L,r.dt,r.dk,r.dm])}))};
require('fs').writeFileSync(`/home/claude/labtest/koyr5_${NN}.json`,JSON.stringify(out));
console.log(`N=${NN} Tb=${tb.toFixed(1)} ferdig`);
