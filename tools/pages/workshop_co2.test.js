// Run from the repository root: node --test tools/pages/workshop_co2.test.js
const {test}=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const template=fs.readFileSync("tools/pages/tpl.html","utf8");
const normalizers=html=>html.slice(html.indexOf("function normalize(value)"),html.indexOf("\nconst entries=P.map"));
function matcher(html){
  const a=html.indexOf("  const terms=fold(normalize(search.value))");
  const b=html.indexOf("\n  const selected=",a);
  const c=html.indexOf("    const matchesQuery=terms.every(");
  const d=html.indexOf("\n    const matchesRest=",c);
  assert.ok(a>=0&&b>a&&c>=0&&d>c);
  return new Function(normalizers(html)+"\nreturn (p,q)=>{const search={value:q};"+
    html.slice(a,b)+"\nconst raw=normalize(p.search);const entry={keywords:raw+' '+fold(raw)};"+
    html.slice(c,d)+"\nreturn matchesQuery;}")();
}
for(const prefix of ["","en/"]){
  for(const area of ["","brno/","cesko/"]){
    const path=prefix+"dilny/"+area+"index.html";
    test(path+" distinguishes CO2 laser from an unspecified laser",()=>{
      const html=fs.readFileSync(path,"utf8");
      assert.equal(normalizers(html),normalizers(template));
      const places=JSON.parse(html.match(/const D=(.*?);\nconst P=/s)[1]).places;
      const documented=places.filter(p=>/\bCO[2₂] laser/i.test(p.search));
      if(area==="cesko/")assert.deepEqual(documented.map(p=>p.uid),[16,19,22,24,37]);
      const match=matcher(html);
      for(const q of ["CO2 laser","CO₂ laser","laser CO2","laser CO₂","co2","co₂"]){
        for(const access of [null,"public","members","students"]){
          for(const mode of [null,"workshop","course","service"]){
            const subset=places.filter(p=>(!access||p.acc===access)&&(!mode||p.mode===mode));
            assert.deepEqual(subset.filter(p=>match(p,q)).map(p=>p.uid),
              subset.filter(p=>documented.includes(p)).map(p=>p.uid),q);
          }
        }
        for(const search of ["Congress Centre laser","CO20 laser","CO2 sensor","laser cutter"]){
          if(search==="CO2 sensor"&&(q==="co2"||q==="co₂"))continue;
          assert.ok(!match({search},q),q+" must not match "+search);
        }
      }
      assert.ok(match({search:"CO₂ laser"},"laser"));
      assert.ok(match({search:"laser cutter"},"laser"));
      assert.ok(match({search:"3D printing"},"3D tisk"));
    });
  }
}
