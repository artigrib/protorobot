// Run from the repository root: node --test tools/pages/workshop_pcb_repair.test.js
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
    test(path+" distinguishes PCB repair from fabrication, etching and soldering",()=>{
      const html=fs.readFileSync(path,"utf8");
      assert.equal(normalizers(html),normalizers(template));
      const places=JSON.parse(html.match(/const D=(.*?);\nconst P=/s)[1]).places;
      const match=matcher(html);
      const expected=places.filter(p=>p.uid===22).map(p=>p.uid);
      const queries=["PCB repair","PCB repairs","repair a PCB","repairing PCBs","repair of printed circuit boards",
        "repairing a printed circuit board","oprava DPS","opravy DPS","opravit DPS","opravovat desky plošných spojů",
        "opravit desku plošných spojů","oprava plošného spoje","opravování desek plošných spojů","opravu desky plošných spojů"];
      for(const q of queries){
        assert.deepEqual(places.filter(p=>match(p,q)).map(p=>p.uid),expected,q);
        for(const search of ["PCB fabrication soldering","PCB saw electronics repair","PCB etching","PCB CNC electronics assembly","bike repair PCB fabrication"]){
          assert.ok(!match({search},q),q+" unrelated: "+search);
        }
        for(const search of ["PCB repair","opravy DPS"]){
          assert.ok(match({search},q),q+" documented: "+search);
        }
      }
      assert.ok(match({search:"PCB repair"},"PCB"));
      assert.ok(match({search:"PCB repair"},"repair"));
      assert.ok(!match({search:"PCB repair"},"PCB fabrication"));
      assert.ok(!match({search:"PCB repair"},"PCB etching"));
      assert.ok(!match({search:"PCB repair"},"PCB saw"));
      assert.ok(match({search:"PCB fabrication"},"PCB fabrication"));
      assert.ok(match({search:"PCB etching"},"PCB etching"));
      assert.ok(match({search:"PCB saw"},"PCB saw"));
    });
  }
}
