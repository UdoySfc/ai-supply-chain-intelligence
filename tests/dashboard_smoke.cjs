// Node-only DOM/canvas stub smoke test (not a real browser rendering test).
const fs = require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const html=fs.readFileSync('outputs/dashboard.html','utf8');
const payload=html.match(/<script id="payload" type="application\/json">([\s\S]*?)<\/script>/)[1];
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const els={};
const ctx=new Proxy({}, {get:(_,key)=>()=>{},set:()=>true});
function el(id=''){return {value:'',textContent:id==='payload'?payload:'',innerHTML:'',clientWidth:500,
  append(){},addEventListener(type,cb){this[type]=cb},getContext(){return ctx}}}
const document={getElementById:id=>els[id]??=(el(id)),createElement:()=>el()};
vm.runInNewContext(js,{document,window:{devicePixelRatio:1,addEventListener(){}},console});
assert.match(els.sample.textContent,/1248/);
assert.equal(els.cost.textContent,'22.34');
els.group.value='stress';els.group.change();assert.match(els.sample.textContent,/416/);
els.store.value='2';els.store.change();assert.match(els.sample.textContent,/No matching data/);
els.reset.click();assert.match(els.sample.textContent,/1248/);
els.shortage.value='8';els.shortage.change();assert.ok(Number(els.cost.textContent)>22.34);
els.policy.value='buffered_ml';els.policy.change();assert.ok(Number(els.cost.textContent)>21.81);
assert.match(els.importance.innerHTML,/lag1/);
console.log('Dashboard JavaScript smoke test passed (filters, empty state, costs, reset, explainability)');
