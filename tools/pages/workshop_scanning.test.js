// Run from the repository root: node --test tools/pages/workshop_scanning.test.js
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
    html.slice(a,b)+"\nconst raw=normalize(p.search);const entry={access:p.acc,keywords:raw+' '+fold(raw)};"+
    html.slice(c,d)+"\nreturn matchesQuery;}")();
}
for(const prefix of ["","en/"]){
  for(const area of ["","brno/","cesko/"]){
    const path=prefix+"dilny/"+area+"index.html";
    test(path+" understands reverse-order 3D scanning tasks",()=>{
      const html=fs.readFileSync(path,"utf8");
      assert.equal(normalizers(html),normalizers(template));
      const places=JSON.parse(html.match(/const D=(.*?);\nconst P=/s)[1]).places;
      const match=matcher(html);
      const documented=places.filter(p=>/\b3d (?:scanning|scanner)\b/i.test(p.search));
      if(area==="cesko/")assert.ok(documented.length>0);
      const queries=["3D scanning","3D skenování","scan in 3D","scanning in 3-D",
        "skenovat ve 3D","skenování ve 3D","sken ve 3-D","skenováním v 3D"];
      for(const q of queries){
        for(const access of ["","public","members","students"]){
          for(const extra of ["","laser","3D printing","CNC","CAD"]){
            const query=[q,extra].filter(Boolean).join(" ");
            const ids=items=>items.map(p=>p.uid);
            const filter=p=>!access||p.acc===access;
            assert.deepEqual(ids(places.filter(p=>filter(p)&&match(p,query))),
              ids(documented.filter(p=>filter(p)&&(!extra||match(p,extra)))),query+" "+access);
          }
        }
        assert.ok(!match({search:"3D printing CNC",acc:"public"},q));
        assert.ok(!match({search:"document scanner",acc:"public"},q));
      }
      assert.ok(match({search:"3D scanning",acc:"public"},"scan"));
      assert.ok(!match({search:"3D scanning",acc:"public"},"3D printing"));
    });
  }
}
