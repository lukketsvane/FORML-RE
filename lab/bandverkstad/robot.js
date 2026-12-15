// Ein robot går gjennom heile økta på ein telefonskjerm, tek skjermbilete og hentar ut dataa.
// Bruk: node robot.js [mørk]
const {chromium}=require("/opt/node22/lib/node_modules/playwright");
const fs=require("fs");
const tr=n=>Math.floor(Math.random()*n);
(async()=>{
  const mørk=process.argv[2]==="mørk";
  const b=await chromium.launch({executablePath:"/usr/bin/google-chrome"});
  const ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,hasTouch:true,colorScheme:mørk?"dark":"light"});
  const p=await ctx.newPage();const feil=[];
  p.on("console",m=>{if(m.type()==="error")feil.push(m.text())});p.on("pageerror",e=>feil.push(String(e)));
  await p.goto("file:///home/claude/band/index.html");await p.waitForTimeout(800);
  const skot=async(n,full)=>p.screenshot({path:`skjerm/${mørk?"m_":""}${n}.png`,fullPage:!!full});
  await skot("1_intro",true);await p.click("#vidare");
  let teke={},omlasta=false;
  for(;;){
    if(await p.$("#kopier"))break;
    if(await p.$(".val")){
      if(!teke.par){teke.par=1;await skot("2_par")}
      const sym=await p.$('.val[data-v="sym"]'),asym=await p.$('.val[data-v="asym"]');
      await (Math.random()<.75?sym:asym).click();continue;
    }
    if(await p.$("#vidare")){
      const t=await p.textContent("h2");
      if(!teke[t]){teke[t]=1;await skot("3_kort_"+t.replace(/\s+/g,"_"))}
      await p.click("#vidare");continue;
    }
    const hovud=await p.textContent("header span"),stempel=hovud.startsWith("Stempel");
    if(stempel&&Math.random()<.2)await p.click("#nytt");
    const n=2+tr(stempel?4:6);
    for(let i=0;i<n;i++)await p.dispatchEvent(`.cell[data-j="${tr(12)}"]`,"pointerdown");
    const nøkkel=(stempel?"stempel":"sting")+(await p.textContent("h2")).slice(0,4);
    if(!teke[nøkkel]&&hovud.includes("· 4 av")){teke[nøkkel]=1;await skot("4_band_"+nøkkel.replace(/\s+/g,"_"),true)}
    if(!omlasta&&hovud.includes("· 5 av 8")){ // omlasting midt i økta skal ikkje miste steget
      omlasta=true;await p.reload();await p.waitForTimeout(300);
      const etter=await p.textContent("header span");
      console.log("omlasting:",hovud,"->",etter,etter===hovud?"ok":"FEIL");
      await p.dispatchEvent('.cell[data-j="5"]',"pointerdown");
    }
    await p.click("#ferdig");
  }
  await p.waitForTimeout(300);await skot("5_slutt",true);
  const data=await p.inputValue("#data");const S=JSON.parse(data);
  fs.writeFileSync(`okter/robot-${S.id}.json`,data);
  console.log("økt",S.id,"rekkje",S.rekkje.join(">"),"band",S.band.length,"par",S.par.filter(x=>x.val).length,"byte",data.length,"feil:",feil.length?feil:"ingen");
  await b.close();
})();
