// Les kjernen ut av index.html og skriv K, pref og stempelbanene til stdout som JSON.
const fs=require("fs");
const src=fs.readFileSync(process.argv[2],"utf8");
const k=src.slice(src.indexOf("/*KJERNE"),src.indexOf("/*SLUTT KJERNE*/"));
const ut=new Function(k+";return {K:[...KK],pref:[...PREF],nfill:[...NFILL],prog:PROG.map(p=>({id:p.id,lab:p.lab,o:p.o}))}")();
process.stdout.write(JSON.stringify(ut));
