// Run from the repository root: node --test tools/pages/workshop_modelling.test.js
const {test}=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");

const template=fs.readFileSync("tools/pages/tpl.html","utf8");
const normalizers=html=>html.slice(html.indexOf("function normalize(value)"),html.indexOf("\nconst entries=P.map"));
for(const prefix of ["","en/"]){
  for(const area of ["","brno/","cesko/"]){
    const path=prefix+"dilny/"+area+"index.html";
    test(path+" finds explicitly documented 3D modelling in both languages",()=>{
      const html=fs.readFileSync(path,"utf8");
      const source=normalizers(html);
      assert.equal(source,normalizers(template),"generated search matches the template");
      const {normalize,fold}=new Function(source+"\nreturn {normalize,fold};")();
      const places=JSON.parse(html.match(/const D=(.*?);\nconst P=/s)[1]).places;
      const matches=(query,access,mode)=>{
        const terms=fold(normalize(query)).split(" ").filter(Boolean);
        return places.filter(p=>{
          const raw=normalize(p.search);
          const keywords=raw+" "+fold(raw);
          return terms.every(t=>keywords.includes(t))&&(!access||p.acc===access)&&(!mode||p.mode===mode);
        }).map(p=>p.uid);
      };
      // The exact equipment phrase, not printing or scanning alone, defines the results.
      const documented=places.filter(p=>/\b3d modelling\b/i.test(p.search));
      for(const query of ["3D modeling","3D modelling","3D modelování","3D modelováním","3D modelovat","3-D modeling","3dmodeling"]){
        for(const access of [null,"public","members","students"]){
          for(const mode of [null,"workshop","course","service"]){
            const expected=documented.filter(p=>(!access||p.acc===access)&&(!mode||p.mode===mode)).map(p=>p.uid);
            assert.deepEqual(matches(query,access,mode),expected,query+" "+access+" "+mode);
          }
        }
      }
      assert.equal(fold(normalize("3D printing")),"3d print");
      assert.equal(fold(normalize("3D scanning")),"3d scan");
      assert.equal(fold(normalize("3D model")),"3d model");
      if(area==="cesko/") assert.ok(documented.length>0,"national catalogue contains positive examples");
    });
  }
}
