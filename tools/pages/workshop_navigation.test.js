// Run from the repository root: node --test tools/pages/workshop_navigation.test.js
const {test}=require("node:test");
const fs=require("node:fs");
const path=require("node:path");
function exercisePage(html,path,Params,extraCity=false){
  const check=(condition,message)=>{if(!condition)throw Error(path+": "+message)};
  const listSection=html.match(/<section id="places"[\s\S]*?<\/section>/)[0];
  check(listSection.includes('id="unmapped"'),"address note belongs to list");
  check(html.includes("--badge-ink:black")&&html.includes("color:var(--badge-ink,var(--ink))"),"student badge uses separate dark foreground");
  const label=listSection.match(/data-map-action="([^"]+)"/)[1];
  check(label===(path.startsWith("en/")?"Show on map":"Ukázat na mapě"),"localized map action");
  const script=html.match(/<script>\s*(const D=[\s\S]*?)<\/script>/)[1];
  // Exact expectations below cover the original venues. Pins added from the
  // national directory (PONK, Líšeň) are checked separately at the end.
  const original=p=>p.n<=(path.includes("/brno/")?4:9);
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
    fire(k,e={}){if(k==="mouseenter")this.hovered=true;if(k==="mouseleave")this.hovered=false;for(const f of this.handlers[k]||[])f(e)}
    dispatchEvent(e){this.fire(e.type,e);return true}
    click(){const e={button:0,defaultPrevented:false,preventDefault(){this.defaultPrevented=true}};this.fire("click",e);return e}
    querySelector(k){this.queries??={};return this.queries[k]??=new Element(k)}
    querySelectorAll(k){return k==='[name="access"]'?this.inputs||[]:[]}
    contains(e){return e===this||[...this.children,...Object.values(this.queries||{})].some(child=>child.contains(e))}
    matches(selector){return selector===":hover"&&!!this.hovered}
    focus(){const old=active;active=this;old?.fire("blur",{relatedTarget:this});this.fire("focus",{relatedTarget:old})}
    scrollIntoView(){this.scrolled=true}
  }
  const ids={},get=id=>ids[id]??=new Element(id);
  // Seed the card badges from the actual localized HTML, as the browser does.
  for(const p of places){
    const card=html.match(new RegExp('<article class="card" id="m'+p.n+'"[\\s\\S]*?<\\/article>'))[0];
    get("m"+p.n).querySelector(".access").textContent=card.match(/<span class="access">([^<]+)<\/span>/)[1];
  }
  const finder=get("finder"),search=get("workshop-search"),list=get("places"),panel=new Element("panel"),results=new Element("results"),city=new Element("city"),currentCity=new Element("currentCity"),skip=new Element("skip");
  const country=new Element("country");country.attrs.href=path.startsWith("en/")?"/en/dilny/cesko/":"/dilny/cesko/";
  const countryPath=country.attrs.href;
  list.dataset.mapAction=label;city.attrs.href="/other/";currentCity.attrs.href="/";finder.inputs=["public","members","students"].map(value=>Object.assign(new Element("checkbox"),{value,checked:false}));
  const document={getElementById:get,createElement:t=>new Element(t),createElementNS:(ns,t)=>new Element(t),get activeElement(){return active},
    querySelectorAll:k=>k===".cities a:not([aria-current])"?(extraCity?[country,city]:[city]):[],
    querySelector:k=>({".skip":skip,".results":results,".map-panel":panel,".cities a:not([aria-current])":extraCity?country:city,".cities a[aria-current]":currentCity}[k])};
  const location={hash:"#find?q=laser&access=public",pathname:"/",search:"?ref=test"};
  const events={},writes=[],state={keep:true};
  const history={state,replaceState(next,title,url){
    check(next===state,"history state preserved");
    writes.push(url);location.hash=url.includes("#")?url.slice(url.indexOf("#")):"";
  }};
  const window={addEventListener(k,f){events[k]=f}};
  const ctx=new Function("document","location","history","window","requestAnimationFrame","URLSearchParams","Event",script+"\nreturn {entries,pins,apply};")(
    document,location,history,window,fn=>fn(),Params,Event);
  check(search.value==="laser"&&finder.inputs[0].checked,"direct filter URL restored");
  check(location.hash==="#find?q=laser&access=public"&&writes.length===0,"initial URL retained");
  check(currentCity.href==="/?ref=test"+location.hash,"current city keeps direct filter URL and query string");
  if(extraCity)check(country.href===countryPath+location.hash&&city.href==="/other/"+location.hash,"all destinations keep direct filter URL");
  // Skipping the header must not replace the filter fragment with #main.
  check(skip.click().defaultPrevented&&active===get("main")&&active.scrolled,"filtered skip link focuses main without discarding filters");
  check(location.hash==="#find?q=laser&access=public"&&writes.length===0,"skip preserves shareable filter URL and history");
  check(html.includes('<main id="main" tabindex="-1">'),"main is a programmatic focus target");
  for(const key of ["ctrlKey","metaKey","shiftKey","altKey"]){
    const modified={button:0,[key]:true,defaultPrevented:false,preventDefault(){this.defaultPrevented=true}};
    skip.fire("click",modified);
    check(!modified.defaultPrevented,"modified skip link stays native: "+key);
  }
  const expectedLaser=path.includes("/brno/")?[]:[2,3];
  check(JSON.stringify(places.filter((p,i)=>original(p)&&!ctx.entries[i].card.hidden).map(p=>p.n))===JSON.stringify(expectedLaser),"direct URL filters map and list");
  search.value="";finder.inputs.forEach(input=>input.checked=false);finder.fire("input");
  check(location.hash===""&&writes.at(-1)==="/?ref=test","clearing filters preserves query string");
  check(city.href==="/other/"&&currentCity.href==="/?ref=test","clearing filters removes both city fragments");
  if(extraCity)check(country.href===countryPath,"clearing filters removes country fragment");
  check(!skip.click().defaultPrevented,"unfiltered skip link keeps native navigation");
  search.value="pájení & CNC";finder.inputs[1].checked=true;finder.fire("input");
  const saved=location.hash;
  check(saved==="#find?q=p%C3%A1jen%C3%AD+%26+CNC&access=members"&&city.href==="/other/"+saved,"current URL and city link agree");
  check(currentCity.href==="/?ref=test"+saved,"current city shares edited filters");
  if(extraCity)check(country.href===countryPath+saved,"country shares edited filters");
  const writeCount=writes.length;
  finder.fire("input");
  check(writes.length===writeCount,"unchanged filter does not rewrite URL");
  search.value="";finder.inputs[1].checked=false;events.pageshow();
  check(search.value==="pájení & CNC"&&finder.inputs[1].checked,"page restoration uses explicit filters");
  location.hash="#h-list";events.hashchange();
  check(search.value==="pájení & CNC"&&location.hash==="#h-list","section link remains usable");
  check(currentCity.href==="/?ref=test"+saved,"current city restores filter fragment after section navigation");
  location.hash="#find?q=3D+tisk&access=students";events.hashchange();
  check(search.value==="3D tisk"&&finder.inputs[2].checked&&!finder.inputs[1].checked,"same-page filter link restores new selection");
  search.value="";finder.inputs[2].checked=false;finder.fire("reset");
  check(location.hash===""&&active===search,"reset clears filter URL and restores focus");
  check(currentCity.href==="/?ref=test"&&city.href==="/other/","reset clears both city links");
  location.hash="#m5";events.hashchange();finder.fire("reset");
  check(location.hash==="#m5","reset does not erase ordinary section anchor");
  // Jumping between search and results must not discard the shareable URL.
  const jump=finder.querySelector(".jump"),edit=list.querySelector(".text-action");
  check(!jump.click().defaultPrevented,"ordinary section links keep native navigation");
  search.value="3D tisk";finder.fire("input");
  const filtered=location.hash, beforeJump=writes.length;
  check(!results.hidden,"filtered jump has results");
  check(jump.click().defaultPrevented&&active===get("h-list")&&active.scrolled,"filtered jump focuses results without changing the hash");
  check(edit.click().defaultPrevented&&active===search&&search.scrolled,"filtered edit focuses search without changing the hash");
  finder.fire("submit",{preventDefault(){}});
  check(active===get("h-list"),"submitting search follows the same focus path");
  check(location.hash===filtered&&writes.length===beforeJump,"both jumps keep filter URL and history");
  for(const key of ["ctrlKey","metaKey","shiftKey","altKey"]){
    const modified={button:0,[key]:true,defaultPrevented:false,preventDefault(){this.defaultPrevented=true}};
    jump.fire("click",modified);
    check(!modified.defaultPrevented,"modified click stays native: "+key);
  }
  search.value="";finder.fire("reset");
  check(location.hash===""&&!edit.click().defaultPrevented,"clearing filters restores native edit link");
  const {entries,pins}=ctx;
  results.children.push(list,panel);
  list.children.push(get("h-list"),...entries.map(entry=>entry.card));
  check(entries.length===places.length,"all cards preserved");
  for(const [i,p] of places.entries()){
    const entry=entries[i],buttons=entry.card.querySelector(".links").children;
    if(p.lat==null||p.lon==null){check(buttons.length===0,"no map action for unlocated workshop");continue}
    check(buttons.length===1&&buttons[0].tag==="button"&&buttons[0].type==="button","one real button for each mapped place");
    const button=buttons[0],pin=pins[p.n];
    const accessLabel=entry.card.querySelector(".access").textContent;
    const expectedPinLabel=`${p.n}. ${p.name} · ${accessLabel}`;
    check(pin.attrs["aria-label"]===expectedPinLabel,"map pin announces localized access category");
    check(pin.children[0].tag==="title"&&pin.children[0].textContent===expectedPinLabel,"native map tooltip names workshop and access");
    check(button.textContent===label&&button.attrs["aria-label"]===label+": "+p.name,"unique accessible label");
    button.fire("click");
    check(active===pin&&pin.scrolled&&entry.card.classes.has("on"),"card action focuses and highlights pin");
    pin.fire("keydown",{key:"Enter",preventDefault(){}});
    check(active===entry.card.querySelector("h3")&&entry.card.scrolled,"Enter on pin returns to card");
  }
  // Pointer and keyboard interactions must highlight the same card and pin.
  const pair=entries.find(entry=>entry.pin);
  const outsideHover=get("outside-hover");
  outsideHover.focus();
  // The DOM substitute does not bubble focusout from the preceding card loop.
  pair.card.fire("focusout",{relatedTarget:outsideHover});
  const highlighted=on=>pair.card.classes.has("on")===on&&pair.pin.classes.has("on")===on;
  check(highlighted(false),"pair starts unhighlighted");
  pair.pin.fire("mouseenter");
  check(highlighted(true),"hovering a map pin highlights its card and pin");
  pair.pin.fire("mouseleave");
  check(highlighted(false),"leaving an unfocused pin clears both highlights");
  pair.card.fire("mouseenter");
  check(highlighted(true),"hovering a card highlights its pin");
  pair.pin.focus();
  pair.card.fire("mouseleave");
  check(highlighted(true),"leaving card preserves focused pin highlight");
  pair.pin.fire("mouseenter");
  outsideHover.focus();
  check(highlighted(true),"blur preserves hovered pin highlight");
  pair.pin.fire("mouseleave");
  check(highlighted(false),"leaving blurred pin clears highlight");
  pair.card.fire("mouseenter");
  pair.card.fire("focusin");
  pair.card.fire("focusout",{relatedTarget:outsideHover});
  check(highlighted(true),"focusout preserves hovered card highlight");
  pair.card.fire("mouseleave");
  check(highlighted(false),"leaving unfocused card clears both highlights");
  const brno=path.includes("/brno/");
  function checkMatches(query,expected,access=[]){
    search.value=query;
    for(const input of finder.inputs)input.checked=access.includes(input.value);
    ctx.apply();
    const actual=places.filter((p,i)=>original(p)&&!entries[i].card.hidden).map(p=>p.n);
    check(JSON.stringify(actual)===JSON.stringify(expected),query+": "+JSON.stringify(actual)+" != "+JSON.stringify(expected));
    for(const [i,p] of places.entries())if(pins[p.n]){
      const visible=original(p)?expected.includes(p.n):!entries[i].card.hidden;
      check(pins[p.n].attrs["aria-hidden"]===String(!visible)&&pins[p.n].attrs.tabindex===(visible?"0":"-1"),query+": pin "+p.n+" matches list");
    }
  }
  // A natural conjunction must not require unrelated text in the workshop index.
  for(const query of ["laser and CNC","CNC AND laser","laser & CNC","laser a CNC","laser CNC"])
    checkMatches(query,brno?[1]:[3,5]);
  for(const query of ["3D printing and laser","3D tisk a laser","3D printing & laser"])
    checkMatches(query,brno?[1]:[2,3,5]);
  for(const query of ["CNC and oscilloscope","CNC a osciloskop","CNC & oscilloscope"])
    checkMatches(query,brno?[2]:[3]);
  checkMatches("laser and CNC",brno?[]:[3],["public"]);
  checkMatches("laser and CNC",brno?[1]:[5],["members"]);
  checkMatches("CNC and oscilloscope",[],["students"]);
  checkMatches("laser and CNC and oscilloscope",brno?[]:[3]);
  checkMatches("wood and metal shop",brno?[]:[2]);
  // Lab names are compounds, not unrelated occurrences of a brand and "lab".
  for(const query of ["HWLab","HW Lab","HW-Lab"])
    checkMatches(query,brno?[]:[3,8]);
  for(const query of ["PrusaLab","Prusa Lab","Prusa-Lab"])
    checkMatches(query,brno?[]:[5]);
  for(const query of ["FabLab","Fab Lab","Fab-Lab"])
    checkMatches(query,brno?[1,4]:[]);
  for(const query of ["strojLAB","stroj lab","stroj-lab"])
    checkMatches(query,brno?[4]:[]);
  checkMatches("HW Lab",brno?[]:[3],["public"]);
  checkMatches("HWLab",brno?[]:[8],["students"]);
  checkMatches("Prusa Lab laser",brno?[]:[5]);
  checkMatches("Fab Lab CNC",brno?[1]:[]);
  checkMatches("Prusa",brno?[3]:[2,3,5]);
  for(const query of ["milling machine","milling","mill","frézka","frézování","frézovat"])
    checkMatches(query,brno?[1]:[4,5]);
  for(const query of ["CNC milling","CNC mill","CNC frézka","CNC frézování"])
    checkMatches(query,brno?[1]:[5]);
  // Common machine names and Czech inflections must not turn generic CNC into milling.
  for(const query of ["milling machines","fréza","frézy","frézou","frézovací stroj","frézovací stroje"]){
    checkMatches(query,brno?[1]:[4,5]);
    checkMatches(query,brno?[]:[4],["public"]);
    checkMatches(query,brno?[1]:[5],["members"]);
    checkMatches(query,[],["students"]);
  }
  for(const query of ["CNC milling machines","CNC fréza","CNC frézy","CNC frézovací stroj"]){
    checkMatches(query,brno?[1]:[5]);
    checkMatches(query,[],["public"]);
  }
  for(const query of ["CNC machining","CNC obrábění","cnc obrabeni","CNC-machining"]){
    checkMatches(query,brno?[1,2]:[5]);
    checkMatches(query,brno?[1,2]:[5],["members"]);
    checkMatches(query,[],["public"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("CNC machining laser",brno?[1]:[5]);
  checkMatches("CNC machining embroidery",[]);
  checkMatches("CNC embroidery",brno?[]:[3]);
  checkMatches("fréza osciloskop",[]);
  checkMatches("CNC fréza laser",brno?[1]:[5]);
  for(const query of ["3D scan","3D scanning","3D scanner","3D skener","3-D skenování","3D skenovat"])
    checkMatches(query,brno?[]:[2]);
  checkMatches("3D tisk",brno?[3]:[2,3],["public"]);

  // Czech declension of printing must keep documented equipment discoverable.
  for(const query of ["3D tiskem","3D tisku","3D tisky","3D tiskům","3D tiscích"]){
    checkMatches(query,brno?[1,2,3,4]:[1,2,3,5,6]);
    checkMatches(query,brno?[3]:[2,3],["public"]);
    checkMatches(query,brno?[1,2]:[1,5,6],["members"]);
    checkMatches(query,brno?[4]:[],["students"]);
  }
  checkMatches("3D tiskem laser",brno?[1]:[2,3,5]);
  checkMatches("3D tiskem skener",brno?[]:[2]);


  // Czech task word order and inflections must not hide documented laser cutters.
  for(const query of ["laserem řezat","laserem rezat","laserovou řezačku","laserovou řezačkou","laserových řezaček"]){
    checkMatches(query,brno?[1]:[2,3,5]);
    checkMatches(query,brno?[]:[2,3],["public"]);
    checkMatches(query,brno?[1]:[5],["members"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("laserovou řezačkou CNC",brno?[1]:[3,5]);
  checkMatches("laserem řezat pájení",brno?[]:[3]);
  checkMatches("laserové gravírování",[]);
  for(const query of ["laser cutter","laser cutters","laser cutting machine","laser cutting machines","laserová řezačka","laserové řezačky","laserové řezání","řezat laserem","laser cutting","laser cut","laser řezání","cut with a laser","cutting with a laser","cut using a laser","řezat pomocí laseru","řezání pomocí laseru"]){
    checkMatches(query,brno?[1]:[2,3,5]);
    checkMatches(query,brno?[]:[2,3],["public"]);
  }
  for(const query of ["PCB","DPS","printed circuit board","printed circuit boards","plošný spoj","plošné spoje","plošných spojů"])
    checkMatches(query,brno?[]:[1,5,7,8]);
  for(const query of ["PCB making","printed circuit board making","výroba DPS","výroba plošných spojů","výroba plošného spoje"])
    checkMatches(query,brno?[]:[1,5]);
  // Fabrication is distinct from a PCB saw or etching station.
  for(const query of ["PCB fabrication","PCB manufacturing","PCB production","fabricate PCBs","manufacturing printed circuit boards","vyrobit DPS","výrobu plošných spojů","výroba desek plošných spojů","výrobu desky plošných spojů","production of printed circuit boards","fabrication of PCBs","manufacturing of printed circuit boards"]){
    checkMatches(query,brno?[]:[1,5]);
    checkMatches(query,brno?[]:[1,5],["members"]);
    checkMatches(query,[],["students"]);
    checkMatches(query,[],["public"]);
  }
  checkMatches("PCB fabrication CNC",brno?[]:[5]);
  // Etching is a distinct documented process, not generic PCB fabrication or sawing.
  for(const query of ["PCB etching","etch PCBs","etching of printed circuit boards",
    "leptání DPS","leptat DPS","leptáním DPS","leptání plošných spojů","leptání desek plošných spojů","leptat desky plošných spojů"]){
    checkMatches(query,brno?[]:[8]);
    checkMatches(query,brno?[]:[8],["students"]);
    checkMatches(query,[],["public"]);
    checkMatches(query,[],["members"]);
  }
  checkMatches("PCB etching logic analyzer",brno?[]:[8]);
  checkMatches("leptat DPS mikropájení",brno?[]:[8]);
  checkMatches("PCB etching laser",[]);
  checkMatches("PCB etching PCB saw",[]);
  checkMatches("PCB fabrication PCB etching",[]);
  checkMatches("PCB saw",brno?[]:[7]);
  checkMatches("plošné spoje",[],["public"]);
  checkMatches("printed circuit boards",brno?[]:[1,5],["members"]);
  checkMatches("DPS",brno?[]:[7,8],["students"]);
  // Vacuum casting task synonyms refer only to the explicitly documented process.
  for(const query of ["vacuum casting","vacuum cast","cast under vacuum","casting under vacuum",
    "vakuové lití","vakuové odlévání","vakuového odlévání","vakuovým litím","vakuově odlévat","vakuově odlít"]){
    checkMatches(query,brno?[]:[5]);
    checkMatches(query,brno?[]:[5],["members"]);
    checkMatches(query,[],["public"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("vakuové odlévání CNC",brno?[]:[5]);
  checkMatches("vacuum casting laser",brno?[]:[5]);
  checkMatches("vacuum casting oscilloscope",[]);
  checkMatches("vacuum forming",[]);
  checkMatches("resin casting",[]);
  // Fine-pitch soldering is more specific than general soldering.
  for(const query of ["mikropájení","mikropájet","micro soldering","micro-soldering","microsoldering","micro solder"]){
    checkMatches(query,brno?[2]:[8]);
    checkMatches(query,[],["public"]);
    checkMatches(query,brno?[2]:[],["members"]);
    checkMatches(query,brno?[]:[8],["students"]);
  }
  for(const query of ["pájení","pájet","soldering","solder"])
    checkMatches(query,brno?[2,4]:[3,4,7,8]);
  // Search for the explicitly listed station, including common Czech inflections.
  for(const query of ["solder station","solder stations","soldering station","soldering stations",
    "pájecí stanice","pájecí stanici","pájecí stanicí","pájecích stanicích"]){
    checkMatches(query,brno?[]:[7]);
    checkMatches(query,brno?[]:[7],["students"]);
    checkMatches(query,[],["public"]);
    checkMatches(query,[],["members"]);
  }
  checkMatches("pájecí stanici PCB",brno?[]:[7]);
  checkMatches("soldering station CNC",[]);
  // Find the explicitly listed electronics lab, not any makerspace with electronics or a lab in its name.
  for(const query of ["electronics lab","electronic lab","electronics laboratory","electro lab","electrolab",
    "elektrolab","elektronická laboratoř","laboratoř elektroniky"]){
    checkMatches(query,brno?[2]:[]);
    checkMatches(query,brno?[2]:[],["members"]);
    checkMatches(query,[],["public"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("electronics lab oscilloscope",brno?[2]:[]);
  checkMatches("electronics lab laser",[]);
  checkMatches("electronics lab soldering",brno?[2]:[]);
  // Search for ultrasonic cleaning by task or by the documented machine.
  for(const query of ["ultrasonic cleaner","ultrasonic cleaners","ultrasonic cleaning","ultrasonic bath","ultrasonic baths",
    "ultrazvuková čistička","ultrazvukové čističky","ultrazvukovou čističku","ultrazvukové čištění","ultrazvuková lázeň"]){
    checkMatches(query,brno?[]:[7]);
    checkMatches(query,brno?[]:[7],["students"]);
    checkMatches(query,[],["public"]);
    checkMatches(query,[],["members"]);
  }
  checkMatches("PCB ultrasonic cleaning",brno?[]:[7]);
  checkMatches("ultrazvukové čištění pájení",brno?[]:[7]);
  checkMatches("ultrasonic cleaning laser",[]);
  checkMatches("ultrasonic welding",[]);
  // Electronic test equipment: inflection and US/UK spelling must not hide a lab.
  for(const query of ["oscilloscope","oscilloscopes","osciloskop","osciloskopy","osciloskopu"]){
    checkMatches(query,brno?[2]:[3,8]);
    checkMatches(query,brno?[]:[3],["public"]);
    checkMatches(query,brno?[2]:[],["members"]);
    checkMatches(query,brno?[]:[8],["students"]);
  }
  for(const query of ["logic analyzer","logic analyzers","logic analyser","logic analysers","logický analyzátor","logické analyzátory","logických analyzátorů"]){
    checkMatches(query,brno?[]:[8]);
    checkMatches(query,[],["public"]);
    checkMatches(query,brno?[]:[8],["students"]);
  }
  checkMatches("oscilloscope logic analyzer",brno?[]:[8]);
  checkMatches("spectrum analyzer",[]);
  // Short XR acronyms must not match fragments of unrelated words (e.g. vrtačky).
  for(const query of ["VR","virtual reality","virtuální realita","virtuální reality"]){
    checkMatches(query,brno?[3]:[]);
    checkMatches(query,brno?[3]:[],["public"]);
    checkMatches(query,[],["members"]);
  }
  for(const query of ["AR","augmented reality","rozšířená realita","rozšířené reality"])
    checkMatches(query,[]);
  checkMatches("VR 3D printing",brno?[3]:[]);
  checkMatches("vrtačky",brno?[]:[4]);
  checkMatches("drills",brno?[]:[4]);
  // Vehicle tasks locate documented workshop equipment, not unrelated generic labs.
  for(const query of ["bike shop","bike repair","bicycle repair","bicycle workshop","repair a bicycle",
    "cyklodílna","cyklodílny","oprava kola","opravy kol","opravit jízdní kolo","servis kol"])
    checkMatches(query,brno?[2]:[]);
  for(const query of ["car workshop","automotive workshop","car repair","repair a car","autodílna",
    "oprava auta","opravy aut","opravit auto","car lift","vehicle lift","automobilový zvedák","zvedák na auta"])
    checkMatches(query,brno?[2]:[]);
  checkMatches("bike repair CNC",brno?[2]:[]);
  checkMatches("bike repair",brno?[2]:[],["members"]);
  checkMatches("bike repair",[],["public"]);
  checkMatches("car lift",[],["students"]);
  checkMatches("car lift laser",[]);
  checkMatches("motorcycle repair",[]);
  checkMatches("motorbike repair",[]);
  checkMatches("bike lift",[]);
  checkMatches("bicycle lift",[]);
  checkMatches("zvedák na kola",[]);
  checkMatches("car paint booth",[]);
  // Search for common machining tasks as well as the documented tool names.
  for(const query of ["drill","drills","drilling","vrtačka","vrtačky","vrtačku","vrtání","vrtat",
    "grinder","grinders","grinding","grind","bruska","brusky","brusku","broušení","brousit"]){
    checkMatches(query,brno?[]:[4]);
    checkMatches(query,brno?[]:[4],["public"]);
    checkMatches(query,[],["members"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("drilling grinding",brno?[]:[4]);
  checkMatches("vrtání broušení",brno?[]:[4]);
  for(const query of ["drill press","drill presses","stojanová vrtačka","sloupová vrtačka","angle grinder"])
    checkMatches(query,[]);
  // Generic sawing covers the documented saws; a PCB saw stays a specific tool.
  for(const query of ["saw","saws","sawing","pila","pily","pilu","pilou","řezat pilou","řezání pilou"]){
    checkMatches(query,brno?[]:[4,7]);
    checkMatches(query,brno?[]:[4],["public"]);
    checkMatches(query,brno?[]:[7],["students"]);
    checkMatches(query,[],["members"]);
  }
  checkMatches("PCB saw",brno?[]:[7]);
  checkMatches("pila na DPS",brno?[]:[7]);
  checkMatches("saw milling",brno?[]:[4]);
  checkMatches("band saw",[]);
  checkMatches("laser sawing",[]);
  checkMatches("compressor",brno?[]:[4]);
  checkMatches("kompresor",brno?[]:[4]);
  // Hot-air soldering is explicitly listed at HW Lab Praha and base48, not every soldering bench.
  for(const query of ["hot air soldering","hot-air soldering","soldering with hot air","solder with hot air","soldering using hot air","solder using hot air","pájení pomocí horkého vzduchu","pájet pomocí horkého vzduchu","horkovzdušné pájení","pájení horkým vzduchem","pájet horkým vzduchem","horký vzduch"]){
    checkMatches(query,brno?[2]:[3]);
    checkMatches(query,brno?[]:[3],["public"]);
    checkMatches(query,[],["students"]);
    checkMatches(query,brno?[2]:[],["members"]);
  }
  checkMatches("horkovzdušné pájení CNC",brno?[2]:[3]);
  checkMatches("hot air soldering PCB saw",[]);
  checkMatches("hot air welding",[]);
  // Explicit wood/metal shops, not unrelated tools or historical descriptions.
  for(const query of ["woodworking","woodshop","wood shop","dřevodílna","práce se dřevem","obrábění dřeva"]){
    checkMatches(query,brno?[2]:[2]);
    checkMatches(query,brno?[]:[2],["public"]);
    checkMatches(query,brno?[2]:[],["members"]);
  }
  for(const query of ["metalworking","metal shop","metalshop","kovodílna","práce s kovem","obrábění kovu","wood and metal shop","dílna dřevo a kov"]){
    checkMatches(query,brno?[]:[2]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("woodworking CNC",brno?[2]:[]);
  checkMatches("metalworking CNC",[]);
  // Named welding methods must find NTK, without claiming methods at base48.
  for(const query of ["MIG","MAG","MIG/MAG","TIG","MMA","MicroTIG","mikroTIG","stud welding","svorníkové svařování"]){
    checkMatches(query,brno?[]:[2]);
    checkMatches(query,brno?[]:[2],["public"]);
    checkMatches(query,[],["members"]);
  }
  for(const query of ["welding","svařování","svařovat","weld","svařováním","sváření","svářením","svářet"]){
    checkMatches(query,brno?[2]:[2]);
    checkMatches(query,brno?[]:[2],["public"]);
    checkMatches(query,brno?[2]:[],["members"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("svářet TIG",brno?[]:[2]);
  checkMatches("sváření CNC",brno?[2]:[]);
  checkMatches("svářením laser",brno?[]:[2]);
  checkMatches("sváření osciloskop",brno?[2]:[]);
  checkMatches("sváření pájení",brno?[2]:[]);
  if(!brno){
    const card=html.match(/<article class="card" id="m2"[\s\S]*?<\/article>/)[0];
    check(card.includes(path.startsWith("en/")?"on request":"na vyžádání"),"welding availability is explicit");
    check(card.includes(path.startsWith("en/")?"separate fees":"vlastní ceník"),"welding fee is explicit");
  }
  // Find the documented embroidery machine by its task in either language.
  for(const query of ["embroidery","embroidery machine","embroidery machines","embroider","embroidering",
    "výšivka","výšivky","vyšívání","vyšívat","vyšívací stroj","vyšívací stroje"]){
    checkMatches(query,brno?[]:[3]);
    checkMatches(query,brno?[]:[3],["public"]);
    checkMatches(query,[],["members"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("CNC embroidery machine",brno?[]:[3]);
  checkMatches("CNC vyšívání",brno?[]:[3]);
  checkMatches("embroidery laser",brno?[]:[3]);
  checkMatches("embroidery milling",[]);
  checkMatches("sewing machine",[]);
  // Find the cutting plotter by the machine or the task, in either language.
  for(const query of ["vinyl cutter","vinyl cutters","vinyl cutting","vinyl cutting machine","cutting plotter","cutting plotters","plotter","řezací plotr","řezací plotry","plotru"]){
    checkMatches(query,brno?[1]:[]);
    checkMatches(query,[],["public"]);
    checkMatches(query,brno?[1]:[],["members"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("vinyl cutting CNC",brno?[1]:[]);
  checkMatches("vinyl cutting oscilloscope",[]);
  checkMatches("vinyl cutter",brno?[1]:[]);
  checkMatches("laser cutter",[],["students"]);
  checkMatches("CNC milling",[],["public"]);
  checkMatches("frézka",brno?[]:[4],["public"]);
  // University names are bilingual; VUT must never match the substring in ČVUT.
  for(const query of ["VUT","BUT","Brno University of Technology","Vysoké učení technické v Brně"]){
    checkMatches(query,brno?[4]:[]);
    checkMatches(query,brno?[4]:[],["students"]);
    checkMatches(query,[],["public"]);
  }
  for(const query of ["ČVUT","CVUT","CTU","Czech Technical University in Prague","České vysoké učení technické v Praze"]){
    checkMatches(query,brno?[]:[7,8]);
    checkMatches(query,brno?[]:[7,8],["students"]);
    checkMatches(query,[],["public"]);
  }
  checkMatches("CTU oscilloscope",brno?[]:[8]);
  checkMatches("BUT soldering",brno?[4]:[]);
  checkMatches("VUT CNC",[]);
  checkMatches("CTU laser",[]);
  // City names are searchable even when a card only lists its neighbourhood.
  const cityNames=brno?["Brno","Brně","Brna"]:["Praha","Prague","Praze","Prahy"];
  for(const name of cityNames){
    checkMatches(name,brno?[1,2,3,4]:[1,2,3,4,5,6,7,8,9]);
    checkMatches(name+" laser",brno?[1]:[2,3,5]);
    checkMatches("3D printing "+name,brno?[1,2,3,4]:[1,2,3,5,6]);
    checkMatches(name,brno?[3]:[2,3,4,9],["public"]);
  }
  checkMatches(brno?"Prague":"Brno",[]);
  checkMatches(brno?"Praha 6":"Brno CNC",[]);
  // Explicit numbered area labels must match as a unit in either language.
  for(const name of ["Praha","Praze","Prahy","Prague"]){
    for(const [district,expected] of [[1,[4]],[3,[1]],[4,[3]],[6,[2,7,8]],[7,[5]],[10,[]]]){
      checkMatches(name+" "+district,brno?[]:expected);
      checkMatches(name+"-"+district,brno?[]:expected);
    }
    checkMatches(name+" 6 laser",brno?[]:[2]);
    checkMatches(name+" 6",brno?[]:[2],["public"]);
    checkMatches(name+" 6",brno?[]:[7,8],["students"]);
    checkMatches(name+" 6",[],["members"]);
    checkMatches(name+" 1 laser",[]);
  }
  checkMatches("Žižkov",brno?[]:[6]);
  checkMatches("Dejvice",brno?[]:[9]);
  checkMatches("Královo Pole",brno?[1,2,4]:[]);
  // Full library names and the workshop's English name are searchable, without indexing descriptive prose.
  for(const query of ["Národní technická knihovna","Narodni technicka knihovna","National Library of Technology","Czech National Library of Technology","Polytechnic Workshop"]){
    checkMatches(query,brno?[]:[2]);
    checkMatches(query,brno?[]:[2],["public"]);
    checkMatches(query,[],["members"]);
  }
  for(const query of ["Knihovna Jiřího Mahena","Knihovny Jiřího Mahena","Jiri Mahen Library","Jiří Mahen Library"]){
    checkMatches(query,brno?[3]:[]);
    checkMatches(query,brno?[3]:[],["public"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("Národní technická knihovna laser",brno?[]:[2]);
  checkMatches("National Library of Technology CNC",[]);
  checkMatches("Jiří Mahen Library 3D printing",brno?[3]:[]);
  checkMatches("Knihovna Jiřího Mahena laser",[]);
  // Czech declensions and explicit task phrases match the existing electronics labels.
  for(const query of ["electronics","elektronika","elektroniku","elektroniky","elektronice","elektronikou",
    "work with electronics","working with electronics","práce s elektronikou","pracovat s elektronikou"]){
    checkMatches(query,brno?[1]:[1,2,6]);
    checkMatches(query,brno?[]:[2],["public"]);
    checkMatches(query,brno?[1]:[1,6],["members"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("elektroniku laser",brno?[1]:[2]);
  checkMatches("work with electronics laser",brno?[1]:[2]);
  checkMatches("elektroniku CNC",brno?[1]:[]);
  checkMatches("electronics lab",brno?[2]:[]);
  checkMatches("electronics lab laser",[]);
  // Find library workshops by venue type in either language, without inferring tools.
  for(const query of ["library","libraries","knihovna","knihovny","knihovně",
    "library workshop","library workshops","library makerspace","library makerspaces",
    "workshop in a library","knihovní dílna","dílna v knihovně","makerspace v knihovně"]){
    checkMatches(query,brno?[3]:[2]);
    checkMatches(query,brno?[3]:[2],["public"]);
    checkMatches(query,[],["members"]);
    checkMatches(query,[],["students"]);
  }
  checkMatches("library workshop 3D printing",brno?[3]:[2]);
  checkMatches("knihovna laser",brno?[]:[2]);
  checkMatches("library makerspace VR",brno?[3]:[]);
  checkMatches("library workshop CNC",[]);
  // Manufacturing/material abbreviations are complete tokens, not parts of brands.
  for(const query of ["ABS","abs","ABS 3D tisk","PLA","PETG","FDM","SLA","MSLA","SLS","CAD","CAM","TPU","ASA"])checkMatches(query,[]);
  // Short electronics acronyms must not match names, ordinary words or PCB labels.
  for(const query of ["AI","ai","PC","pc","IR","ir","3D printing AI","PC soldering","IR laser"]){
    checkMatches(query,[]);
    for(const access of ["public","members","students"])checkMatches(query,[],[access]);
  }
  // An explicitly indexed acronym must remain discoverable if equipment data changes.
  const firstEntry=entries[0], originalKeywords=firstEntry.keywords;
  firstEntry.keywords+=" ai pc ir";
  try{
    for(const query of ["AI","PC","IR","ai pc ir"]){
      checkMatches(query,[places[0].n]);
      checkMatches(query,[places[0].n],[firstEntry.access]);
    }
  }finally{firstEntry.keywords=originalKeywords}
  checkMatches("AI",[]);
  checkMatches("FPGA",brno?[]:[8]);
  checkMatches("IoT",brno?[1]:[]);
  for(const query of ["Internet of Things","internet-of-things","internet věcí","internetu věcí","internetem věcí"]){
    checkMatches(query,brno?[1]:[]);
    checkMatches(query,brno?[1]:[],["members"]);
    checkMatches(query,[],["public"]);
    checkMatches(query,[],["students"]);
    checkMatches(query+" laser",brno?[1]:[]);
    checkMatches(query+" VR",[]);
  }
  checkMatches("internet",[]);
  // A prototyping centre and a workshop listing prototyping both match the task.
  for(const query of ["prototyping","prototypování","prototypováním","prototypovat"]){
    checkMatches(query,brno?[4]:[5]);
    checkMatches(query,brno?[]:[5],["members"]);
    checkMatches(query,brno?[4]:[],["students"]);
    checkMatches(query,[],["public"]);
    checkMatches(query+" 3D tisk",brno?[4]:[5]);
    checkMatches(query+" laser",brno?[]:[5]);
    checkMatches(query+" VR",[]);
  }
  // The generic task must not turn a university lab into a prototyping centre.
  checkMatches("prototyping centre",brno?[]:[5]);
  checkMatches("prototypové centrum",brno?[]:[5]);

  checkMatches("library workshop embroidery",[]);
  // Access phrases describe the published access category, not price or unrestricted entry.
  for(const query of ["public access","access for the public","access for public","veřejný přístup","přístup pro veřejnost"]){
    checkMatches(query,brno?[3]:[2,3,4,9]);
    checkMatches(query,brno?[3]:[2,3,4,9],["public"]);
    checkMatches(query,[],["members"]);
  }
  for(const query of ["student access","access for students","for students","pro studenty","přístup pro studenty","studentský přístup"]){
    checkMatches(query,brno?[4]:[7,8]);
    checkMatches(query,brno?[4]:[7,8],["students"]);
    checkMatches(query,[],["public"]);
  }
  // Membership/application is a category, not a promise of exclusive or free access.
  for(const query of ["member access","members access","membership access","access for members","access by membership","access by application","přístup pro členy","členský přístup","přístup na přihlášku"]){
    checkMatches(query,brno?[1,2]:[1,5,6]);
    checkMatches(query,brno?[1,2]:[1,5,6],["members"]);
    checkMatches(query,[],["public"]);
    checkMatches(query,[],["students"]);
  }
  // Generic workshop words must not exclude public makerspaces or other venue types.
  for(const query of ["public workshop","public workshops","workshops open to the public",
    "workshop for the public","veřejná dílna","veřejné dílny","veřejnou dílnu","dílny pro veřejnost"]){
    checkMatches(query,brno?[3]:[2,3,4,9]);
    checkMatches(query,brno?[3]:[2,3,4,9],["public"]);
    checkMatches(query,[],["members"]);
  }
  for(const query of ["laser public workshop","laser in public workshops","laser ve veřejné dílně"]){
    checkMatches(query,brno?[]:[2,3]);
  }
  checkMatches("3D printing public workshops",brno?[3]:[2,3]);
  checkMatches("free public workshops",[]);
  checkMatches("public library workshop",brno?[3]:[2]);
  // Explicit workshop access queries are not a filter on the venue type.
  for(const query of ["workshop for students","workshops for students","dílna pro studenty","dílny pro studenty"]){
    checkMatches(query,brno?[4]:[7,8]);
    checkMatches(query,brno?[4]:[7,8],["students"]);
    checkMatches(query,[],["public"]);
    checkMatches(query+" pájení",brno?[4]:[7,8]);
    checkMatches("free "+query,[]);
  }
  for(const query of ["workshop for members","workshops for members","dílna pro členy","dílny pro členy"]){
    checkMatches(query,brno?[1,2]:[1,5,6]);
    checkMatches(query,brno?[1,2]:[1,5,6],["members"]);
    checkMatches(query,[],["students"]);
    checkMatches(query+" laser",brno?[1]:[5]);
    checkMatches("free "+query,[]);
  }
  checkMatches("library workshop for students",[]);
  checkMatches("library workshop for members",[]);
  // Short access phrases in equipment searches must behave like explicit access categories.
  for(const query of ["laser for the public","laser for public","laser pro veřejnost"]){
    checkMatches(query,brno?[]:[2,3]);
    checkMatches(query,brno?[]:[2,3],["public"]);
    checkMatches(query,[],["members"]);
  }
  for(const query of ["laser for members","laser pro členy"]){
    checkMatches(query,brno?[1]:[5]);
    checkMatches(query,brno?[1]:[5],["members"]);
    checkMatches(query,[],["public"]);
  }
  for(const query of ["CNC for members","CNC pro členy"])
    checkMatches(query,brno?[1,2]:[5]);
  checkMatches("free for members",[]);
  checkMatches("free for the public",[]);
  checkMatches("member access CNC",brno?[1,2]:[5]);
  checkMatches("přístup pro členy laser",brno?[1]:[5]);
  checkMatches("members only",[]);
  checkMatches("free member access",[]);
  checkMatches("public member access",[]);
  checkMatches("public access laser",brno?[]:[2,3]);
  checkMatches("přístup pro studenty pájení",brno?[4]:[7,8]);
  checkMatches("free public access",[]);
  checkMatches("unrestricted public access",[]);
  // Search by the access labels as well as by equipment, in either language.
  for(const query of ["public","veřejnost","pro veřejnost","open to the public"])
    checkMatches(query,brno?[3]:[2,3,4,9]);
  for(const query of ["students","studenti"])
    checkMatches(query,brno?[4]:[7,8]);
  for(const query of ["membership","členství","members or by application","členové a na přihlášku"])
    checkMatches(query,brno?[1,2]:[1,5,6]);
  checkMatches("public 3D printing",brno?[3]:[2,3]);
  checkMatches("veřejnost laser",brno?[]:[2,3]);
  checkMatches("membership CNC",brno?[1,2]:[5]);
  checkMatches("studenti osciloskop",brno?[]:[8]);
  checkMatches("public",[],["members"]);
  checkMatches("students",[],["public"]);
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

  // A filter URL can be restored while focus is inside the current results.
  function restoreFromLink(query,access=[]){
    const params=new Params();
    if(query)params.set("q",query);
    for(const value of access)params.append("access",value);
    location.hash="#find?"+params;
    events.hashchange();
  }
  entries[0].card.querySelector("h3").focus();
  restoreFromLink("no-such-workshop-123");
  check(active===search,"hiding focused card restores focus to search");
  restoreFromLink("");
  entries[0].pin.focus();
  restoreFromLink("3D tisk",["public"]);
  check(active===search,"hiding focused pin restores focus even with other results");
  const visible=entries.find(entry=>!entry.card.hidden&&entry.pin);
  visible.pin.focus();
  restoreFromLink("3D tisk",["public","students"]);
  check(active===visible.pin,"visible pin keeps keyboard focus");
  get("h-list").focus();
  restoreFromLink("no-such-workshop-123");
  check(active===search,"hiding all results restores focus from list heading");
  restoreFromLink("");
  jump.focus();
  restoreFromLink("no-such-workshop-123");
  check(active===search,"hiding jump action restores focus");
  finder.querySelector('[type="reset"]').focus();
  restoreFromLink("");
  check(active===search,"hiding reset action restores focus");
  const outside=get("outside");
  outside.focus();
  restoreFromLink("no-such-workshop-123");
  check(active===outside,"filter restoration never steals unrelated focus");

  // When access alone excludes all matches, recover without losing equipment or city context.
  const clearAccess=get("clear-access");
  check(html.includes('id="clear-access" type="button" hidden>'+ (path.startsWith("en/")?"Clear access filter only":"Zrušit jen filtr přístupu")+'</button>'),"localized recovery action");
  checkMatches("laser",[],["students"]);
  check(!clearAccess.hidden,"access-only empty state offers targeted recovery");
  finder.fire("input");
  clearAccess.focus();
  clearAccess.click();
  check(search.value==="laser"&&finder.inputs.every(input=>!input.checked),"recovery preserves equipment and clears only access");
  check(active===search&&clearAccess.hidden,"recovery returns focus and hides action");
  check(location.hash==="#find?q=laser"&&city.href==="/other/#find?q=laser"&&currentCity.href==="/?ref=test#find?q=laser","recovery preserves shareable search across cities");
  if(extraCity)check(country.href===countryPath+"#find?q=laser","recovery preserves shareable search for country");
  check(JSON.stringify(places.filter((p,i)=>original(p)&&!entries[i].card.hidden).map(p=>p.n))===JSON.stringify(brno?[1]:[2,3,5]),"recovery restores matching cards");
  checkMatches("not-a-real-tool-987",[],["public"]);
  check(clearAccess.hidden,"no access recovery for unknown equipment");
  checkMatches("laser",brno?[1]:[5],["members"]);
  check(clearAccess.hidden,"no redundant action when results exist");
  checkMatches("laser",[],["students"]);
  clearAccess.focus();
  restoreFromLink("not-a-real-tool-987",["students"]);
  check(active===search&&clearAccess.hidden,"history never leaves focus on hidden recovery action");
  checkMatches("",brno?[1,2,3,4]:[1,2,3,4,5,6,7,8,9]);

  // Back/Forward can return to the unfiltered URL without reloading the document.
  restoreFromLink("no-such-workshop-123",["members"]);
  const beforeHistory=writes.length;
  finder.querySelector('[type="reset"]').focus();
  location.hash="";
  events.hashchange();
  function checkUnfilteredHistory(){
    check(search.value===""&&finder.inputs.every(input=>!input.checked),"empty URL clears stale filter controls");
    check(entries.every(entry=>!entry.card.hidden)&&!results.hidden&&!panel.hidden,"empty URL restores all cards and map");
    check(entries.filter(entry=>entry.pin).every(entry=>entry.pin.attrs["aria-hidden"]==="false"&&entry.pin.attrs.tabindex==="0"),"empty URL restores all map pins");
    check(city.href==="/other/"&&currentCity.href==="/?ref=test","empty URL clears both city filter links");
    if(extraCity)check(country.href===countryPath,"empty URL clears country filter link");
    check(location.hash===""&&writes.length===beforeHistory,"history restoration does not rewrite URL");
  }
  checkUnfilteredHistory();
  check(active===search,"restoring unfiltered URL moves focus from hidden reset");
  restoreFromLink("laser",["public"]);
  check(search.value==="laser"&&finder.inputs[0].checked,"Forward restores explicit filters");
  location.hash="";
  events.pageshow();
  checkUnfilteredHistory();
  // Venues shared with the national directory follow the same search.
  const added=places.findIndex(p=>!original(p));
  check(added>=0&&places.filter(p=>!original(p)).length===1,"one venue added from the national directory");
  for(const [query,shown] of brno?[["3D tisk",true],["Líšeň",true],["Brně",true],["CNC",false]]:[["CNC obrábění",true],["laser",true],["Praze",true],["leptat DPS",false]]){
    search.value=query;ctx.apply();
    check(entries[added].card.hidden===!shown,query+": added venue "+(shown?"found":"excluded"));
  }
}
test("searching for SLA also finds MSLA printers",()=>{
  const html=fs.readFileSync(path.join(__dirname,"../..","dilny/cesko/index.html"),"utf8");
  const source=html.match(/function normalize[\s\S]*?\n}\nfunction fold[\s\S]*?\n}/)[0];
  const words=new Function(source+"\nreturn value=>fold(normalize(value)).split(' ');")();
  if(!words("tisk MSLA").includes("sla")||words("SLA").includes("msla"))throw Error("SLA must match MSLA, not the reverse");
});
for(const page of ["dilny/index.html","dilny/brno/index.html","en/dilny/index.html","en/dilny/brno/index.html"]){
  test(page+" search, map/list focus, unlocated workshop and badge contrast",()=>{
    const html=fs.readFileSync(path.join(__dirname,"../..",page),"utf8");
    exercisePage(html,page,URLSearchParams);
    // The country overview introduces another destination before the other city.
    exercisePage(html,page,URLSearchParams,true);
  });
}
