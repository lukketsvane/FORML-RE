// Kalibrer klumping mot mobilitetsskilnad på fart-familien, spå Levin-blandingane, rekn rest med bootstrap.
const D=JSON.parse(require('fs').readFileSync((process.argv[2]||'/home/claude/labtest/sortledger_50.json')));
function rng(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const R=rng(7);
const fam=D.filter(d=>d.name.startsWith('b+b')),lev=D.filter(d=>!d.name.startsWith('b+b'));
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const boot=a=>{const n=a.length,o=new Array(n);for(let i=0;i<n;i++)o[i]=a[(R()*n)|0];return o};
// quadratic fit E = c0 + c1 L + c2 L^2 on condition means
function fit(pts){let S=[[0,0,0],[0,0,0],[0,0,0]],b=[0,0,0];for(const[L,E]of pts){const x=[1,L,L*L];for(let i=0;i<3;i++){b[i]+=x[i]*E;for(let j=0;j<3;j++)S[i][j]+=x[i]*x[j]}}
  // solve 3x3
  const M=S.map((r,i)=>[...r,b[i]]);for(let i=0;i<3;i++){let p=i;for(let k=i+1;k<3;k++)if(Math.abs(M[k][i])>Math.abs(M[p][i]))p=k;[M[i],M[p]]=[M[p],M[i]];for(let k=0;k<3;k++)if(k!==i){const f=M[k][i]/M[i][i];for(let j=i;j<4;j++)M[k][j]-=f*M[i][j]}}
  return M.map((r,i)=>r[3]/r[i])}
const pred=(c,L)=>c[0]+c[1]*L+c[2]*L*L;
const c0=fit(fam.map(d=>[mean(d.lr),mean(d.ex)]));
console.log('fit c =',c0.map(x=>x.toFixed(4)).join(', '));
const B=4000,res={};
for(const d of lev)res[d.name]=[];
for(let b=0;b<B;b++){const c=fit(fam.map(d=>{const ex=boot(d.ex),lr=boot(d.lr);return[mean(lr),mean(ex)]}));
  for(const d of lev){const ex=boot(d.ex),lr=boot(d.lr);res[d.name].push({p:pred(c,mean(lr)),r:mean(ex)-pred(c,mean(lr))})}}
const q=(a,p)=>{const s=a.slice().sort((x,y)=>x-y);return s[Math.floor(p*(s.length-1))]};
const out=[];
for(const d of lev){const obs=mean(d.ex),pr=pred(c0,mean(d.lr)),rs=res[d.name].map(o=>o.r),ps=res[d.name].map(o=>o.p);
  const o={name:d.name,L:mean(d.lr),obs,pred:pr,predLo:q(ps,.025),predHi:q(ps,.975),rest:obs-pr,restLo:q(rs,.025),restHi:q(rs,.975),share:pr/obs};
  out.push(o);
  console.log(d.name.padEnd(14),'|lnM|',o.L.toFixed(3),' observert',obs.toFixed(4),' spådd',pr.toFixed(4),`[${o.predLo.toFixed(4)}, ${o.predHi.toFixed(4)}]`,' rest',o.rest.toFixed(4),`[${o.restLo.toFixed(4)}, ${o.restHi.toFixed(4)}]`,' del forklart',(o.share*100).toFixed(0)+' %')}
const famOut=fam.map(d=>({name:d.name,L:mean(d.lr),E:mean(d.ex),seE:d.seE,maxE:d.maxE}));
require('fs').writeFileSync((process.argv[2]||'x').replace('sortledger','ledgerfit'),JSON.stringify({c:c0,fam:famOut,lev:out,levRaw:lev.map(d=>({name:d.name,E:d.E,seE:d.seE,maxE:d.maxE,L:mean(d.lr)}))},null,1));
