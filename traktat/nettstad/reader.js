const say=(no,en)=>document.documentElement?.lang==="en"?en:no;
(async function siteInit(){
  const response=await fetch(say("/traktat/document.json","/traktat/document.en.json"),{cache:"no-cache"});
  if(!response.ok)throw new Error("Kunne ikkje laste formlære");
  const documentData=await response.json(),companion=new Set(documentData.apparatusPropositions);
  // Proofs and examples are printed in the companion, under the same numbers.
  const DATA=documentData.props.filter(d=>!companion.has(d.n)),TOKENS=documentData.tokens.filter(tok=>tok.kind!=="prop"||!companion.has(tok.n));
  if(documentData.schemaVersion!==1||!DATA.length)throw new Error("Ufullstendig utgåve av formlære");
  const expectedSource=document.querySelector('meta[name="formlaere-source"]').content;
  if(expectedSource!==documentData.sourceHash)throw new Error("Utgåva er oppdatert. Last sida på nytt.");
  const byNum=new Map(DATA.map(d=>[d.n,d]));
  for(const d of DATA){d.kids=[];let p=d.n.slice(0,-1);while(p&&!byNum.has(p))p=p.slice(0,-1);d.parent=p||null;}
  for(const d of DATA){if(d.parent)byNum.get(d.parent).kids.push(d);}
  function depthOf(d){return d.parent?1+depthOf(byNum.get(d.parent)):0;}
  for(const d of DATA)d.depth=Math.min(4,depthOf(d));
  const roots=DATA.filter(d=>!d.parent),order=DATA.map(d=>d.n);
  const byRow=new Map(),read=document.getElementById("read"),stream=document.getElementById("stream"),svg=document.getElementById("tree"),NS="http://www.w3.org/2000/svg";
  const MAXDEPTH=Math.min(4,Math.max(...DATA.map(d=>d.depth)));
  let current=order[0],hashTimer=0,scrollFrame=0,navUntil=0,limit=MAXDEPTH;
  const reducedMotion=window.matchMedia("(prefers-reduced-motion: reduce)");
  const catalog={sources:documentData.sources};
  const sources=new Map(documentData.sources.map(s=>[String(s.id),s]));
  const allNotes=documentData.notes,noteById=new Map(allNotes.map(note=>[note.id,note]));
  function sourceButton(id){
    const number=sources.get(id).number;
    const link=make("a","xref",String(number));link.href=(tractate?say("/traktat/merknader.pdf","/traktat/formlaere-en-notes.pdf")+"#nameddest=":"#")+"referanse-"+id;
    link.setAttribute("aria-label",say("Til referanse ","To reference ")+number);
    bindPreview(link,()=>sourcePreview(id));
    return link;
  }
  function appendSources(el,ids){
    ids.forEach((id,index)=>{if(index)el.appendChild(document.createTextNode(", "));el.appendChild(sourceButton(String(id)));});
  }
  function appendGlossary(){
    if(!documentData.glossary?.length)return;
    const section=make("section","endmatter glossary");section.id="ordliste";
    const heading=make("h2","section-title","Ordliste");heading.id="ordliste-tittel";
    section.setAttribute("aria-labelledby",heading.id);section.appendChild(heading);
    const list=make("dl","glossary-list");
    for(const item of documentData.glossary){
      const entry=make("div","glossary-entry");entry.id="ord-"+item.id;
      const term=make("dt","glossary-term",item.term);
      if(item.symbol)term.appendChild(make("span","glossary-symbol",item.symbol));
      const definition=make("dd","glossary-definition");
      if(item.fields?.length)definition.appendChild(make("div","endnote-meta",item.fields.join(" · ")));
      definition.appendChild(make("p","",item.definition));
      if(item.connection)definition.appendChild(make("p","",item.connection));
      if(item.propositions?.length||item.sources?.length){
        const refs=make("p","glossary-links");
        for(const [index,n] of (item.propositions||[]).entries()){
          if(index)refs.appendChild(document.createTextNode(", "));
          refs.appendChild(propositionLink(n,true));
        }
        if(item.sources?.length){
          refs.appendChild(document.createTextNode((item.propositions?.length?" · ":"")+"Kjelder: "));
          appendSources(refs,item.sources);
        }
        definition.appendChild(refs);
      }
      entry.append(term,definition);list.appendChild(entry);
    }
    section.appendChild(list);stream.appendChild(section);
  }
  function appendEndmatter(){
    for(const [kind,title,items] of [["notat","Notat",allNotes],["referansar","Referansar",[...sources.values()]]]){
      const section=make("section","endmatter");section.id=kind;
      const heading=make("h2","section-title",title);heading.id=kind+"-tittel";
      section.setAttribute("aria-labelledby",heading.id);section.appendChild(heading);
      const list=make("ol","endmatter-list");
      items.forEach((item,index)=>{
        const isNote=kind==="notat",number=item.number;
        const entry=make("li","endnote");entry.id=(isNote?"notat-":"referanse-")+(isNote?item.id:item.id);
        entry.appendChild(make("span","endnote-number",isNote?"n"+number:String(number)));
        const body=make("div","endnote-body");
        if(isNote){
          const meta=make("div","endnote-meta");
          const back=item.proposition?propositionLink(item.proposition,true):make("a","xref","Føreord");
          if(!item.proposition){back.href="#introduksjon";back.setAttribute("aria-label","Til føreordet");}
          meta.appendChild(back);
          if(item.relation)meta.appendChild(document.createTextNode(" · "+item.relation));
          body.appendChild(meta);body.appendChild(make("p","",item.note));
          if(item.sources?.length){
            const refs=make("p","source-links","[");appendSources(refs,item.sources);refs.appendChild(document.createTextNode("]"));body.appendChild(refs);
          }
        }else{
          body.appendChild(make("p","",item.citation));
          const url=item.url||(item.doi?"https://doi.org/"+item.doi:null);
          if(url){try{const parsedUrl=new URL(url);if(["https:","http:"].includes(parsedUrl.protocol)){
            const link=make("a","source-links",item.doi?"DOI: "+item.doi:"Opne kjelda");link.href=parsedUrl.href;link.target="_blank";link.rel="noopener noreferrer";body.appendChild(link);
          }}catch(e){}}
        }
        entry.appendChild(body);list.appendChild(entry);
      });
      section.appendChild(list);stream.appendChild(section);
    }
  }
  let addressWindow=window;
  try{if(window.parent!==window&&window.parent.location.hostname===window.location.hostname)addressWindow=window.parent;}catch(e){}
  function hashNumber(){
    try{
      const hash=decodeURIComponent(addressWindow.location.hash.slice(1));
      const source=hash.match(/^referanse-(\d+)$/);
      return source&&documentData.sourceAliases?.[source[1]]?"referanse-"+documentData.sourceAliases[source[1]]:hash;
    }catch(e){return "";}
  }
  // Every internal reference uses one preview and one interaction model.
  const preview=document.createElement("aside");
  preview.className="prop-preview";
  preview.id="prop-preview";
  preview.setAttribute("role","tooltip");
  preview.hidden=true;
  document.body.appendChild(preview);
  let previewAnchor=null,previewMode="";
  function closePreview(){
    if(previewAnchor){
      previewAnchor.classList.remove("previewing");
      previewAnchor.removeAttribute("aria-describedby");
      previewAnchor.removeAttribute("aria-expanded");
    }
    previewAnchor=null;previewMode="";preview.hidden=true;
  }
  const kind=status=>({d:say("definisjon","definition"),a:say("postulat/hypotese","postulate/hypothesis"),t:say("følgje under oppgjevne vilkår","consequence under stated conditions"),
    o:say("observasjon","observation"),i:say("illustrasjon","illustration")}[status]||"");
  function propositionPreview(n){
    const d=byNum.get(n);if(!d)return null;
    return {title:d.n+" · "+kind(d.status),
      text:d.paragraphs.join("\n\n").replace(/\[\[kjelde:[\d,]+\]\]/g,"").replace(/\*{1,2}/g,"").trim()};
  }
  function notePreview(id){
    const note=noteById.get(id);if(!note)return null;
    const relation=note.relation?" · "+note.relation:"";
    const refs=note.sources?.length?"\n\nReferansar: "+note.sources.map(id=>sources.get(String(id)).number).join(", "):"";
    return {title:"Notat "+note.number+" · "+(note.proposition||"Føreord")+relation,text:note.note+refs};
  }
  function sourcePreview(id){
    const source=sources.get(String(id));if(!source)return null;
    const doi=source.doi&&!source.citation.includes(source.doi)?"\n\nDOI: "+source.doi:"";
    return {title:say("Referanse ","Reference ")+source.number,text:source.citation+doi,plain:true};
  }
  const mathRuns=new Map();let mathSerial=0;
  const superDigits=new Map([..."⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺"].map((char,index)=>[char,"0123456789-+"[index]]));
  const subDigits=new Map([..."₀₁₂₃₄₅₆₇₈₉₋₊₌₍₎ᵣ"].map((char,index)=>[char,"0123456789-+=()r"[index]]));
  const mathCharacter=char=>!!char&&(/[\p{Sm}\p{Script=Greek}]/u.test(char)||char.codePointAt(0)>=0x1d400&&char.codePointAt(0)<=0x1d7ff);
  function mathScript(text,start){
    if(text[start]==="{"){
      let depth=1;
      for(let i=start+1;i<text.length;i++){
        if(text[i]==="{")depth++;
        if(text[i]==="}"&&!--depth)return {text:text.slice(start+1,i),end:i+1};
      }
      return null;
    }
    const ascii=text.slice(start).match(/^[A-Za-z0-9]+/);
    const value=ascii?ascii[0]:String.fromCodePoint(text.codePointAt(start));
    return {text:value,end:start+value.length};
  }
  function appendMathText(el,text){
    const native=/⟦math:([a-f0-9]{24})⟧/g;
    if(native.test(text)){
      native.lastIndex=0;let cursor=0;
      for(const match of text.matchAll(native)){
        appendMathText(el,text.slice(cursor,match.index));
        const expression=documentData.mathematics?.[match[1]];
        if(!expression?.mathml)throw new Error("Manglande matematikk i utgåva");
        const node=make("span",expression.display?"native-math math-display":"native-math");
        const key=String(++mathSerial);
        node.setAttribute("data-source",expression.tex);node.setAttribute("data-math-id",key);
        node.setAttribute("data-display",expression.display?"block":"inline");mathRuns.set(key,node);
        if(expression.display){
          node.setAttribute("tabindex","0");node.setAttribute("role","region");
          node.setAttribute("aria-label",say("Matematisk uttrykk; rull vassrett ved behov","Mathematical expression; scroll sideways if needed"));
        }
        // Build-time Pandoc output is restricted to validated MathML elements.
        node.innerHTML=expression.mathml.replace(/stretchy="true" form="(prefix|postfix)"/g,'stretchy="false" form="$1"');
        cursor=match.index+match[0].length;
        // Punctuation after an inline formula must not start the next line.
        const tail=expression.display?"":text.slice(cursor).match(/^[.,;:)]+/)?.[0]||"";
        if(tail){
          const unit=make("span","math-unit");unit.appendChild(node);unit.appendChild(document.createTextNode(tail));
          el.appendChild(unit);cursor+=tail.length;
        }else el.appendChild(node);
      }
      appendMathText(el,text.slice(cursor));return;
    }
    // Scripts are presentation only. Ordinary numbers, dates and citation IDs
    // remain plain text; source spelling is retained for copying a formula.
    let plain=0,index=0;
    while(index<text.length){
      const start=index,char=String.fromCodePoint(text.codePointAt(index));
      let end=index+char.length;
      if(/[A-Za-z0-9]/.test(char)){
        const ascii=text.slice(index).match(/^[A-Za-z0-9]+/)[0];end=index+ascii.length;
      }else if(!mathCharacter(char)){index=end;continue;}
      if(text[end]==="̂")end++;
      const baseEnd=end;
      const scripts=[];
      while(end<text.length){
        const operator=text[end];
        if((operator==="_"||operator==="^")&&end+1<text.length){
          const value=mathScript(text,end+1);if(!value)break;
          scripts.push({operator,text:value.text});end=value.end;
        }else if(superDigits.has(operator)||subDigits.has(operator)){
          const mapping=superDigits.has(operator)?superDigits:subDigits;
          let value="";while(end<text.length&&mapping.has(text[end]))value+=mapping.get(text[end++]);
          scripts.push({operator:mapping===superDigits?"^":"_",text:value});
        }else break;
      }
      if(!scripts.length){index=end;continue;}
      if(start>plain)el.appendChild(document.createTextNode(text.slice(plain,start)));
      const run=make("span","math-inline"),key=String(++mathSerial);
      run.setAttribute("data-source",text.slice(start,end));run.setAttribute("data-math-id",key);
      run.setAttribute("aria-label",text.slice(start,end));mathRuns.set(key,run);
      run.appendChild(make("span","math-base",text.slice(start,baseEnd)));
      const stack=make("span","math-scripts");
      for(const script of scripts){
        const node=make(script.operator==="^"?"sup":"sub","math-script");
        appendMathText(node,script.text);stack.appendChild(node);
      }
      run.appendChild(stack);el.appendChild(run);index=end;plain=end;
    }
    if(plain<text.length)el.appendChild(document.createTextNode(text.slice(plain)));
  }
  function childrenOf(node){return [...(node.childNodes||node.children||[])];}
  function hasMath(node){return node.classList?.contains("math-inline")||node.classList?.contains("native-math")||childrenOf(node).some(hasMath);}
  function forgetMath(node){
    if(node.classList?.contains("math-inline")||node.classList?.contains("native-math"))mathRuns.delete(node.getAttribute("data-math-id"));
    childrenOf(node).forEach(forgetMath);
  }
  function includesMathNode(selection,node){
    if(selection.containsNode(node,false))return true;
    // Chromium can report false for a fully selected MathML block. Compare
    // DOM range boundaries so a whole formula still copies as canonical TeX.
    if(!document.createRange||!selection.getRangeAt)return false;
    const selected=selection.getRangeAt(0),contents=document.createRange();
    if(!selected.compareBoundaryPoints)return false;
    contents.selectNodeContents(node);
    return selected.compareBoundaryPoints(0,contents)<=0&&selected.compareBoundaryPoints(2,contents)>=0;
  }
  function copiedMath(node,selection,inFormula=false){
    if(node.nodeType===3||node.tagName==="#TEXT")return node.textContent;
    if(["annotation","annotation-xml"].includes((node.localName||node.tagName||"").toLowerCase()))return "";
    if(node.classList?.contains("native-math")){
      const original=mathRuns.get(node.getAttribute("data-math-id"));
      if(original&&includesMathNode(selection,original)){
        const display=original.getAttribute("data-display")==="block";
        return (display?"\\[":"\\(")+original.getAttribute("data-source")+(display?"\\]":"\\)");
      }
      return childrenOf(node).map(child=>copiedMath(child,selection)).join("");
    }
    if(node.classList?.contains("math-inline")){
      const original=mathRuns.get(node.getAttribute("data-math-id"));
      if(original&&includesMathNode(selection,original))return original.getAttribute("data-source");
      const children=childrenOf(node);
      const hasBase=children.some(child=>child.classList?.contains("math-base")&&child.textContent);
      return children.map(child=>copiedMath(child,selection,hasBase)).join("");
    }
    const children=childrenOf(node);
    let value=children.length?children.map(child=>copiedMath(child,selection,inFormula)).join(""):node.textContent;
    if(inFormula&&node.classList?.contains("math-script")){
      const operator=node.tagName==="SUP"?"^":"_";
      return operator+([...value].length===1?value:"{"+value+"}");
    }
    if(node.tagName==="BR")return "\n";
    if(["P","ARTICLE","H2","LI","DT","DD","SECTION"].includes(node.tagName))value+="\n";
    return value;
  }
  document.addEventListener("copy",event=>{
    const selection=window.getSelection();
    if(!event.clipboardData||!selection||selection.isCollapsed||selection.rangeCount!==1)return;
    const within=container=>container.contains(selection.anchorNode)&&container.contains(selection.focusNode);
    if(!within(read)&&!within(preview))return;
    const fragment=selection.getRangeAt(0).cloneContents();
    if(!hasMath(fragment))return;
    event.clipboardData.setData("text/plain",copiedMath(fragment,selection).replace(/\n{3,}/g,"\n\n").trimEnd());
    event.preventDefault();
  });
  function showPreview(anchor,mode,content){
    if(!content)return;
    if(previewAnchor&&previewAnchor!==anchor)closePreview();
    previewAnchor=anchor;previewMode=mode;
    anchor.classList.add("previewing");
    anchor.setAttribute("aria-describedby","prop-preview");
    anchor.setAttribute("aria-expanded","true");
    const number=document.createElement("div");
    number.className="prop-preview-num";
    number.textContent=content.title;
    const body=document.createElement("div");
    body.className="prop-preview-body";
    const full=content.text.trim();
    let excerpt=full.length>335?full.slice(0,332).trimEnd():full;
    const partialMath=excerpt.lastIndexOf("⟦math:");
    if(partialMath>excerpt.lastIndexOf("⟧"))excerpt=excerpt.slice(0,partialMath).trimEnd();
    const visible=excerpt+(excerpt.length<full.length?"…":"");
    if(content.plain)body.textContent=visible;else appendMathText(body,visible);
    forgetMath(preview);preview.replaceChildren(number,body);
    preview.hidden=false;
    const rect=anchor.getBoundingClientRect();
    const width=preview.getBoundingClientRect().width;
    const left=Math.max(12,Math.min(window.innerWidth-width-12,rect.left+rect.width/2-width/2));
    const height=preview.getBoundingClientRect().height;
    const roomAbove=rect.top-12,roomBelow=window.innerHeight-rect.bottom-12;
    let top=roomAbove>=height?rect.top-height-9:rect.bottom+9;
    if(top+height>window.innerHeight-8&&roomAbove>roomBelow)top=rect.top-height-9;
    preview.style.left=left+"px";
    preview.style.top=Math.max(8,Math.min(top,window.innerHeight-height-8))+"px";
  }
  function bindPreview(link,content,navigate){
    let pointerType="mouse";
    link.addEventListener("pointerdown",e=>{pointerType=e.pointerType;});
    link.addEventListener("touchstart",()=>{pointerType="touch";},{passive:true});
    link.addEventListener("pointerenter",e=>{
      if(e.pointerType==="mouse"||e.pointerType==="pen")showPreview(link,"hover",content());
    });
    link.addEventListener("pointerleave",e=>{
      if((e.pointerType==="mouse"||e.pointerType==="pen")&&previewAnchor===link&&previewMode==="hover")closePreview();
    });
    link.addEventListener("focus",()=>{
      if(link.matches(":focus-visible"))showPreview(link,"focus",content());
    });
    link.addEventListener("blur",()=>{if(previewAnchor===link)closePreview();});
    link.addEventListener("click",e=>{
      e.stopPropagation();clearTimeout(hashTimer);
      const modified=e.metaKey||e.ctrlKey||e.shiftKey||e.altKey;
      const touch=pointerType==="touch"&&e.detail!==0&&!modified;
      pointerType="mouse";
      if(touch&&!(previewAnchor===link&&previewMode==="tap")){
        e.preventDefault();showPreview(link,"tap",content());return;
      }
      closePreview();
      // Native anchors retain keyboard, modifier-key and browser hash behavior.
      if(navigate&&!(link.tagName==="A"&&modified)){e.preventDefault();navigate();}
    });
  }
  function propositionLink(n,native=false){
    const link=make(native?"a":"button","xref",n);link.dataset.ref=n;
    if(native)link.href="#"+n;else link.type="button";
    link.setAttribute("aria-label",say("Vis proposisjon ","Show proposition ")+n);
    bindPreview(link,()=>propositionPreview(n),()=>{
      clearTimeout(placeTimer);
      try{const history=addressWindow.history;history.replaceState({top:read.scrollTop},"");history.pushState(null,"","#"+n);}catch(e){}
      go(n);
    });
    return link;
  }
  function addLinkedText(el,text){
    // Only parenthesized proposition citations become links; numbers in
    // mathematical expressions, dates and note numbers stay untouched.
    const group=/\((\s*\d+(?:\.\d+)*(?:\s*[,;–—−-]\s*\d+(?:\.\d+)*)*\s*)\)/g;
    let start=0,m;
    while((m=group.exec(text))!==null){
      appendMathText(el,text.slice(start,m.index));
      const inner=m[1],numberPattern=/\d+(?:\.\d+)*/g,span=make("span","xref-group");
      let last=0,match;
      appendMathText(span,"(");
      while((match=numberPattern.exec(inner))!==null){
        appendMathText(span,inner.slice(last,match.index));
        const n=match[0];
        if(n.includes(".")&&byNum.has(n)){
          span.appendChild(propositionLink(n));
        }else span.appendChild(document.createTextNode(n));
        last=match.index+n.length;
      }
      appendMathText(span,inner.slice(last)+")");el.appendChild(span);
      start=group.lastIndex;
    }
    appendMathText(el,text.slice(start));
  }
  function richText(el,s){
    for(const part of s.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g)){
      if(!part)continue;
      if(part.startsWith("**")&&part.endsWith("**")){
        const b=document.createElement("strong");addLinkedText(b,part.slice(2,-2));el.appendChild(b);
      }else if(part.startsWith("*")&&part.endsWith("*")){
        const em=document.createElement("em");addLinkedText(em,part.slice(1,-1));el.appendChild(em);
      }else addLinkedText(el,part);
    }
  }
  function rich(el,s){
    const pattern=/\[\[kjelde:(\d+(?:,\d+)*)\]\]/g;let cursor=0;
    for(const match of s.matchAll(pattern)){
      richText(el,s.slice(cursor,match.index));
      const sup=make("sup","source-ref");appendSources(sup,match[1].split(","));el.appendChild(sup);
      cursor=match.index+match[0].length;
    }
    richText(el,s.slice(cursor));
  }
  function addNoteLinks(el,ids=[]){
    for(const id of ids){const note=noteById.get(id);if(!note)continue;
      const link=make("a","xref note-ref","n"+note.number);link.href="#notat-"+id;
      link.setAttribute("aria-label","Til notat "+note.number);
      bindPreview(link,()=>notePreview(id));el.appendChild(link);
    }
  }
  // Dismiss previews on scrolling, tapping elsewhere, rotating or Escape.
  read.addEventListener("scroll",closePreview,{passive:true});
  document.addEventListener("pointerdown",e=>{
    if(previewAnchor&&!previewAnchor.contains(e.target))closePreview();
  },{capture:true});
  document.addEventListener("keydown",e=>{
    if(e.key==="Escape")closePreview();
    else if(document.activeElement===document.body&&["ArrowDown","ArrowUp","PageDown","PageUp","Home","End"," "].includes(e.key))read.focus({preventScroll:true});
  });
  window.addEventListener("resize",closePreview,{passive:true});
  function make(tag,cls,text){
    const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el;
  }
  const FIGURES_AFTER={};
  for(const figure of documentData.figures)(FIGURES_AFTER[figure.after]??=[]).push(figure);
  function figureSet(n,captions){
    if(!FIGURES_AFTER[n])return null;
    const group=make("div","figure-set");
    group.setAttribute("aria-label",say("Illustrasjonar knytte til proposisjon ","Drawings for proposition ")+n);
    for(const item of FIGURES_AFTER[n]){
      const figure=make("figure","tractate-figure");
      const img=document.createElement("img");
      img.src="/traktat/illustrations/"+item.file;
      img.alt=item.alt;
      img.loading="eager";
      img.decoding="async";
      const open=make("a","figure-open");
      open.href=img.src;open.target="_blank";open.rel="noopener noreferrer";
      open.setAttribute("aria-label",say("Opne figuren i full storleik: ","Open the drawing at full size: ")+item.alt);
      open.appendChild(img);figure.appendChild(open);
      if(captions&&item.caption)figure.appendChild(make("figcaption","figure-caption",item.caption));
      group.appendChild(figure);
    }
    return group;
  }
  const tractate=documentData.traktatform===true;
  const bodyStart=TOKENS.findIndex(tok=>tok.kind==="heading"&&tok.text==="Føreord");
  const readingStart=TOKENS.findIndex(tok=>tok.kind==="heading"&&tok.text==="Lesekode");
  if(!tractate&&bodyStart<0)throw new Error("Føreord manglar i formlære");
  if(!tractate&&readingStart<0)throw new Error("Lesekode manglar i formlære");
  // What the companion prints under a number opens under it here: what the proposition is and rests on, its notes, sources, proofs and examples.
  function openNumber(n,button,row){
    setCurrent(n,true,false);
    const open=row.lastElementChild;
    if(open.classList.contains("companion")){forgetMath(open);open.remove();button.setAttribute("aria-expanded","false");return;}
    const panel=make("div","companion");
    for(const prop of documentData.props){
      const own=prop.n===n;
      if(!own&&!(companion.has(prop.n)&&printedAbove(prop.n)===n))continue;
      const line=make("p","companion-kind",(own?"":prop.n+" · ")+kind(prop.status));
      (prop.grounds||[]).forEach((ground,index)=>{
        line.appendChild(document.createTextNode(index?", ":say(" · av "," · from ")));
        line.appendChild(byNum.has(ground)?propositionLink(ground):document.createTextNode(ground));
      });
      panel.appendChild(line);
      if(!own)for(const text of prop.paragraphs){const p=make("p");rich(p,text);panel.appendChild(p);}
      const figures=own?null:figureSet(prop.n,true);if(figures)panel.appendChild(figures);
      for(const id of prop.notes){
        const note=noteById.get(id),p=make("p");rich(p,note.note);
        if(note.sources?.length){const refs=make("sup","source-ref");appendSources(refs,note.sources);p.appendChild(refs);}
        panel.appendChild(p);
      }
      const cited=own?new Set(prop.paragraphs.flatMap(text=>[...text.matchAll(/\[\[kjelde:([\d,]+)\]\]/g)].flatMap(match=>match[1].split(",")))):[];
      for(const id of cited)panel.appendChild(make("p","companion-source",sources.get(id).number+" · "+sources.get(id).citation));
    }
    row.appendChild(panel);button.setAttribute("aria-expanded","true");
  }
  function printedAbove(n){while(!byNum.has(n))n=n.slice(0,-1);return n;}
  const visibleTokens=tractate?TOKENS.filter(tok=>tok.kind==="prop"||tok.part):TOKENS.slice(bodyStart);
  // The cover of the book. Two equal squares: the one that only stayed lies where it falls, the one that is held comes back.
  function cover(){
    const section=make("section","opening"),title=make("h1","opening-title"),line=make("p","opening-line"),touched=new Set();
    title.append(make("span","opening-author",documentData.author),document.createTextNode(documentData.title));
    line.setAttribute("aria-live","polite");section.append(title,line);
    const held=Math.random()<.5?0:1;
    [say("Rør det venstre kvadratet","Touch the left square"),say("Rør det høgre kvadratet","Touch the right square")].forEach((name,index)=>{
      const square=make("button","opening-square");square.type="button";square.setAttribute("aria-label",name);
      square.addEventListener("click",()=>{
        square.classList.add("down");
        if(index===held)setTimeout(()=>square.classList.remove("down"),1450);
        touched.add(index);
        if(touched.size===2&&!line.textContent)setTimeout(()=>{appendMathText(line,byNum.get(documentData.backCover).paragraphs.join(" "));line.classList.add("shown");},2200);
      });
      section.appendChild(square);
    });
    return section;
  }
  if(tractate&&byNum.has(documentData.backCover))stream.appendChild(cover());
  const propositionStrip=document.querySelector(".strip");
  let propositionSection=null;
  for(const tok of visibleTokens){
    if(tok.kind==="heading"){const sub=tok.part==="afterword"&&tok.text!==say("Etterord","Afterword"),h=make(sub?"h3":"h2",sub?"essay-title":"section-title",tok.text);h.id=tok.text===say("Føreord","Foreword")?"introduksjon":"del-"+tok.text.toLowerCase().replace(/[^a-z0-9æøå]+/g,"-").replace(/^-|-$/g,"");stream.appendChild(h);}
    else if(tok.kind==="paragraph"){const p=make("p","plain-paragraph"+(tok.space?" space":""));rich(p,tok.text);addNoteLinks(p,tok.notes);stream.appendChild(p);}
    else if(tok.kind==="prop"){
      if(!propositionSection){
        propositionSection=make("section","proposition-section");
        propositionSection.setAttribute("aria-label",say("Proposisjonar og navigasjon","Propositions and navigation"));
        propositionSection.appendChild(propositionStrip);
        stream.appendChild(propositionSection);
      }
      const row=make("article","prop depth"+Math.min(byNum.get(tok.n).depth,4)+(tok.n.length>5?" long":""));row.dataset.n=tok.n;row.id=tok.n;
      const n=make(tractate?"button":"span","n",tok.n);
      if(tractate){
        n.type="button";n.setAttribute("aria-expanded","false");n.setAttribute("aria-label",tok.n+say(", grunnlag og merknader",", grounds and notes"));
        n.addEventListener("click",e=>{e.stopPropagation();openNumber(tok.n,n,row);});
      }else{const marker=make("span","status","["+tok.status+"]");n.appendChild(document.createTextNode(" "));n.appendChild(marker);}
      const body=make("div","t");for(const para of tok.paragraphs){const p=make("p","prop-paragraph");rich(p,tractate?para.replace(/\[\[kjelde:[\d,]+\]\]/g,""):para);body.appendChild(p);}
      if(!tractate)addNoteLinks(body.lastElementChild,tok.notes);
      row.append(n,body);row.addEventListener("click",()=>{if(!window.getSelection()?.toString())setCurrent(tok.n,true,false);});
      byRow.set(tok.n,row);propositionSection.appendChild(row);
      const figures=figureSet(tok.n,!tractate);
      if(figures)propositionSection.appendChild(figures);
    }
  }
  if(!tractate){appendGlossary();appendEndmatter();}
  const VW=358,PAD=0,SGAP=5,YROOT=17,YLAB=8,UNIT=75;
  const branches=roots.flatMap(r=>r.kids);
  const STEP=(VW-2*PAD-SGAP*(roots.length-1))/Math.max(1,branches.length);
  let x=PAD;
  for(const r of roots){r.x0=x;for(const b of r.kids){b.x=x+STEP/2;x+=STEP;}r.x1=x;x+=SGAP;}
  function ancestorBranch(d){
    if(!d||!d.parent)return null;
    while(d.parent&&byNum.get(d.parent)?.parent)d=byNum.get(d.parent);
    return d;
  }
  for(const b of branches)b.shown=b.members=DATA.filter(d=>ancestorBranch(d)?.n===b.n);
  function branchHeight(b){return 12+Math.min(UNIT-14,6*Math.sqrt(b.shown.length));}
  const VH=YROOT+Math.max(0,...branches.map(branchHeight))+5;
  function mk(tag,attrs){const e=document.createElementNS(NS,tag);for(const key in attrs)e.setAttribute(key,attrs[key]);return e;}
  function drawTree(){
    svg.setAttribute("viewBox",`0 0 ${VW} ${VH}`);svg.innerHTML="";
    const sec=byNum.get(current)?.n[0]||"1",group=ancestorBranch(byNum.get(current));const g=mk("g",{});
    for(const r of roots){
      const on=r.n===sec;
      g.appendChild(mk("path",{d:`M${r.x0} ${YROOT} H${r.x1}`,class:"rbar"+(on?" on":"")}));
      const lab=mk("text",{x:(r.x0+r.x1)/2,y:YLAB,class:"rlab"+(on?" on":"")});lab.textContent=r.n;g.appendChild(lab);
      for(const b of r.kids){
        if(!b.shown.length)continue;
        const isBranch=group&&group.n===b.n;
        const ht=branchHeight(b);
        g.appendChild(mk("path",{d:`M${b.x} ${YROOT} V${YROOT+ht}`,class:"stem"+(isBranch?" on":on?" sec":"")}));
        if(isBranch){const i=b.shown.findIndex(d=>d.n===current);if(i>=0){const cy=YROOT+5+(i+.5)/Math.max(1,b.shown.length)*(ht-5);g.appendChild(mk("circle",{cx:b.x,cy,r:2.5,class:"dot"}));}}
      }
    }
    svg.appendChild(g);
    svg.setAttribute("aria-valuemax",order.length);svg.setAttribute("aria-valuenow",order.indexOf(current)+1);svg.setAttribute("aria-valuetext",say("Proposisjon ","Proposition ")+current);
    read.style.setProperty("--tree-height",propositionStrip.offsetHeight+"px");
  }
  function paint(){
    for(const [n,el] of byRow)el.classList.toggle("active",n===current);
    drawTree();
  }
  function hashWrite(){
    clearTimeout(hashTimer);const n=current;
    hashTimer=setTimeout(()=>{try{addressWindow.history.replaceState({top:read.scrollTop},"","#"+n);}catch(e){}},220);
  }
  // The place is kept with the address, so that reload and Back return to it.
  const kept=addressWindow.history.state?.top;let placeTimer=0;
  function keepPlace(){
    clearTimeout(placeTimer);
    placeTimer=setTimeout(()=>{try{addressWindow.history.replaceState({top:read.scrollTop},"");}catch(e){}},220);
  }
  read.addEventListener("scroll",keepPlace,{passive:true});
  function shown(n){let d=byNum.get(n);while(d.depth>limit)d=byNum.get(d.parent);return d.n;}
  function applyDepth(v){
    limit=v;
    for(const [n,el] of byRow){
      el.hidden=byNum.get(n).depth>limit;
      const next=el.nextElementSibling;if(next?.classList.contains("figure-set"))next.hidden=el.hidden;
    }
    for(const b of branches)b.shown=b.members.filter(d=>d.depth<=limit);
  }
  function setDepth(v){
    v=Math.max(0,Math.min(MAXDEPTH,v));if(v===limit)return;
    const top=byRow.get(current).getBoundingClientRect().top;
    applyDepth(v);current=shown(current);paint();hashWrite();
    const row=byRow.get(current);
    read.scrollTop+=row.getBoundingClientRect().top-top;
    if(row.getBoundingClientRect().top<propositionStrip.getBoundingClientRect().bottom)row.scrollIntoView({block:"start"});
    navUntil=performance.now()+80;
  }
  function setCurrent(n,write=true,scroll=false,behavior="smooth"){
    if(!byNum.has(n))return;
    if(byNum.get(n).depth>limit)applyDepth(byNum.get(n).depth);
    current=n;paint();if(write)hashWrite();
    if(scroll){const motion=reducedMotion.matches?"auto":behavior;navUntil=performance.now()+(motion==="smooth"?520:80);byRow.get(n)?.scrollIntoView({block:"start",behavior:motion});}
  }
  function go(n,behavior="smooth"){setCurrent(n,true,true,behavior);}
  function currentFromScroll(){
    if(performance.now()<navUntil)return;
    if(read.scrollTop<=2){if(current!==order[0])setCurrent(order[0],false);return;}
    const scroller=read.getBoundingClientRect();
    const nav=propositionStrip.getBoundingClientRect();
    const navPinned=nav.top<=scroller.top+2&&nav.bottom>scroller.top+2;
    const line=scroller.top+(navPinned?propositionStrip.offsetHeight:0)+20;
    const endmatter=document.getElementById("ordliste")||document.getElementById("notat")||document.getElementById(say("del-etterord","del-afterword"));
    if(endmatter?.getBoundingClientRect().top<=line)return;
    let candidate=null;
    for(const n of order){
      const r=byRow.get(n).getBoundingClientRect();
      if(r.top<=line&&r.bottom>=line){candidate=n;break;}
      if(r.top>line){candidate=n;break;}
    }
    if(!candidate)candidate=shown(order[order.length-1]);
    if(candidate!==current)setCurrent(candidate);
  }
  read.addEventListener("scroll",()=>{if(scrollFrame)return;scrollFrame=requestAnimationFrame(()=>{scrollFrame=0;currentFromScroll();});},{passive:true});
  for(const ev of ["wheel","touchstart","keydown"])read.addEventListener(ev,()=>{navUntil=0;},{passive:true});
  let scrubbing=false,pending=null,raf=0;
  function atPoint(cx,cy){
    const r=svg.getBoundingClientRect();if(!r.width)return null;
    const u=(cx-r.left)/r.width*VW,v=(cy-r.top)/r.height*VH;
    let b=branches[0],dist=Infinity;
    for(const c of branches){const d=Math.abs(c.x-u);if(d<dist){dist=d;b=c;}}
    if(!b)return null;
    if(v<YROOT||!b.shown.length)return b.parent;
    const t=Math.max(0,Math.min(1,(v-YROOT-5)/(branchHeight(b)-5)));
    return (b.shown[Math.min(b.shown.length-1,Math.floor(t*b.shown.length))]||b).n;
  }
  function scrubTo(cx,cy){
    const n=atPoint(cx,cy);if(!n||n===current)return;
    pending=n;if(!raf)raf=requestAnimationFrame(()=>{raf=0;if(pending)go(pending,"auto");pending=null;});
  }
  let hold=0,holdX=0,holdY=0,pinch=null;
  function endHold(){clearTimeout(hold);hold=0;}
  svg.addEventListener("pointerdown",e=>{
    svg.setPointerCapture(e.pointerId);scrubbing=false;holdX=e.clientX;holdY=e.clientY;endHold();
    hold=setTimeout(()=>{hold=0;setDepth(limit===MAXDEPTH?0:limit+1);},450);
    e.preventDefault();
  });
  svg.addEventListener("pointermove",e=>{
    if(hold&&Math.hypot(e.clientX-holdX,e.clientY-holdY)>6){endHold();scrubbing=true;}
    if(scrubbing)scrubTo(e.clientX,e.clientY);
  });
  svg.addEventListener("pointerup",e=>{if(hold){endHold();scrubTo(e.clientX,e.clientY);}scrubbing=false;});
  svg.addEventListener("pointercancel",()=>{endHold();scrubbing=false;});
  svg.addEventListener("contextmenu",e=>e.preventDefault());
  svg.addEventListener("keydown",e=>{
    const rows=order.filter(n=>byNum.get(n).depth<=limit),at=rows.indexOf(current),main=roots.findIndex(r=>r.n===byNum.get(current).n[0]);
    const next={ArrowRight:rows[at+1],ArrowDown:rows[at+1],ArrowLeft:rows[at-1],ArrowUp:rows[at-1],PageDown:roots[main+1]?.n,PageUp:roots[main-1]?.n,Home:rows[0],End:rows[rows.length-1]}[e.key];
    if(next){e.preventDefault();go(next,"auto");}
  });
  function span(e){return Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);}
  read.addEventListener("touchstart",e=>{
    if(e.touches.length!==2||(window.visualViewport?.scale||1)>1.01)return;
    const section=propositionSection.getBoundingClientRect(),view=read.getBoundingClientRect();
    if(section.bottom>view.top&&section.top<view.bottom){endHold();pinch={span:span(e),limit};}
  },{passive:true});
  read.addEventListener("touchmove",e=>{
    if(!pinch||e.touches.length!==2)return;
    // With every proposition open, spreading two fingers enlarges the page.
    if(limit===MAXDEPTH&&pinch.limit===MAXDEPTH&&span(e)>pinch.span){pinch=null;return;}
    if(e.cancelable)e.preventDefault();
    setDepth(pinch.limit+Math.round(Math.log(span(e)/pinch.span)/Math.log(1.3)));
  },{passive:false});
  for(const ev of ["touchend","touchcancel"])read.addEventListener(ev,()=>{pinch=null;},{passive:true});
  read.addEventListener("gesturestart",e=>{if(pinch)e.preventDefault();});
  const PLACE="formlaere-place",blocks=()=>[...read.querySelectorAll("h1,h2,h3,.plain-paragraph,.prop")];
  document.getElementById("other-language")?.addEventListener("click",()=>{
    const top=read.getBoundingClientRect().top,index=blocks().findIndex(el=>el.getBoundingClientRect().bottom>top+60);
    try{sessionStorage.setItem(PLACE,JSON.stringify([index,blocks()[index].getBoundingClientRect().top-top]));}catch(e){}
  });
  let place=null;
  try{place=JSON.parse(sessionStorage.getItem(PLACE));sessionStorage.removeItem(PLACE);}catch(e){}
  const h=hashNumber();if(byNum.has(h))current=h;
  paint();
  // Fonts and figures move the text: land at once, and once more when they are in, unless the reader has moved.
  let moved=false;for(const ev of ["wheel","touchstart","pointerdown","keydown"])window.addEventListener(ev,()=>{moved=true;},{capture:true,passive:true,once:true});
  const land=()=>{
    if(moved)return;
    if(kept!==undefined)read.scrollTop=kept;
    else if(place)read.scrollTop+=blocks()[place[0]].getBoundingClientRect().top-read.getBoundingClientRect().top-place[1];
    else if(byNum.has(h))go(h,"auto");
    else if(h)document.getElementById(h)?.scrollIntoView({block:"start"});
  };
  requestAnimationFrame(()=>{land();Promise.all([document.fonts?.ready,...[...(document.images||[])].map(img=>img.decode().catch(()=>{}))]).then(()=>requestAnimationFrame(land));});
  addressWindow.addEventListener("hashchange",()=>{
    clearTimeout(hashTimer);clearTimeout(placeTimer);
    const top=addressWindow.history.state?.top;if(top!==undefined){navUntil=0;read.scrollTop=top;return;}
    const n=hashNumber();if(byNum.has(n))setCurrent(n,false,true,"auto");else document.getElementById(n)?.scrollIntoView({block:"start"});
  });
})().catch(err=>{const read=document.getElementById("read");if(read)read.textContent=say("Klarte ikkje laste formlære.","Could not load formlære.");console.error(err);});

if(window.matchMedia("(display-mode: standalone)").matches||navigator.standalone){
  document.querySelector('meta[name="viewport"]').content+=",maximum-scale=1,user-scalable=no";
  document.addEventListener("gesturestart",e=>e.preventDefault());
  document.addEventListener("touchmove",e=>{if(e.touches.length>1&&e.cancelable)e.preventDefault();},{passive:false});
}

if('serviceWorker' in navigator && window.isSecureContext){
  window.addEventListener('load',()=>navigator.serviceWorker.register('/service-worker.js',{scope:'/',updateViaCache:'none'}).catch(()=>{}),{once:true});
}
