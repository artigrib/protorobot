// Run with node --test tools/pages/map_pins.test.js from the repository root.
// Runs the pin-building block of each generated city page against its own card badges.
const test=require("node:test"),assert=require("node:assert"),fs=require("fs"),path=require("path");
const ROOT=path.resolve(__dirname,"../..");
const LABELS={
  cs:{public:"Pro veřejnost",members:"Členové a na přihlášku",students:"Studenti"},
  en:{public:"Open to the public",members:"Members or by application",students:"Students"}
};

function pinsOf(html){
  const data=JSON.parse(html.match(/^const D\s*=\s*(\{.*\});?\s*$/m)[1]);
  const block=html.match(/const pins=\{\};[\s\S]*?pins\[p\.n\]=g;\s*\}\);/)[0];
  const element=(tag,attrs={},parent)=>{
    const e={tag,attrs,children:[],textContent:"",addEventListener(){}};
    if(parent)parent.children.push(e);
    return e;
  };
  const document={getElementById(id){
    const card=html.match(new RegExp(`<article class="card" id="${id}"[\\s\\S]*?</article>`))[0];
    return {querySelector(){return {textContent:card.match(/<span class="access">([^<]+)<\/span>/)[1]}}};
  }};
  const access={public:{},members:{},students:{}};
  const pins=new Function("P","D","ACCESS","X","Y","el","document","focusCard",block+";return pins")
    (data.places,data,access,v=>v,v=>v,element,document,()=>{});
  return {data,pins};
}

for(const [lang,prefix] of [["cs",""],["en","en/"]])for(const city of ["dilny","dilny/brno"]){
  test(`${prefix}${city}: pins name the workshop and its localized access`,()=>{
    const {data,pins}=pinsOf(fs.readFileSync(path.join(ROOT,prefix+city,"index.html"),"utf8"));
    const mapped=data.places.filter(p=>p.lat!=null&&p.lon!=null);
    assert.ok(mapped.length);
    assert.equal(Object.keys(pins).length,mapped.length);
    for(const p of mapped){
      const expected=`${p.n}. ${p.name} · ${LABELS[lang][p.acc]}`;
      assert.equal(pins[p.n].attrs["aria-label"],expected);
      assert.equal(pins[p.n].children[0].tag,"title");
      assert.equal(pins[p.n].children[0].textContent,expected);
    }
  });
}
