// Run from the repository root: node --test tools/pages/workshop_turning.test.js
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
  assert.ok(a>=0&&b>a&&c>=0&&d>c,"search implementation found");
  return new Function(normalizers(html)+"\nreturn (p,q)=>{const search={value:q};"+
    html.slice(a,b)+"\nconst raw=normalize(p.search);const entry={keywords:raw+' '+fold(raw)};"+
    html.slice(c,d)+"\nreturn matchesQuery;}")();
}

for(const prefix of ["","en/"]){
  for(const area of ["","brno/","cesko/"]){
    const path=prefix+"dilny/"+area+"index.html";
    test(path+" finds documented lathe operations in Czech and English",()=>{
      const html=fs.readFileSync(path,"utf8");
      assert.equal(normalizers(html),normalizers(template),"generated search matches the template");
      const places=JSON.parse(html.match(/const D=(.*?);\nconst P=/s)[1]).places;
      const documented=places.filter(p=>/\blathes?\b/i.test(p.search));
      if(area==="cesko/"){
        assert.ok([17,39,48,60].every(uid=>documented.some(p=>p.uid===uid)),"known lathe venues");
      }
      const match=matcher(html);
      const queries=["lathe","lathes","turning","soustruh","soustruhy","soustruhu","soustruhem",
        "soustružení","soustružením","soustružit","SOUSTRUŽENÍ"];
      for(const q of queries){
        for(const access of [null,"public","members","students"]){
          for(const mode of [null,"workshop","course","service"]){
            for(const tool of [null,"cnc","laser"]){
              const subset=places.filter(p=>(!access||p.acc===access)&&(!mode||p.mode===mode)&&(!tool||p.tools.includes(tool)));
              assert.deepEqual(subset.filter(p=>match(p,q)).map(p=>p.uid),
                subset.filter(p=>documented.includes(p)).map(p=>p.uid),q+" "+access+" "+mode+" "+tool);
            }
          }
        }
        assert.ok(!match({search:"CNC milling machine drilling woodworking laser cutter"},q),q+" must not imply a lathe");
      }
      assert.ok(match({search:"CNC milling machine"},"frézování"));
      assert.ok(!match({search:"lathe"},"CNC milling"));
      assert.ok(!match({search:"laser cutter"},"turn"));
    });
  }
}
