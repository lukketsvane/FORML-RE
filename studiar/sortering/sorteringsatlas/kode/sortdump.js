// Sorteringsatlas: same køyr som sortledger.js (prøve 1, same seed og rekkjefølgje), men med historikk for platene.
const NN=+process.argv[3]||50;
// Same celle-reglar som laboratoriet (boble, innsetjing, utval), utvida med aktiveringssannsyn p (fart).
function rng(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const R=rng(20261205);
function aggOf(tt){const N=tt.length;let c=0;for(let i=0;i<N;i++){const l=i>0?tt[i-1]===tt[i]:true,r=i<N-1?tt[i+1]===tt[i]:true;if(l&&r)c++}return c/N}
function shuffle(a){for(let i=a.length-1;i>0;i--){const j=(R()*(i+1))|0;[a[i],a[j]]=[a[j],a[i]]}return a}

// spec: [{alg:'b'|'i'|'s', p:number}, {alg, p}] ; label = index 0/1
function run(spec,N=NN,cap=6000,keep=0){
  const vals=shuffle(Array.from({length:N},(_,i)=>i+1));
  let cells=vals.map((v,i)=>({v,lab:R()<.5?0:1,ideal:0,pos:i,moved:0}));const stepMov=[];let cur=[0,0];
  const labs=cells.map(c=>c.lab);
  let ch=0;for(let k=0;k<200;k++)ch+=aggOf(shuffle(labs.slice()));ch/=200;
  const swap=(i,j)=>{const d=Math.abs(i-j);cur[cells[i].lab]+=d;[cells[i],cells[j]]=[cells[j],cells[i]];cells[i].moved+=d;cells[j].moved+=d};
  function act(i){const c=cells[i],s=spec[c.lab];if(R()>=s.p)return;
    if(s.alg==='b'){if(i>0&&c.v<cells[i-1].v)swap(i,i-1);else if(i<N-1&&c.v>cells[i+1].v)swap(i,i+1)}
    else if(s.alg==='i'){if(i>0&&c.v<cells[i-1].v){let ok=true;for(let k=0;k<i-1;k++)if(cells[k].v>cells[k+1].v){ok=false;break}if(ok)swap(i,i-1)}}
    else{if(c.ideal<i){if(c.v<cells[c.ideal].v)swap(i,c.ideal);else c.ideal++}}}
  let T=0,aggSum=0,aggMax=-1;const HL=[cells.map(c=>c.lab).join('')],HV=keep?[cells.map(c=>c.v)]:null;
  const a0=aggOf(cells.map(c=>c.lab));aggSum+=a0;aggMax=a0;
  while(T<cap){
    const order=shuffle([...Array(N).keys()]),ids=cells.slice();
    cur=[0,0];for(const k of order){const i=cells.indexOf(ids[k]);act(i)}stepMov.push(cur);
    T++;HL.push(cells.map(c=>c.lab).join(''));if(keep)HV.push(cells.map(c=>c.v));const a=aggOf(cells.map(c=>c.lab));aggSum+=a;if(a>aggMax)aggMax=a;
    let mono=0;for(let i=0;i<N-1;i++)if(cells[i].v>cells[i+1].v){mono=1;break}
    if(!mono)break}
  const nl=[0,1].map(l=>Math.max(1,cells.filter(c=>c.lab===l).length)),W=Math.max(1,Math.ceil(T/2));const mob=[0,1].map(l=>{let s=0;for(let t=0;t<W;t++)s+=stepMov[t][l];return (s+0.5)/nl[l]/W});
  return {T,excess:aggSum/(T+1)-ch,maxExcess:aggMax-ch,chance:ch,mob,done:T<cap,HL,HV};
}
function cond(name,spec,n){const rs=[];for(let k=0;k<n;k++)rs.push(run(spec,NN,6000,k<6?1:0));
  const m=a=>a.reduce((s,x)=>s+x,0)/a.length,sd=a=>{const mu=m(a);return Math.sqrt(a.reduce((s,x)=>s+(x-mu)**2,0)/(a.length-1))};
  const ex=rs.map(r=>r.excess),mx=rs.map(r=>r.maxExcess),lr=rs.map(r=>Math.abs(Math.log(r.mob[0]/r.mob[1])));
  return {rs,name,n,E:m(ex),seE:sd(ex)/Math.sqrt(n),maxE:m(mx),L:m(lr),seL:sd(lr)/Math.sqrt(n),T:m(rs.map(r=>r.T)),done:rs.filter(r=>r.done).length,ex,lr};
}
const n=+process.argv[2]||300;
const out=[];
out.push(cond('b+b (berre etikett)',[{alg:'b',p:1},{alg:'b',p:1}],n));
for(const p of [.75,.5,.3,.15,.07])out.push(cond(`b+b p=${p}`,[{alg:'b',p:1},{alg:'b',p}],n));
out.push(cond('b+s (Levin)',[{alg:'b',p:1},{alg:'s',p:1}],n));
out.push(cond('b+i (Levin)',[{alg:'b',p:1},{alg:'i',p:1}],n));
for(const o of out)console.log(o.name.padEnd(22),'E=',o.E.toFixed(4),'±',o.seE.toFixed(4),' maxE=',o.maxE.toFixed(3),' |lnM|=',o.L.toFixed(3),'±',o.seL.toFixed(3),' T=',o.T.toFixed(0),' done',o.done+'/'+o.n);
const keepN=['b+b (berre etikett)','b+s (Levin)','b+i (Levin)'];require('fs').writeFileSync('/home/claude/atlas/dump_'+NN+'.json',JSON.stringify(out.filter(o=>keepN.includes(o.name)).map(o=>({name:o.name,E:o.E,runs:o.rs.map(r=>({T:r.T,ex:r.excess,ch:r.chance,HL:r.HL,HV:r.HV}))}))));
if(0)require('fs').writeFileSync('/dev/null',JSON.stringify(out.map(o=>({name:o.name,n:o.n,E:o.E,seE:o.seE,maxE:o.maxE,L:o.L,seL:o.seL,T:o.T,done:o.done,ex:o.ex,lr:o.lr}))));
