// Run from the repository root: node --test tools/pages/grant_navigation.test.js
const {test}=require("node:test");
const assert=require("node:assert/strict");
const {readFileSync}=require("node:fs");
const {resolve}=require("node:path");

function fixture(page,hash=""){
  const html=readFileSync(resolve(__dirname,"../..",page),"utf8");
  const source=html.match(/<script>\s*(const D=[\s\S]*?)<\/script>/)[1];
  const events={},frames=[],writes=[];
  const location={hash,pathname:"/"+page.replace("index.html",""),search:"?ref=test"};
  const state={keep:true};
  const history={state,replaceState(next,title,url){
    assert.equal(next,state);
    writes.push(url);
    location.hash=url.includes("#")?url.slice(url.indexOf("#")):"";
  }};
  let active=null;
  const node=()=>({value:"",hidden:false,events:{},dataset:{},
    addEventListener(type,cb){(this.events[type]??=[]).push(cb);},
    fire(type){for(const cb of this.events[type]||[])cb({preventDefault(){}});},
    getBoundingClientRect(){return {top:100,bottom:0};},
    focus(){this.focused=true;active=this;},
    querySelector(){return null;},
    scrollIntoView(){}
  });
  const nodes=Object.fromEntries(["filters","query","category","availability","list","soon","count","matches","no-results","dates"].map(id=>[id,node()]));
  const {filters:form,query,category,availability}=nodes;
  const reset=node();form.querySelector=()=>reset;
  for(const id of ["category","availability"]){
    nodes[id].options=[...html.match(new RegExp('<select id="'+id+'">([\\s\\S]*?)</select>'))[1].matchAll(/<option value="([^"]+)"/g)].map(([,value])=>({value}));
  }
  category.value="all";availability.value="listed";
  const path=page.startsWith("en/")?"/granty/":"/en/granty/";
  const links=[node(),node()];
  for(const link of links){
    link.href=path;
    link.getAttribute=()=>link.href;
    link.setAttribute=(name,value)=>{assert.equal(name,"href");link.href=value;};
  }
  for(const container of [nodes.list,nodes.soon]){
    let html="";
    container.link=null;container.writes=0;
    container.contains=element=>element===container||!!element&&element===container.link;
    Object.defineProperty(container,"innerHTML",{
      get(){return html;},
      set(value){if(container.contains(active))active=null;html=value;container.writes++;
        container.link=value.includes("<a ")?node():null;}
    });
  }
  const document={getElementById:id=>nodes[id]||null,querySelectorAll:()=>links,get activeElement(){return active;}};
  const window={addEventListener(type,cb){events[type]=cb;}};
  class Clock extends Date{constructor(...args){super(...(args.length?args:["2026-12-21T11:00:00Z"]));}}
  new Function("document","window","location","history","requestAnimationFrame","Date",source)(document,window,location,history,cb=>frames.push(cb),Clock);
  return {query,category,availability,nodes,writes,location,resetButton:reset,get active(){return active;},
    checkLinks(fragment){assert.deepEqual(links.map(link=>link.href),[path+fragment,path+fragment]);},
    input(){form.fire("input");},
    reset(){query.value="";category.value="all";availability.value="listed";form.fire("reset");frames.splice(0).forEach(cb=>cb());},
    navigate(fragment){location.hash=fragment;events.hashchange();},
    restore(){events.pageshow();}
  };
}

for(const page of ["granty/index.html","en/granty/index.html"]){
  test(page+" restores and shares all filters; reset keeps the query string",()=>{
    const initial="#find?q=JLC&category=hw&availability=dated";
    const f=fixture(page,initial);
    assert.deepEqual([f.query.value,f.category.value,f.availability.value],["JLC","hw","dated"]);
    assert.equal(f.nodes.matches.textContent.split(" / ")[0],"1");
    assert.ok(f.nodes.soon.innerHTML.includes("JLC Hardware Accelerator"));
    f.checkLinks(initial);assert.equal(f.writes.length,0);
    f.query.value="pájení & CNC";f.input();
    const edited="#find?q=p%C3%A1jen%C3%AD+%26+CNC&category=hw&availability=dated";
    assert.equal(f.location.hash,edited);f.checkLinks(edited);
    f.input();assert.equal(f.writes.length,1);
    f.query.value="";f.restore();assert.equal(f.query.value,"pájení & CNC");
    f.reset();assert.equal(f.location.hash,"");f.checkLinks("");
    assert.ok(f.writes.at(-1).endsWith("?ref=test"));assert.ok(f.query.focused);
  });
  test(page+" handles unknown values, section anchors and back navigation",()=>{
    const f=fixture(page,"#find?q=JLC&category=unknown&availability=unknown");
    assert.deepEqual([f.category.value,f.availability.value],["all","listed"]);
    f.checkLinks("#find?q=JLC");
    f.navigate("#dates");f.checkLinks("#find?q=JLC");
    f.reset();assert.equal(f.location.hash,"#dates");f.checkLinks("#dates");
    f.navigate("#find?category=hw&availability=closed");f.checkLinks("#find?category=hw&availability=closed");
    assert.deepEqual([f.query.value,f.category.value,f.availability.value],["","hw","closed"]);
    f.navigate("");assert.deepEqual([f.query.value,f.category.value,f.availability.value],["","all","listed"]);f.checkLinks("");
  });
}

for(const page of ["granty/index.html","en/granty/index.html"]){
  test(page+" keeps result focus on unchanged renders and recovers when results disappear",()=>{
    const f=fixture(page,"#find?q=JLC");
    for(const container of [f.nodes.list,f.nodes.soon]){
      const link=container.link, writes=container.writes;
      assert.ok(link);link.focus();
      f.navigate("#dates");f.restore();
      assert.equal(container.writes,writes);
      assert.equal(f.active,link);
      f.navigate("#find?q=nonexistent-programme-123");
      assert.equal(f.active,f.query);
      f.navigate("#find?q=JLC");
    }
    f.resetButton.focus();f.navigate("");
    assert.equal(f.resetButton.hidden,true);
    assert.equal(f.active,f.query);
    f.category.focus();f.navigate("#find?q=JLC");
    assert.equal(f.active,f.category);
  });
}
