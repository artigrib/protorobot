// Run from the repository root: node --test tools/pages/workshop_navigation.test.js
const {test}=require("node:test");
const fs=require("node:fs");
const path=require("node:path");
function exercisePage(html,path,Params){
  const check=(condition,message)=>{if(!condition)throw Error(path+": "+message)};
  const listSection=html.match(/<section id="places"[\s\S]*?<\/section>/)[0];
  check(listSection.includes('id="unmapped"'),"address note belongs to list");
  check(html.includes("--badge-ink:black")&&html.includes("color:var(--badge-ink,var(--ink))"),"student badge uses separate dark foreground");
  const label=listSection.match(/data-map-action="([^"]+)"/)[1];
  check(label===(path.startsWith("en/")?"Show on map":"Ukázat na mapě"),"localized map action");
  const script=html.match(/<script>\s*(const D=[\s\S]*?)<\/script>/)[1];
  const places=JSON.parse(script.slice(8,script.indexOf(";\nconst P="))).places;
  let active=null;
  class Element{
    constructor(tag){this.tag=tag;this.children=[];this.handlers={};this.attrs={};this.classes=new Set();this.hidden=false;this.value="";this.dataset={};
      this.classList={toggle:(name,on)=>on?this.classes.add(name):this.classes.delete(name)};
    }
    appendChild(e){this.children.push(e);return e}
    setAttribute(k,v){this.attrs[k]=String(v)}
    getAttribute(k){return this.attrs[k]}
    addEventListener(k,f){(this.handlers[k]??=[]).push(f)}
    fire(k,e={}){for(const f of this.handlers[k]||[])f(e)}
    querySelector(k){this.queries??={};return this.queries[k]??=new Element(k)}
    querySelectorAll(){return this.inputs||[]}
    contains(e){return e===this||this.children.includes(e)||Object.values(this.queries||{}).includes(e)}
    matches(){return false}
    focus(){const old=active;active=this;old?.fire("blur",{relatedTarget:this});this.fire("focus",{relatedTarget:old})}
    scrollIntoView(){this.scrolled=true}
  }
  const ids={},get=id=>ids[id]??=new Element(id);
  const finder=get("finder"),search=get("workshop-search"),list=get("places"),panel=new Element("panel"),results=new Element("results"),city=new Element("city");
  list.dataset.mapAction=label;city.attrs.href="/other/";finder.inputs=["public","members","students"].map(value=>Object.assign(new Element("checkbox"),{value,checked:false}));
  const document={getElementById:get,createElement:t=>new Element(t),createElementNS:(ns,t)=>new Element(t),get activeElement(){return active},
    querySelector:k=>({".results":results,".map-panel":panel,".cities a:not([aria-current])":city}[k])};
  const ctx=new Function("document","location","history","window","requestAnimationFrame","URLSearchParams",script+"\nreturn {entries,pins,apply};")(
    document,{hash:"",pathname:"/",search:""},{replaceState(){}},{addEventListener(){}},fn=>fn(),Params);
  const {entries,pins}=ctx;
  check(entries.length===places.length,"all cards preserved");
  for(const [i,p] of places.entries()){
    const entry=entries[i],buttons=entry.card.querySelector(".links").children;
    if(p.lat==null||p.lon==null){check(buttons.length===0,"no map action for unlocated workshop");continue}
    check(buttons.length===1&&buttons[0].tag==="button"&&buttons[0].type==="button","one real button for each mapped place");
    const button=buttons[0],pin=pins[p.n];
    check(button.textContent===label&&button.attrs["aria-label"]===label+": "+p.name,"unique accessible label");
    button.fire("click");
    check(active===pin&&pin.scrolled&&entry.card.classes.has("on"),"card action focuses and highlights pin");
    pin.fire("keydown",{key:"Enter",preventDefault(){}});
    check(active===entry.card.querySelector("h3")&&entry.card.scrolled,"Enter on pin returns to card");
  }
  const brno=path.includes("/brno/");
  function checkMatches(query,expected,access=[]){
    search.value=query;
    for(const input of finder.inputs)input.checked=access.includes(input.value);
    ctx.apply();
    const actual=places.filter((p,i)=>!entries[i].card.hidden).map(p=>p.n);
    check(JSON.stringify(actual)===JSON.stringify(expected),query+": "+JSON.stringify(actual)+" != "+JSON.stringify(expected));
    for(const [i,p] of places.entries())if(pins[p.n]){
      const visible=expected.includes(p.n);
      check(pins[p.n].attrs["aria-hidden"]===String(!visible)&&pins[p.n].attrs.tabindex===(visible?"0":"-1"),query+": pin "+p.n+" matches list");
    }
  }
  for(const query of ["milling machine","milling","mill","frézka","frézování","frézovat"])
    checkMatches(query,brno?[1]:[4,5]);
  for(const query of ["CNC milling","CNC mill","CNC frézka","CNC frézování"])
    checkMatches(query,brno?[1]:[5]);
  for(const query of ["3D scan","3D scanning","3D scanner","3D skener","3-D skenování","3D skenovat"])
    checkMatches(query,brno?[]:[2]);
  checkMatches("3D tisk",brno?[3]:[2,3],["public"]);
  checkMatches("laser cutting",brno?[]:[2,3],["public"]);
  checkMatches("CNC milling",[],["public"]);
  checkMatches("frézka",brno?[]:[4],["public"]);
  checkMatches("",brno?[1,2,3,4]:[1,2,3,4,5,6,7,8,9]);
  search.value="no-such-workshop-123";ctx.apply();
  check(results.hidden&&panel.hidden&&get("unmapped").hidden,"empty search hides result and note");
  if(!path.includes("/brno/")){
    search.value="maker institute";ctx.apply();
    check(!results.hidden&&panel.hidden&&!get("unmapped").hidden,"unmapped-only search retains visible note");
    check(!get("m9").hidden&&get("m1").hidden,"unmapped card stays available");
  }
  search.value="";ctx.apply();
  check(!results.hidden&&!panel.hidden&&entries.every(e=>!e.card.hidden),"clearing search restores all cards");
}
for(const page of ["dilny/index.html","dilny/brno/index.html","en/dilny/index.html","en/dilny/brno/index.html"]){
  test(page+" search, map/list focus, unlocated workshop and badge contrast",()=>{
    exercisePage(fs.readFileSync(path.join(__dirname,"../..",page),"utf8"),page,URLSearchParams);
  });
}
