// Run from the repository root: node --test tools/pages/workshop_access_search.test.js
const {test}=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const template=fs.readFileSync("tools/pages/tpl.html","utf8");
const normalizers=html=>html.slice(html.indexOf("function normalize(value)"),html.indexOf("\nconst entries=P.map"));
const apply=html=>html.slice(html.indexOf("function apply(updateURL="),html.indexOf("\nfunction restoreFilters"));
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
const queries={
  public:["public","public access","open to public","open to the public","workshops open to public","veřejný přístup",
    "otevřeno veřejnosti","otevřená veřejnosti","přístupné veřejnosti","přístup veřejnosti","dílna otevřená veřejnosti"],
  students:["students","student access","for students","pro studenty","studenti","studentům","přístup studentům",
    "přístupná studentům","dílna pro studenty"],
  members:["membership","membership access","access for members","přístup pro členy","členský přístup","přístup na přihlášku"]
};
for(const prefix of ["","en/"]){
  for(const area of ["","brno/","cesko/"]){
    const path=prefix+"dilny/"+area+"index.html";
    test(path+" uses published access categories instead of coincidental address text",()=>{
      const html=fs.readFileSync(path,"utf8");
      assert.equal(normalizers(html),normalizers(template));
      assert.equal(apply(html),apply(template));
      const places=JSON.parse(html.match(/const D=(.*?);\nconst P=/s)[1]).places;
      const match=matcher(html);
      const ids=items=>items.map(p=>p.uid);
      for(const [acc,phrases] of Object.entries(queries)){
        for(const q of phrases){
          for(const tool of ["","3D printing","laser","CNC","pájení","PCB repair"]){
            const query=[tool,q].filter(Boolean).join(" ");
            assert.deepEqual(ids(places.filter(p=>match(p,query))),
              ids(places.filter(p=>p.acc===acc&&(!tool||match(p,tool)))),query);
          }
          for(const category of Object.keys(queries)){
            const unrelated={acc:category,search:"Studentská street public library membership desk 3D printing"};
            assert.equal(match(unrelated,q),category===acc,q+" category "+category);
          }
        }
      }
      for(const q of ["free public access","members only","unrestricted public access","public member access","public students","free for students"]){
        assert.deepEqual(ids(places.filter(p=>match(p,q))),[],q);
      }
      const street=places.find(p=>p.uid===40);
      if(area==="cesko/"){
        assert.ok(street&&street.acc==="members");
        assert.ok(match(street,"Studentská 1"),"address remains searchable");
        assert.ok(!match(street,"for students"),"street is not a student access category");
      }
    });
  }
}
