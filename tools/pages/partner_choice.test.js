// Run with node --test tools/pages/partner_choice.test.js after regenerating Build Season.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {readFileSync}=require('node:fs');
const {resolve}=require('node:path');
for(const page of ['hackathon/index.html','en/hackathon/index.html']){
  const html=readFileSync(resolve(__dirname,'../..',page),'utf8');
  const js=html.match(/<script>([\s\S]*?function wirePartnerChoices[\s\S]*?)<\/script>/)[1];
  const source=js.slice(js.indexOf('  function wirePartnerChoices('),js.indexOf("  document.querySelectorAll('form.f')"));
  const wire=new Function('Event',source+'\nreturn wirePartnerChoices;')(class {constructor(type,opts){this.type=type;this.bubbles=opts.bubbles}});
  function fixture(){
    let active='unsure';
    const events=[];
    const form={isConnected:true,hidden:false,busy:false,hasAttribute(name){return name==='aria-busy'&&this.busy}};
    const options=Object.fromEntries(['challenge','technology','residency','unsure'].map(value=>[value,{
      disabled:false,get checked(){return active===value},set checked(v){if(v)active=value},
      dispatchEvent(e){events.push([value,e.type,e.bubbles])}
    }]));
    form.querySelector=s=>options[s.match(/value="([^"]+)"/)[1]];
    const links=['challenge','technology','residency','invalid'].map(interest=>({
      dataset:{interest},hidden:true,addEventListener(type,fn){assert.equal(type,'click');this.click=fn}
    }));
    wire(form,links);
    return {form,links,options,events,selected:()=>active};
  }
  test(page+' explicit choice is editable and not submitted automatically',()=>{
    const f=fixture();
    assert.equal(f.selected(),'unsure');
    assert.equal(f.links[0].hidden,false);
    f.links[0].click({});
    assert.equal(f.selected(),'challenge');
    assert.deepEqual(f.events,[['challenge','input',true],['challenge','change',true]]);
    f.links[0].click({});
    assert.equal(f.events.length,2);
    f.options.technology.checked=true;
    assert.equal(f.selected(),'technology');
    f.links[2].click({});
    assert.equal(f.selected(),'residency');
  });
  test(page+' modified clicks and inactive forms do not change answers',()=>{
    const f=fixture();
    for(const key of ['ctrlKey','metaKey','altKey','shiftKey'])f.links[0].click({[key]:true});
    f.form.busy=true;f.links[0].click({});f.form.busy=false;
    f.form.hidden=true;f.links[0].click({});f.form.hidden=false;
    f.form.isConnected=false;f.links[0].click({});f.form.isConnected=true;
    f.options.challenge.disabled=true;f.links[0].click({});
    f.links[3].click({});
    assert.equal(f.selected(),'unsure');assert.deepEqual(f.events,[]);
  });
  test(page+' partner links appear only when handler is ready and hide on success',()=>{
    assert.match(js,/f\.hidden=false;\s*if\(kind==='partner'\)wirePartnerChoices\(f,partnerChoices\)/);
    assert.match(js,/if\(kind==='partner'\)partnerChoices\.forEach\(link=>\{link\.hidden=true\}\);\s*f\.replaceWith\(p\)/);
    assert.match(js,/kind==='partner'&&Array\.from\(partnerChoices\)\.includes\(document\.activeElement\)/);
    assert.equal([...html.matchAll(/href="#partner-contact" data-interest="([^"]+)" hidden/g)].map(m=>m[1]).join(','),'challenge,technology,residency');
  });
}
