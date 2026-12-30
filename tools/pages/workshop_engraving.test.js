// Run from the repository root: node --test tools/pages/workshop_engraving.test.js
const {test}=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");

const template=fs.readFileSync("tools/pages/tpl.html","utf8");
const normalizers=html=>html.slice(html.indexOf("function normalize(value)"),html.indexOf("\nconst entries=P.map"));
function matcher(html){
  // Exercise the query preparation and matching actually used by apply(), not a simplified matcher.
  const start=html.indexOf("  const terms=fold(normalize(search.value))");
  const end=html.indexOf("\n  const selected=",start);
  const a=html.indexOf("    const matchesQuery=terms.every(");
  const b=html.indexOf("\n    const matchesRest=",a);
  assert.ok(start>=0&&end>start&&a>=0&&b>a,"search implementation found");
  return new Function(normalizers(html)+"\nreturn (p,q)=>{const search={value:q};"+
    html.slice(start,end)+"\nconst raw=normalize(p.search);const entry={keywords:raw+' '+fold(raw)};"+
    html.slice(a,b)+"\nreturn matchesQuery;}")();
}
for(const prefix of ["","en/"]){
  for(const area of ["","brno/","cesko/"]){
    const path=prefix+"dilny/"+area+"index.html";
    test(path+" finds documented laser engraving tasks in Czech and English",()=>{
      const html=fs.readFileSync(path,"utf8");
      assert.equal(normalizers(html),normalizers(template),"generated search matches the template");
      const places=JSON.parse(html.match(/const D=(.*?);\nconst P=/s)[1]).places;
      const match=matcher(html);
      const documented=places.filter(p=>/\blaser (?:cutting (?:and )?)?engraving\b/i.test(p.search));
      if(area==="brno/") assert.ok(documented.some(p=>p.uid===73),"Kreatárium documents engraving");
      if(area==="cesko/") assert.ok(documented.length>=12,"national directory contains positive examples");
      assert.ok(places.some(p=>p.tools.includes("laser")&&!documented.includes(p)),"generic laser is not evidence of engraving");
      const queries=["laser engraving","laser engrave","engrave with laser","engrave with a laser",
        "engrave using the laser","gravírování laserem","gravírovat laserem","laserové gravírování",
        "gravírovat pomocí laseru","LASEROVÉ GRAVÍROVÁNÍ"];
      for(const q of queries){
        for(const access of [null,"public","members","students"]){
          for(const mode of [null,"workshop","course","service"]){
            for(const tool of [null,"laser"]){
              const subset=places.filter(p=>(!access||p.acc===access)&&(!mode||p.mode===mode)&&(!tool||p.tools.includes(tool)));
              assert.deepEqual(subset.filter(p=>match(p,q)).map(p=>p.uid),
                subset.filter(p=>documented.includes(p)).map(p=>p.uid),q+" "+access+" "+mode+" "+tool);
            }
          }
        }
      }
      const {normalize,fold}=new Function(normalizers(html)+"\nreturn {normalize,fold};")();
      for(const q of ["laser cutting","řezat laserem","laserové řezání"]){
        assert.equal(fold(normalize(q)),"laser",q);
      }
      assert.equal(fold(normalize("laser")),"laser");
      assert.ok(!match({search:"laser cutter"},"engrave with a laser"));
      assert.ok(!match({search:"CNC engraving"},"gravírovat laserem"));
      assert.ok(!match({search:"laser engraving"},"CNC engraving"));
    });
  }
}
