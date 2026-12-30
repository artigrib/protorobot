// Run from the repository root: node --test tools/pages/workshop_hotair.test.js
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
    test(path+" distinguishes hot-air welding from soldering and independent welding equipment",()=>{
      const html=fs.readFileSync(path,"utf8");
      assert.equal(normalizers(html),normalizers(template));
      const places=JSON.parse(html.match(/const D=(.*?);\nconst P=/s)[1]).places;
      const match=matcher(html);
      const queries=["hot air welding","HOT-AIR WELDING","hot air weld","hot air welder","weld with hot air",
        "welding using hot air","horkovzdušné svařování","horkovzdušná svářečka",
        "svařovat horkým vzduchem","sváření pomocí horkého vzduchu","svařováním horkým vzduchem"];
      for(const q of queries){
        assert.deepEqual(places.filter(p=>match(p,q)).map(p=>p.uid),[],q);
        assert.ok(!match({search:"hot air soldering CNC MIG welding"},q),q+" unrelated equipment");
        assert.ok(match({search:"hot-air welding"},q),q+" English documented process");
        assert.ok(match({search:"svařování horkým vzduchem"},q),q+" Czech documented process");
      }
      const soldering=places.filter(p=>[3,11].includes(p.uid)).map(p=>p.uid);
      for(const q of ["hot air soldering","pájení horkým vzduchem","horkovzdušné pájení","hot air"]){
        assert.deepEqual(places.filter(p=>match(p,q)).map(p=>p.uid),soldering,q);
      }
      const independent=places.filter(p=>p.uid===11).map(p=>p.uid);
      for(const q of ["hot air and welding","hot air soldering and welding","horký vzduch a svařování"]){
        assert.deepEqual(places.filter(p=>match(p,q)).map(p=>p.uid),independent,q);
      }
      assert.ok(match({search:"hot air welding"},"welding"));
      assert.ok(match({search:"hot air welding"},"hot air"));
    });
  }
}
