"use strict";
(() => {
  const get = id => document.getElementById(id);
  const D = JSON.parse(get("data").textContent);
  const P = new Map(D.props.map(p => [p.n,p]));
  const S = new Map(D.proofs.map(p => [p.name,p]));
  const usedBy = new Map(Array.from(S.keys(),n => [n,[]]));
  for (const p of S.values()) for (const name of p.uses) usedBy.get(name).push(p.name);
  const rows = get("rows"), input = get("query"), group = get("group"), status = get("status"),
        which = get("proof"), current = get("content"), panel = get("panel"), main = get("leseflate");
  const compact = window.matchMedia("(max-width:820px)");
  const esc = s => String(s).replace(/[&<>"']/g,c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const plain = s => String(s).replace(/^Formlaere\./,"");
  const icon = name => '<svg aria-hidden="true"><use href="#'+name+'"/></svg>';
  const lower = s => s.normalize("NFC").toLocaleLowerCase("nn-NO").replace(/\s+/g," ").trim();
  const file = (name,pg,label) => '<a class="printlink" target="_blank" rel="noopener" href="'+encodeURIComponent(name)+
    '#page='+pg+'">'+esc(label)+' '+pg+' '+icon("open")+'</a>';
  const address = n => '<a class="ref" href="#'+n+'">'+n+'</a>';
  const short = name => '<a class="theorem" href="#'+name+'">'+esc(plain(name))+'</a>';
  const opt = (k,title) => '<option value="'+esc(k)+'">'+esc(title)+'</option>';
  const list = (label,items) => items.length ? '<div class="keyline">'+esc(label)+'</div><div class="links">'+items.join("")+'</div>' : "";
  const pKinds = p => p.proofs.length ? [...new Set(p.proofs.map(n=>S.get(n).kind))] : ["U"];
  const proofText = r => [r.name,r.module,r.summary,r.type,r.axioms.join(" ")].join(" ");
  const index = new Map();
  for (const [k,p] of P) index.set(k,lower([p.n,p.text,p.scope,...p.tex,...p.proofs.map(n=>proofText(S.get(n))),
    ...p.notes.map(s=>s.body),...p.sources.map(s=>D.sources[s].citation)].join(" ")));
  for (const [k,r] of S) index.set(k,lower([proofText(r),...r.addresses].join(" ")));

  let mode="book", id="", matches=[], last="";
  const resultSet = () => mode==="book" ? P : S;
  const noFilter = () => input.value==="" && !group.value && !status.value && !which.value;
  const line = k => {
    if (P.has(k)) {
      const p=P.get(k);
      return '<a href="#'+k+'"><span class="n">'+k+'</span><span class="snip">'+esc(p.text)+'</span></a>';
    }
    const s=S.get(k);
    return '<a href="#'+k+'" class="sub"><span class="n">'+esc(plain(k))+'</span><span class="snip">'+
      esc(s.summary || D.kinds.H+" · "+plain(s.module)+", linje "+s.line)+'</span></a>';
  };
  function reset(newMode) {
    mode=newMode;
    const book=mode==="book";
    get("bprops").setAttribute("aria-pressed",book);
    get("bproofs").setAttribute("aria-pressed",!book);
    input.value="";
    input.placeholder = book?"Søk på nummer, ord eller sats":"Søk på sats, nummer eller ord";
    group.innerHTML=opt("","Alle delar")+Array.from({length:7},(_,i)=>opt(String(i+1),"Del "+(i+1))).join("");
    group.setAttribute("aria-label",book?"Vel hovudnummer":"Vel modul i Lean");
    if (!book) group.innerHTML=opt("","Alle modular")+Object.keys(D.modules).sort().map(k=>opt(k,plain(k))).join("");
    const types={t:"Følgjer",d:"Definisjonar",a:"Postulat og hypotesar",o:"Observasjonar",i:"Illustrasjonar"};
    status.innerHTML=book?opt("","Alle typar")+Object.entries(types).map(([k,t])=>opt(k,t)).join(""):
      opt("","Alle aksiomval")+opt("free","Ingen aksiom")+opt("uses","Med aksiom")+
      ["Classical.choice","Quot.sound","propext"].map(k=>opt(k,k)).join("");
    status.setAttribute("aria-label",book?"Vel kva slag proposisjon":"Filtrer etter aksiombruk");
    which.innerHTML=opt("","Alle provtypar")+(book?opt("any","Med direkte kopling"):"")+
      ["P","M","D",book?"U":"H"].map(k=>opt(k,book&&k==="U"?"Utan direkte kopling":D.kinds[k])).join("");
  }
  function search() {
    const q=lower(input.value);
    const words=q.split(" ").filter(Boolean);
    const number=/^[1-7](?:\.\d*)?$/.test(q);
    const all=resultSet();
    matches=[];
    for (const [k,p] of all) {
      if (mode==="book") {
        if (group.value && k[0]!==group.value) continue;
        if (status.value && p.kind!==status.value) continue;
        if (which.value && !(which.value==="any" ? p.proofs.length>0 : pKinds(p).includes(which.value))) continue;
        if (number) { if (!k.startsWith(q)) continue; }
        else if (!words.every(w=>index.get(k).includes(w))) continue;
      } else {
        if (group.value && p.module!==group.value) continue;
        if (which.value && p.kind!==which.value) continue;
        if (status.value && !(status.value==="free" ? !p.axioms.length :
          status.value==="uses" ? p.axioms.length : p.axioms.includes(status.value))) continue;
        if (number ? !p.addresses.some(n=>n.startsWith(q)) : !words.every(w=>index.get(k).includes(w))) continue;
      }
      matches.push(k);
    }
    if (!number && q && mode==="book") {
      const inBody=k=>lower(P.get(k).text).includes(q);
      matches.sort((a,b)=>Number(inBody(b))-Number(inBody(a)));
    }
    get("amount").textContent=matches.length+" av "+all.size;
    get("reset").disabled=noFilter();
    rows.innerHTML=matches.length?matches.map(line).join(""):'<p class="nothing">Ingen treff. Prøv eit kortare søk eller nullstill vala.</p>';
    rows.scrollTop=0;
    last="";
  }
  function controls(k,locate) {
    const i=matches.indexOf(k);
    get("back").disabled=i<=0;
    get("forward").disabled=i<0||i===matches.length-1;
    if (last!==k) {
      rows.querySelector("[aria-current]")?.removeAttribute("aria-current");
      const el=rows.querySelector('[href="#'+k+'"]');
      if(el) {
        el.setAttribute("aria-current","page");
        const box=el.getBoundingClientRect(), port=rows.getBoundingClientRect();
        if(locate && (box.top<port.top||box.bottom>port.bottom)) {
          let top=el;
          while(top.previousElementSibling&&box.top-top.getBoundingClientRect().top<rows.clientHeight*.24)top=top.previousElementSibling;
          rows.scrollTop+=Math.round(top.getBoundingClientRect().top-port.top-1);
        }
      }
    }
    last=k;
  }

  function code(name,whole) {
    const s=S.get(name);
    const lines=D.modules[s.module];
    let out="";
    const start=whole?0:s.line-1, end=whole?lines.length:s.end;
    for(let i=start;i<end;i++) {
      out+='<span data-line="'+(i+1)+'"'+(whole && i>=s.line-1 && i<s.end?' class="here"':'')+'>'+esc(lines[i])+'\n</span>';
    }
    return out;
  }
  function fill(details) {
    const target=details.querySelector(":scope > .codebox");
    if(!target||target.dataset.ready) return;
    const whole=details.hasAttribute("data-full");
    target.innerHTML=code(details.dataset.name,whole);
    target.dataset.ready="1";
    if(whole) requestAnimationFrame(()=>{
      if(!details.open) return;
      const marker=target.querySelector(".here");
      if(marker) target.scrollTop+=marker.getBoundingClientRect().top-target.getBoundingClientRect().top-50;
    });
  }
  function proof(s,own="",standalone=false) {
    const links=s.addresses.filter(n=>n!==own);
    const heading=standalone?"":"<h3>"+esc(s.summary)+"</h3>";
    const prompt=standalone?"Vis provkoden":"Les satsen og provet";
    const base=esc(plain(s.name)), name=esc(s.name);
    const text=standalone?'<div class="single"><div class="lead"><h1 class="singletitle">'+base+'</h1><span class="tag of'+s.kind+'">'+D.kinds[s.kind]+'</span></div>':"";
    return text+'<section class="proofitem"><div class="proofname"><a href="#'+name+'">'+base+'</a>'+
      '<span class="flavour of'+s.kind+'">'+D.kinds[s.kind]+'</span></div>'+heading+
      (standalone&&s.summary?'<h3>'+esc(s.summary)+'</h3>':"")+
      (standalone?list("I traktaten",links.map(address)):"")+
      '<details class="proofcode" data-name="'+name+'"'+(standalone?' open':'')+'>'+
      '<summary>'+prompt+'</summary><div class="filelabel">'+name+'<br>'+esc(s.module.replaceAll(".","/"))+
      '.lean · linje '+s.line+'–'+s.end+'</div>'+
      '<div class="keyline">Satsen slik Lean les han</div><pre class="type" lang="en">'+esc(s.type)+'</pre>'+
      '<div class="keyline">Kjeldekode</div><pre class="codebox" lang="nn" tabindex="0" aria-label="Kjeldekoden til '+base+'"></pre>'+
      list("Aksiom i heile provet",s.axioms.length?s.axioms.map(a=>"<code>"+esc(a)+"</code>"):["Ingen"])+
      list("Byggjer på",s.uses.map(short))+list("Brukt i",usedBy.get(s.name).map(short))+
      (!standalone?list("Også knytt til",links.map(address)):"")+
      '<details class="more" data-name="'+name+'" data-full><summary>Heile fila med definisjonar</summary>'+
      '<pre class="codebox" tabindex="0" aria-label="Heile modulen"></pre></details></details></section>'+
      (standalone?"</div>":"");
  }
  function sources(p) {
    const notes=p.notes.map(s=>'<div class="keyline">Merknad '+s.number+' · '+esc(s.relation)+'</div>'+
      '<p>'+s.body+'</p>'+file("merknader.pdf",s.page,"Merknader · s.")).join("");
    const titles=p.sources.map(id=>{
      const s=D.sources[id], link=s.url||(s.doi&&"https://doi.org/"+s.doi);
      const html=esc(s.citation);
      return '<li value="'+s.number+'">'+(link&&/^https?:\/\//.test(link)?
        '<a href="'+esc(link)+'" target="_blank" rel="noreferrer noopener">'+html+'</a>':html)+'</li>';
    });
    if(!titles.length&&!notes) return "";
    const title=notes?(titles.length?"Merknader og kjelder":"Merknader"):"Kjelder";
    return '<details class="meta"><summary>'+title+'</summary>'+notes+
      (titles.length?"<ol>"+titles.join("")+"</ol>":"")+'</details>';
  }
  function article(p) {
    const f=D.figures[p.n]||[];
    const figures=f.map(x=>'<figure><img alt="'+esc(x.alt)+'" src="'+x.uri+'">'+(x.caption?
      '<figcaption>'+esc(x.caption)+'</figcaption>':"")+'</figure>').join("");
    const count=p.proofs.length;
    return '<article><div class="lead"><h1>'+p.n+'</h1><span class="tag">'+D.status[p.kind]+'</span></div>'+
      '<div class="quotation">'+p.body+'</div>'+figures+
      '<section class="limits"><h2 class="tag">Rekkjevidd</h2><p>'+esc(p.scope)+'</p></section>'+
      '<div class="proofhead"><h2>'+ (count?"Satsar i Lean":"Utan direkte kopling")+'</h2>'+
      (count?'<small>'+count+(count===1?" sats":" satsar")+'</small>':"")+'</div>'+
      (count?p.proofs.map(name=>proof(S.get(name),p.n)).join(""):
        '<p class="outside">Ingen sats i denne utgåva er knytt direkte til '+p.n+'.</p>')+
      sources(p)+'</article>';
  }
  function fitMath() {
    for(const frame of current.querySelectorAll(".equation")) {
      const math=frame.querySelector("math");
      if(!math || !frame.clientWidth) continue;
      math.style.removeProperty("font-size");
      const size=parseFloat(getComputedStyle(math).fontSize);
      if(frame.scrollWidth>frame.clientWidth+1&&size>14) {
        math.style.fontSize=Math.max(14,Math.floor(size*frame.clientWidth/frame.scrollWidth*98)/100)+"px";
      }
      if(frame.scrollWidth>frame.clientWidth+1) {
        frame.tabIndex=0;
        frame.setAttribute("aria-label","Formel. Rull sidelengs for å sjå heile uttrykket.");
      } else {
        frame.removeAttribute("tabindex");
        frame.removeAttribute("aria-label");
      }
    }
  }
  window.addEventListener("resize",fitMath);
  document.fonts.ready.then(fitMath);
  function display(k,{focus=false,locate=true}={}) {
    id=k;
    if (!k) {
      current.innerHTML='<h1>Ingen treff</h1><p class="outside">Endre søket eller nullstill vala i registeret.</p>';
      get("position").textContent="Provregister";
      document.title="Ingen treff · formlære";
    } else {
      const prop=P.get(k), s=S.get(k);
      current.innerHTML=prop?article(prop):proof(s,"",true);
      get("position").innerHTML=prop?'<span>Del '+prop.n[0]+'</span>'+file(prop.pdf||"formlaere.pdf",prop.page,prop.pdf==="merknader.pdf"?"Merknadene · s.":"Traktaten · s."):
        '<span>Lean '+esc(D.checked.version)+'</span> <span>Modul '+esc(plain(s.module))+'</span>';
      for(const details of current.querySelectorAll("details[data-name]")) {
        details.addEventListener("toggle",()=>{if(details.open)fill(details);});
        if(details.open) fill(details);
      }
      document.title=(prop?prop.n:plain(k))+" · Provregister · formlære";
    }
    fitMath();
    controls(k,locate);
    main.scrollTop=0;
    if(focus) main.focus({preventScroll:true});
  }
  function drawer(show=false) {
    show=show&&compact.matches;
    panel.classList.toggle("shown",show);
    get("shade").hidden=!show;
    const menu=get("browse");
    menu.setAttribute("aria-expanded",show);
    menu.setAttribute("aria-label",show?"Lukk registeret":"Opne registeret");
    menu.innerHTML=icon(show?"close":"index");
    main.inert=show;
    if(show) {
      controls(id,true);
      if(id) rows.querySelector("[aria-current]")?.scrollIntoView({block:"center"});
    }
  }
  let lastWrite=0, burst=0, pendingURL=0;
  function locationFor(k,options) {
    clearTimeout(pendingURL);
    if(options.initial||location.hash==="#"+k)return;
    const now=performance.now();
    // Ved rask blaing skal lesaren sleppe hundrevis av mellomsteg i historikken.
    burst=now-lastWrite>1100?1:burst+1;
    lastWrite=now;
    const write=()=>{
      try {
        if(options.replace)history.replaceState(null,"","#"+k);
        else history.pushState(null,"","#"+k);
      } catch(error) {
        if(error.name!=="SecurityError")throw error;
      }
    };
    if(burst>32)pendingURL=setTimeout(write,380);
    else write();
  }
  function visit(k,opts={}) {
    if(!P.has(k)&&!S.has(k))return;
    if(!matches.includes(k)) {
      reset(P.has(k)?"book":"proof");
      search();
    }
    locationFor(k,opts);
    if(!opts.stay)drawer(false);
    display(k,opts);
  }
  function refresh() {
    search();
    if(matches.length) visit(matches[0],{replace:true,stay:true,locate:false});
    else display("");
  }
  function view(newMode) {
    if(newMode===mode)return;
    const pair=newMode==="book"?S.get(id)?.addresses[0]:P.get(id)?.proofs[0];
    reset(newMode);
    search();
    visit(pair||matches[0],{stay:true});
  }
  function followHash() {
    let n=location.hash.slice(1);
    if(n==="leseflate")return;
    if(!P.has(n)&&!S.has(n)) n="1.6101";
    visit(n,{initial:true});
  }
  function step(x) {
    const k=matches[matches.indexOf(id)+x];
    if(k) visit(k,{focus:true});
  }
  function about() {
    const v=D.counts, check=D.checked;
    const totals=[
      ["Proposisjonar",v.propositions],["Med minst éi kopling til ein sats",v.addresses],
      ["Utan direkte kopling",v.propositions-v.addresses],["Namngjevne satsar",v.theorems],
      ["Av desse er hjelpesatsar",v.theorems-v.linked],["Utan bruk av aksiom",v.axiomsFree],
    ];
    const table=items=>'<table><tbody>'+items.map(([a,b])=>'<tr><th scope="row">'+esc(a)+'</th><td>'+b+'</td></tr>').join("")+'</tbody></table>';
    const counts=Object.entries(D.status).map(([k,a])=>[a,D.counts.classes[k]||0]);
    const links={P:"Ei matematisk følgje med oppgjevne vilkår. Ho kan gjelde berre ein del av proposisjonen.",
      D:"Eit mogleg tilfelle eller ei grense for kva me kan slutte frå det som er gjeve.",
      M:"Ei presis tolking av noko i teksten. Sambandet med det teksten handlar om, krev eit eige skjøn.",
      H:"Eit mellomsteg i eit prov, utan direkte tilvising til eit nummer."};
    const types=Object.entries(links).map(([k,s])=>'<p><b class="of'+k+'">'+D.kinds[k]+' · '+
      v.kinds[k]+'</b><br>'+s+'</p>').join("");
    get("methodBody").innerHTML=
      '<p><b>Lean kontrollerer slutninga frå føresetnadene til konklusjonen.</b> Det står att å avgjere om føresetnadene held, om formaliseringa treff spørsmålet, og om observasjonane stemmer.</p>'+
      '<p>Ved kvart nummer står ordlyden i boka og ei redaksjonell avgrensing. Opne ein sats for å sjå kva han seier, kva han byggjer på, og korleis han er prova.</p>'+
      table(totals)+'<p>Fleire satsar kan høyre til eitt nummer, og same sats kan gjelde fleire stader. Tala måler omfanget av arbeidet.</p>'+
      '<h3>Proposisjonane i boka</h3>'+table(counts)+
      '<h3>Korleis satsane er knytte til teksten</h3>'+types+
      '<h3>Kontroll i Lean '+esc(check.version)+'</h3>'+
      '<p>Kjerna har kontrollert '+check.declarations+' lokale deklarasjonar på nytt i eit miljø med dei eksterne biblioteka som grunnlag. Dei '+check.modules+' modulane høyrer til denne utgåva.</p>'+
      '<p>For kvar namngjeven sats er alle aksiom i provet og føresetnadene det byggjer på, spora. Dei einaste tillatne er <code>propext</code> (ekstensjonalitet for utsegner), <code>Quot.sound</code> (likskap i kvotientar) og <code>Classical.choice</code> (valaksiomet).</p>'+
      '<p>Frå det nye miljøet er '+check.excluded+' kompilatorhjelparar og '+check.excludedSpecializations.length+' spesialiseringar utan provkropp haldne ute. Ingen av dei kontrollerte prova kan byggje på desse.</p>'+
      '<p>«Byggjer på» viser dei næraste namngjevne satsane i denne samlinga. Lista kjem frå dei formelle deklarasjonane. «Også knytt til» og «Rekkjevidd» er redaksjonelle vurderingar.</p>'+
      '<h3>Slik finn du fram</h3><p>Vel eit nummer eller skriv det i søkjefeltet. Vel Satsar for å søkje i Lean. Skråstrek opnar søket, piltastane blar mellom treffa. Trykk Escape for å lukke.</p>'+
      '<p>Registeret verkar utan nett. Sidelenkjene går til <i>formlaere.pdf</i> og <i>merknader.pdf</i> når dei ligg i same mappe. Lenkjene til eksterne kjelder krev nett.</p>'+
      '<details><summary>Kontrollsummar for utgåva</summary><dl>'+
      Object.entries({"Kjeldegrunnlag":D.edition,"Manuskript":D.manuscript,...D.fingerprints}).map(([k,val])=>
        '<dt>'+esc(k)+'</dt><dd><code>'+esc(val)+'</code></dd>').join("")+'</dl></details>';
  }
  get("edition").textContent="Lean "+D.checked.version+" · "+D.edition.slice(0,10);
  get("bprops").addEventListener("click",()=>view("book"));
  get("bproofs").addEventListener("click",()=>view("proof"));
  get("reset").addEventListener("click",()=>{
    const active=id;
    reset(mode);search();visit(active||matches[0],{stay:true});
    input.focus();
  });
  input.addEventListener("input",refresh);
  for(const ctl of [group,status,which]) ctl.addEventListener("change",refresh);
  input.addEventListener("keydown",ev=>{
    if(ev.key==="Enter"&&matches.length){
      ev.preventDefault();visit(matches[0],{focus:true});
    }
    if(ev.key==="ArrowDown") { ev.preventDefault();rows.querySelector("a")?.focus(); }
  });
  get("back").addEventListener("click",()=>step(-1));
  get("forward").addEventListener("click",()=>step(1));
  get("browse").addEventListener("click",()=>drawer(!panel.classList.contains("shown")));
  get("shade").addEventListener("click",()=>drawer(false));
  const box=get("method");
  get("shut").addEventListener("click",()=>box.close());
  for(const key of ["about","inspect"])get(key).addEventListener("click",()=>{
    about();box.showModal();box.scrollTop=0;
  });
  box.addEventListener("click",ev=>{if(ev.target===box){
    const r=box.getBoundingClientRect();
    if(ev.clientX<r.left||ev.clientX>r.right||ev.clientY<r.top||ev.clientY>r.bottom)box.close();
  }});
  document.addEventListener("click",ev=>{
    if(ev.defaultPrevented||ev.ctrlKey||ev.altKey||ev.metaKey||ev.shiftKey)return;
    const anchor=ev.target.closest('a[href^="#"]');
    if(!anchor)return;
    const k=anchor.getAttribute("href").slice(1);
    if(k==="leseflate"){ev.preventDefault();drawer(false);main.focus();return;}
    if(!P.has(k)&&!S.has(k))return;
    ev.preventDefault();visit(k,{focus:true});
  });
  document.addEventListener("keydown",ev=>{
    if(ev.key==="Escape"&&box.open){ev.preventDefault();box.close();return;}
    if(ev.ctrlKey||ev.metaKey||ev.altKey||box.open||ev.defaultPrevented)return;
    if(ev.key==="Escape"&&panel.classList.contains("shown")){
      drawer(false);get("browse").focus();return;
    }
    if(ev.target.closest("input,select,textarea,pre"))return;
    if(ev.key==="/"){
      ev.preventDefault();drawer(true);input.focus();input.select();return;
    }
    if(ev.target.closest("#rows")&&["ArrowDown","ArrowUp"].includes(ev.key)){
      ev.preventDefault();
      (ev.key==="ArrowDown"?ev.target.nextElementSibling:ev.target.previousElementSibling)?.focus();
      return;
    }
    if(!panel.classList.contains("shown") && ["ArrowRight","ArrowLeft"].includes(ev.key)){
      ev.preventDefault();step(ev.key==="ArrowRight"?1:-1);
    }
  });
  window.addEventListener("hashchange",followHash);
  compact.addEventListener("change",()=>{drawer(false);last="";controls(id,true);});
  reset("book");
  search();
  followHash();
})();
