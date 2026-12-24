// Exercise the actual site script without a network or browser installation.
const fs = require("fs");
const vm = require("vm");
const assert = require("node:assert/strict");
const html = fs.readFileSync(require("path").join(__dirname, "..", "index.html"), "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
function element(extra={}) {
  return {hidden:false, dataset:{}, textContent:"", value:"", events:{}, attrs:{},
    addEventListener(name,fn){this.events[name]=fn;},
    setAttribute(name,value){this.attrs[name]=value;},
    focus(){this.focused=true;}, scrollIntoView(){this.scrolled=true;},
    ...extra};
}
const cards = [...html.matchAll(/<article id="([^"]+)" class="[^"]+" data-category="([^"]+)" data-status="([^"]+)">([\s\S]*?)<\/article>/g)]
  .map((m)=>element({id:m[1],dataset:{category:m[2],status:m[3]},textContent:m[4].replace(/<[^>]+>/g," ")}));
const filters = [...html.matchAll(/class="filter" data-filter="([^"]+)"/g)].map(m=>element({dataset:{filter:m[1]}}));
const ids = Object.fromEntries(["search","results","empty","lab-heading","project-tools","reset","theme","year"].map(id=>[id,element()]));
for(const card of cards)ids[card.id]=card;
const root=element(), meta=element(), hashEvents={}, storage={};
const context={ document:{
  querySelectorAll(selector){return selector==="#directory article"?cards:filters;},
  getElementById(id){return ids[id]||null;},
  documentElement:root,querySelector(){return meta;}
},location:{hash:""},window:{addEventListener(name,fn){hashEvents[name]=fn;}},
 matchMedia(){return {matches:false};},
 localStorage:{getItem(k){return storage[k]||null;},setItem(k,v){storage[k]=v;}},
 requestAnimationFrame(fn){fn();}, Date };
vm.runInNewContext(script,context);
const visible=()=>cards.filter(card=>!card.hidden).map(card=>card.id);
const filter=(name)=>filters.find(f=>f.dataset.filter===name).events.click();
assert.equal(cards.length,13);
assert.equal(visible().length,13);
filter("released");assert.deepEqual(visible(),["novelforge"]);
assert.equal(ids["lab-heading"].hidden,true);
filter("creative");ids.search.value="video";ids.search.events.input();
assert.deepEqual(visible(),["local-video-studio","little-video-studio"]);
ids.search.value="unmatched";ids.search.events.input();assert.equal(visible().length,0);assert.equal(ids.empty.hidden,false);
context.location.hash="#gswitch";hashEvents.hashchange();assert.equal(visible().length,13);assert.equal(ids.gswitch.scrolled,true);
filter("coming-soon");assert.equal(visible().length,6);assert.equal(ids["lab-heading"].hidden,false);
ids.reset.events.click();assert.equal(visible().length,13);assert.equal(ids.search.focused,true);
assert.equal(root.dataset.theme,"light");ids.theme.events.click();assert.equal(root.dataset.theme,"dark");assert.equal(storage["goodbyte-theme"],"dark");
console.log("Actual filter, search, no-results, permalink, reset, and theme script checks passed.");
