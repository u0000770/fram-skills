#!/usr/bin/env python3
"""Write fram-network.html: an interactive FRAM network diagram (one self-contained file).

Usage:
  build_html.py html-model.json --out fram-network/fram-network.html

html-model.json (written by Claude once every decision is settled; see references/diagram-spec.md):
{
  "title": "Tea making",
  "functions":  [{"id":"F1","name":"Boil water","foreground":true,"scope_area":"Prepare"}],
  "items":      [{"function":"F1","aspect":"output","state":"Water boiled","tier":"evidenced",
                  "timing_only":false,"added":false}],
  "couplings":  [{"state":"Water boiled","from":"F1","to":"F2","aspect":"input",
                  "basis":"exact"}],
  "loose_ends": [{"state":"Kettle","kind":"no producer","uses":[["F1","resource"]],
                  "reason":"outside the boundary: household items","boundary":true}]
}
- aspect: input, output, precondition, resource, control, time.
- timing_only: true for a Time item shown on the function only (duration, clock or limit value).
- basis: "exact", "matched ignoring case/spacing/plural", or anything containing "added" or
  "joined" for a coupling made by the user's decision (drawn dashed).
- boundary: true when the loose end is recorded as outside the system (drawn as a blue ring
  with its name); false or missing gives a red ring.
The script only draws what the model says. It never adds a coupling or a reason.
"""
import argparse, json, sys, collections

ASPECTS = ["input", "output", "precondition", "resource", "control", "time"]


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def check(m):
    ids = [f["id"] for f in m.get("functions", [])]
    if not ids or len(set(ids)) != len(ids):
        fail("functions missing or duplicated")
    for it in m.get("items", []):
        if it["function"] not in ids or it["aspect"] not in ASPECTS:
            fail(f"bad item {it}")
    for c in m.get("couplings", []):
        if c["from"] not in ids or c["to"] not in ids or c["aspect"] not in ASPECTS[:1] + ASPECTS[2:]:
            fail(f"bad coupling {c}")
    for le in m.get("loose_ends", []):
        for f, a in le.get("uses", []):
            if f not in ids or a not in ASPECTS:
                fail(f"bad loose end {le}")


def initial_layout(m, per_row=5):
    """Starting positions: functions ordered by how far along the coupling chains they are."""
    ids = [f["id"] for f in m["functions"]]
    succ = collections.defaultdict(set)
    for c in m["couplings"]:
        if c["from"] != c["to"]:
            succ[c["from"]].add(c["to"])
    depth = {i: 0 for i in ids}
    for _ in range(len(ids)):  # relax; the loop count cuts cycles
        for a in ids:
            for b in succ[a]:
                if depth[b] < depth[a] + 1 and depth[a] < len(ids):
                    depth[b] = depth[a] + 1
    linked = {c["from"] for c in m["couplings"]} | {c["to"] for c in m["couplings"]}
    order = sorted([i for i in ids if i in linked], key=lambda i: (depth[i], ids.index(i)))
    order += [i for i in ids if i not in linked]
    pos = {}
    for n, i in enumerate(order):
        pos[i] = [200 + (n % per_row) * 320, 150 + (n // per_row) * 290]
    return pos


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#fff;--fg:#222;--muted:#777;--line:#555;--hex:#fff;--panel:#f6f7f9;--border:#d5d8dd;--blue:#2471a3;--red:#c0392b;--time:#1a5276;--hl:#e67e22}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#15181c;--fg:#e6e8eb;--muted:#9aa0a6;--line:#a9b0b8;--hex:#1e2329;--panel:#1c2026;--border:#363c44;--blue:#5dade2;--red:#ec7063;--time:#85c1e9;--hl:#f5b041}}
:root[data-theme=dark]{--bg:#15181c;--fg:#e6e8eb;--muted:#9aa0a6;--line:#a9b0b8;--hex:#1e2329;--panel:#1c2026;--border:#363c44;--blue:#5dade2;--red:#ec7063;--time:#85c1e9;--hl:#f5b041}
*{box-sizing:border-box}body{margin:0;font-family:Helvetica,Arial,sans-serif;background:var(--bg);color:var(--fg);font-size:14px}
header{padding:12px 16px 4px}h1{font-size:19px;margin:0 0 4px}p.sub{margin:0 0 8px;color:var(--muted);max-width:980px}
.bar{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;padding:6px 16px 10px;border-bottom:1px solid var(--border)}
.bar label{display:inline-flex;gap:5px;align-items:center;cursor:pointer;white-space:nowrap}
button,input[type=search]{font:inherit;background:var(--panel);color:var(--fg);border:1px solid var(--border);border-radius:6px;padding:4px 10px}
button{cursor:pointer}button:hover{border-color:var(--blue)}
.main{display:flex;min-height:560px;height:72vh}
#stage{flex:1;position:relative;overflow:hidden;background:var(--bg)}svg{width:100%;height:100%;display:block;touch-action:none;cursor:grab}
svg.panning{cursor:grabbing}
#panel{width:300px;border-left:1px solid var(--border);background:var(--panel);padding:12px 14px;overflow:auto;font-size:13px}
#panel h2{font-size:15px;margin:0 0 6px}#panel h3{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);margin:12px 0 3px}
#panel ul{margin:0;padding-left:16px}#panel li{margin:2px 0}.tag{font-size:11px;border:1px solid var(--border);border-radius:9px;padding:0 6px;margin-left:4px;color:var(--muted)}
.legend{padding:8px 16px;color:var(--muted);font-size:12.5px;border-top:1px solid var(--border)}
.legend i{font-style:normal}.sw{display:inline-block;width:11px;height:11px;border-radius:50%;border:2px solid;vertical-align:-2px;margin:0 3px 0 10px}
section.tbl{padding:8px 16px 24px}section.tbl h2{font-size:16px}table{border-collapse:collapse;width:100%;font-size:13px}
td,th{border:1px solid var(--border);padding:4px 8px;text-align:left;vertical-align:top}th{background:var(--panel)}tr.row{cursor:pointer}tr.row:hover td{background:var(--panel)}
.hexp{fill:var(--hex);stroke:var(--fg);stroke-width:1.8}.hexp.bg{stroke-dasharray:7 4}
.fn{cursor:move}.fn.sel .hexp{stroke:var(--hl);stroke-width:3.2}
.edge{fill:none;stroke:var(--line);stroke-width:1.4}.edge.dash{stroke-dasharray:6 4}
.dim{opacity:.13}.hl{stroke:var(--hl)!important;stroke-width:2.6!important}
.t{fill:var(--fg)}.mut{fill:var(--muted)}.lbl{fill:var(--fg);paint-order:stroke;stroke:var(--bg);stroke-width:3px}
.tm{fill:var(--time);font-style:italic}.bl{fill:var(--blue);font-weight:600}
.junc{fill:var(--hex);stroke:var(--fg);stroke-width:1.6;cursor:move}
.match{stroke:var(--hl)!important;stroke-width:4!important}
</style></head><body>
<header><h1>__TITLE__</h1>
<p class="sub">Drag a hexagon or a junction to rearrange. Drag the background to pan, scroll to zoom. Click a hexagon for its six aspects. Shows what the descriptions say; it is not claimed to be complete.</p></header>
<div class="bar">
<label><input type="checkbox" id="tBoundary" checked> Names on blue rings</label>
<label><input type="checkbox" id="tLoose" checked> Unconnected rings</label>
<label><input type="checkbox" id="tJLabel" checked> Coupling labels</label>
<label><input type="checkbox" id="tTime" checked> Time text</label>
<label><input type="checkbox" id="tLetters" checked> Corner letters</label>
<input type="search" id="q" placeholder="Find a function or state">
<button id="bIO" aria-pressed="false" title="Hide Time, Control, Precondition and Resource">Inputs &amp; outputs only</button><button id="bFit">Fit</button><button id="bReset">Reset layout</button><button id="bSave">Save layout</button>
<button id="bLoad">Load layout</button><button id="bSvg">Export SVG</button><button id="bTheme">Light / dark</button>
<input type="file" id="file" accept="application/json" hidden></div>
<div class="main"><div id="stage"><svg id="svg" xmlns="http://www.w3.org/2000/svg" font-family="Helvetica,Arial,sans-serif"><g id="vp"><g id="edges"></g><g id="fns"></g><g id="juncs"></g></g></svg></div>
<aside id="panel"><h2>Select a function</h2><p style="color:var(--muted)">Its aspects, what feeds each one, and what it feeds, appear here.</p></aside></div>
<div class="legend"><b>Corners:</b> T Time (top left), C Control (top right), I Input (left), O Output (right), P Precondition (bottom left), R Resource (bottom right).
<span class="sw" style="border-color:var(--fg);background:var(--fg)"></span>connected<span class="sw" style="border-color:var(--blue)"></span>blue ring + name: recorded as outside the boundary<span class="sw" style="border-color:var(--red)"></span>red ring: unconnected, not recorded as outside
<span class="sw" style="border-color:var(--muted)"></span>grey dot: aspect not described. Small circle on a line = one junction per state. Dashed line = coupling made by your decision, not in the descriptions. Dashed hexagon = background function. Italic text at the Time corner = duration or clock time, no line.</div>
<section class="tbl"><h2>Unconnected items</h2><table id="tbl"><thead><tr><th>State</th><th>Kind</th><th>Used by / produced by</th><th>Recorded reason</th></tr></thead><tbody></tbody></table></section>
<script>
const M=__MODEL__;const POS0=__POS__;
const ASP=["input","output","precondition","resource","control","time"];
const AN={input:"Input",output:"Output",precondition:"Precondition",resource:"Resource",control:"Control",time:"Time"};
const LET={time:"T",control:"C",input:"I",output:"O",precondition:"P",resource:"R"};
const V={time:[-40,-48],control:[40,-48],input:[-80,0],output:[80,0],precondition:[-40,48],resource:[40,48]};
const NS="http://www.w3.org/2000/svg";
const $=id=>document.getElementById(id);
function el(tag,attrs,parent,text){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(text!==undefined)e.textContent=text;if(parent)parent.appendChild(e);return e}
function wrap(s,n){const w=String(s).split(/\s+/),out=[];let cur="";for(const x of w){if((cur+" "+x).trim().length>n&&cur){out.push(cur);cur=x}else cur=(cur+" "+x).trim()}if(cur)out.push(cur);return out}
const KEY="fram-layout:"+M.title;
const fn=Object.fromEntries(M.functions.map(f=>[f.id,f]));
let pos=JSON.parse(JSON.stringify(POS0)),joff={};
try{const s=JSON.parse(localStorage.getItem(KEY)||"null");if(s){for(const k in s.pos)if(pos[k])pos[k]=s.pos[k];joff=s.joff||{}}}catch(e){}
function persist(){try{localStorage.setItem(KEY,JSON.stringify({pos,joff}))}catch(e){}}
// ---- model lookups
const connected=new Set();M.couplings.forEach(c=>{connected.add(c.from+"|output|"+c.state);connected.add(c.to+"|"+c.aspect+"|"+c.state)});
const boundary=new Set(M.loose_ends.filter(l=>l.boundary).map(l=>l.state));
const byProd={};M.couplings.forEach(c=>{(byProd[c.from]=byProd[c.from]||[]);if(!byProd[c.from].includes(c.state))byProd[c.from].push(c.state)});
function jdefault(st,p){const l=byProd[p],n=l.length,k=l.indexOf(st);return [46,(k-(n-1)/2)*(n>2?44:30)]}
function jpos(st,p){const o=joff[st]||jdefault(st,p);const [px,py]=pos[p];return [px+80+o[0],py+o[1]]}
const stateProd={};M.couplings.forEach(c=>{if(!stateProd[c.state])stateProd[c.state]=c.from});
// ---- build
const svg=$("svg"),vp=$("vp"),gE=$("edges"),gF=$("fns"),gJ=$("juncs");
const hexEls={};
M.functions.forEach(f=>{
  const g=el("g",{class:"fn","data-id":f.id},gF);hexEls[f.id]=g;
  el("polygon",{class:"hexp"+(f.foreground===false?" bg":""),points:"-80,0 -40,-48 40,-48 80,0 40,48 -40,48"},g).appendChild(el("title",{},null,f.id+" "+f.name));
  const lines=wrap(f.name,17).slice(0,4);const y0=-(lines.length-1)*6-4;
  el("text",{x:0,y:y0-14,"text-anchor":"middle","font-size":11,"font-weight":700,class:"t"},g,f.id);
  lines.forEach((l,k)=>el("text",{x:0,y:y0+k*12,"text-anchor":"middle","font-size":10.5,class:"t"},g,l));
  ASP.forEach(a=>{
    const ga=el("g",{"data-asp":a},g);const [dx,dy]=V[a];const its=M.items.filter(i=>i.function===f.id&&i.aspect===a);
    const lt=el("text",{class:"mut letter","font-size":8.5,"text-anchor":"middle",x:dx<-50?dx+12:dx>50?dx-12:dx<0?dx+10:dx-10,y:dx<-50||dx>50?dy+4:dy>0?dy-6:dy+12},ga,LET[a]);
    if(!its.length){el("circle",{cx:dx,cy:dy,r:3,fill:"none",stroke:"var(--muted)"},ga).appendChild(el("title",{},null,AN[a]+": not described"));return}
    if(a==="time"){const ts=its.map(i=>i.state);let ls=[];ts.forEach(t=>ls=ls.concat(wrap(t,24)));ls=ls.slice(0,4);
      ls.forEach((l,k)=>el("text",{x:-46,y:-58-(ls.length-1-k)*10,"text-anchor":"end","font-size":9,class:"tm timetext"},ga,l))}
    const bad=its.filter(i=>!connected.has(f.id+"|"+a+"|"+i.state)&&!(a==="time"&&i.timing_only));
    const tip=its.map(i=>i.state+(i.tier&&i.tier!=="evidenced"?" ["+i.tier+"]":"")).join("; ");
    if(!bad.length){const c=el("circle",{cx:dx,cy:dy,r:4,fill:"var(--fg)"},ga);c.appendChild(el("title",{},null,AN[a]+": "+tip));return}
    if(a==="time"&&bad.length===0)return;
    const allB=bad.every(i=>boundary.has(i.state));
    const ring=el("circle",{class:"loose "+(allB?"b":"r"),cx:dx,cy:dy,r:6.5,fill:"var(--hex)",stroke:allB?"var(--blue)":"var(--red)","stroke-width":2},ga);
    ring.appendChild(el("title",{},null,AN[a]+" unconnected: "+tip));
    if(bad.length<its.length)el("circle",{cx:dx,cy:dy,r:2.5,fill:"var(--fg)"},ga);
    if(allB){let ls=[];bad.forEach(i=>ls=ls.concat(wrap(i.state,16)));ls=ls.slice(0,6);
      const anc={input:"end",output:"start",time:"end",control:"start",precondition:"end",resource:"start"}[a];
      const tx={input:dx-10,output:dx+10,time:dx-4,control:dx+4,precondition:dx-4,resource:dx+4}[a];
      ls.forEach((l,k)=>{let ty;if(a==="control"||a==="time")ty=dy-12-(ls.length-1-k)*10;else if(a==="precondition"||a==="resource")ty=dy+20+k*10;else ty=dy+3+(k-(ls.length-1)/2)*10;
        el("text",{x:tx,y:ty,"text-anchor":anc,"font-size":9,class:"bl bname"},ga,l)})}
  });
  g.addEventListener("pointerdown",ev=>startDrag(ev,{kind:"fn",id:f.id}));
  g.addEventListener("pointerenter",()=>focusFn(f.id));g.addEventListener("pointerleave",()=>focusFn(null));
  });
function place(){M.functions.forEach(f=>hexEls[f.id].setAttribute("transform","translate("+pos[f.id][0]+","+pos[f.id][1]+")"))}
let edgeEls=[],juncEls={};
function drawEdges(){gE.textContent="";gJ.textContent="";edgeEls=[];juncEls={};
  const jl=$("tJLabel").checked;
  Object.keys(stateProd).forEach(st=>{
    const p=stateProd[st],[jx,jy]=jpos(st,p),[px,py]=pos[p];
    const cs=M.couplings.filter(c=>c.state===st&&(!ioOnly||c.aspect==="input"));
    if(!cs.length)return;
    const prodAll=[...new Set(cs.map(c=>c.from))];
    prodAll.forEach(pp=>{const [qx,qy]=pos[pp];const a=el("path",{class:"edge","data-from":pp,"data-state":st,d:"M"+(qx+80)+","+qy+" L"+jx+","+jy},gE);edgeEls.push(a)});
    cs.forEach(c=>{const [tx,ty]=pos[c.to],[vx,vy]=V[c.aspect],ex=tx+vx,ey=ty+vy,d=60;
      const c2=c.aspect==="time"||c.aspect==="control"?[ex,ey-d]:c.aspect==="precondition"||c.aspect==="resource"?[ex,ey+d]:[ex-d,ey];
      const dash=/added|joined/.test(c.basis)?" dash":"";
      const a=el("path",{class:"edge"+dash,"data-from":c.from,"data-to":c.to,"data-state":st,d:"M"+jx+","+jy+" C"+(jx+d)+","+jy+" "+c2[0]+","+c2[1]+" "+ex+","+ey},gE);
      a.appendChild(el("title",{},null,st+": "+c.from+" → "+c.to+" ("+AN[c.aspect]+"); "+c.basis));edgeEls.push(a)});
    const j=el("circle",{class:"junc",cx:jx,cy:jy,r:4.8,"data-state":st},gJ);j.appendChild(el("title",{},null,st));juncEls[st]=j;
    j.addEventListener("pointerdown",ev=>startDrag(ev,{kind:"j",st,p}));
    j.addEventListener("pointerenter",()=>focusState(st));j.addEventListener("pointerleave",()=>focusState(null));
    if(jl)wrap(st,22).slice(0,3).forEach((l,k)=>el("text",{x:jx+8,y:jy-12+k*10,"font-size":9,class:"lbl",style:"pointer-events:none"},gJ,l));
  })}
function focusFn(id){edgeEls.forEach(e=>{const on=!id||e.dataset.from===id||e.dataset.to===id;e.classList.toggle("dim",!on);e.classList.toggle("hl",!!id&&on)})}
function focusState(st){edgeEls.forEach(e=>{const on=!st||e.dataset.state===st;e.classList.toggle("dim",!on);e.classList.toggle("hl",!!st&&on)})}
// ---- drag, pan, zoom
let ioOnly=false;let drag=null,moved=false,view={x:0,y:0,k:1};
function toWorld(ev){const r=svg.getBoundingClientRect();return [(ev.clientX-r.left-view.x)/view.k,(ev.clientY-r.top-view.y)/view.k]}
function startDrag(ev,what){ev.stopPropagation();moved=false;const w=toWorld(ev);drag={what,w0:w,orig:what.kind==="fn"?pos[what.id].slice():(joff[what.st]||jdefault(what.st,what.p)).slice()};svg.setPointerCapture(ev.pointerId)}
svg.addEventListener("pointerdown",ev=>{if(ev.target===svg||ev.target.closest("#vp")&&!ev.target.closest(".fn")&&!ev.target.classList.contains("junc")){drag={what:{kind:"pan"},x0:ev.clientX,y0:ev.clientY,v0:{...view}};svg.classList.add("panning");svg.setPointerCapture(ev.pointerId)}});
svg.addEventListener("pointermove",ev=>{if(!drag)return;
  if(drag.what.kind==="pan"){view.x=drag.v0.x+ev.clientX-drag.x0;view.y=drag.v0.y+ev.clientY-drag.y0;applyView();return}
  const w=toWorld(ev),dx=w[0]-drag.w0[0],dy=w[1]-drag.w0[1];if(Math.abs(dx)+Math.abs(dy)>3)moved=true;if(!moved)return;
  if(drag.what.kind==="fn"){pos[drag.what.id]=[drag.orig[0]+dx,drag.orig[1]+dy];place()}
  else{joff[drag.what.st]=[drag.orig[0]+dx,drag.orig[1]+dy]}
  drawEdges()});
svg.addEventListener("pointerup",ev=>{if(drag&&moved)persist();if(drag&&!moved&&drag.what.kind==="fn")select(drag.what.id);drag=null;svg.classList.remove("panning");setTimeout(()=>moved=false,0)});
svg.addEventListener("wheel",ev=>{ev.preventDefault();const r=svg.getBoundingClientRect(),mx=ev.clientX-r.left,my=ev.clientY-r.top,f=ev.deltaY<0?1.12:1/1.12,nk=Math.min(3,Math.max(.2,view.k*f));
  view.x=mx-(mx-view.x)*nk/view.k;view.y=my-(my-view.y)*nk/view.k;view.k=nk;applyView()},{passive:false});
function applyView(){vp.setAttribute("transform","translate("+view.x+","+view.y+") scale("+view.k+")")}
function fit(){const xs=M.functions.map(f=>pos[f.id][0]),ys=M.functions.map(f=>pos[f.id][1]);
  const x0=Math.min(...xs)-190,x1=Math.max(...xs)+260,y0=Math.min(...ys)-110,y1=Math.max(...ys)+110,r=svg.getBoundingClientRect();
  view.k=Math.min(r.width/(x1-x0),r.height/(y1-y0),1.4);view.x=-x0*view.k+(r.width-(x1-x0)*view.k)/2;view.y=-y0*view.k+(r.height-(y1-y0)*view.k)/2;applyView()}
// ---- panel and table
let selId=null;
function select(id){selId=id;M.functions.forEach(f=>hexEls[f.id].classList.toggle("sel",f.id===id));const f=fn[id],p=$("panel");
  let h="<h2>"+id+" "+esc(f.name)+(f.foreground===false?'<span class="tag">background</span>':"")+"</h2>"+(f.scope_area&&!/not stated/i.test(f.scope_area)?"<div style='color:var(--muted)'>"+esc(f.scope_area)+"</div>":"");
  ["time","control","input","output","precondition","resource"].forEach(a=>{
    const its=M.items.filter(i=>i.function===id&&i.aspect===a);h+="<h3>"+AN[a]+"</h3>";
    if(!its.length){h+="<div style='color:var(--muted)'>not described</div>";return}
    h+="<ul>"+its.map(i=>{let note="";
      if(i.timing_only)note="<span class='tag'>shown on function only</span>";
      else if(a==="output"){const to=M.couplings.filter(c=>c.from===id&&c.state===i.state).map(c=>c.to+" "+AN[c.aspect]);note=to.length?" → "+to.join(", "):"<span class='tag'>nothing uses it</span>"}
      else{const fr=M.couplings.filter(c=>c.to===id&&c.aspect===a&&c.state===i.state).map(c=>c.from);note=fr.length?" ← "+fr.join(", "):"<span class='tag'>nothing produces it</span>"}
      const le=M.loose_ends.find(l=>l.state===i.state&&!note.includes("←")&&!note.includes("→"));
      return "<li>"+esc(i.state)+note+(le&&le.reason?"<div style='color:var(--muted);font-size:12px'>"+esc(le.reason)+"</div>":"")+(i.added?"<span class='tag'>added by your decision</span>":"")+(i.tier&&i.tier!=="evidenced"&&!i.added?"<span class='tag'>"+esc(i.tier)+"</span>":"")+"</li>"}).join("")+"</ul>"});
  p.innerHTML=h}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
(function(){const tb=document.querySelector("#tbl tbody");
  M.loose_ends.forEach(l=>{const tr=document.createElement("tr");tr.className="row";
    tr.innerHTML="<td>"+esc(l.state)+"</td><td>"+esc(l.kind)+"</td><td>"+l.uses.map(u=>u[0]+" "+AN[u[1]]).join(", ")+"</td><td>"+esc(l.reason||"no reason recorded")+"</td>";
    tr.onclick=()=>{const f=l.uses[0][0];select(f);const p=pos[f],r=svg.getBoundingClientRect();view.x=r.width/2-p[0]*view.k;view.y=r.height/2-p[1]*view.k;applyView()};tb.appendChild(tr)})})();
// ---- toolbar
function toggles(){document.querySelectorAll(".bname").forEach(e=>e.style.display=$("tBoundary").checked?"":"none");
  document.querySelectorAll(".loose").forEach(e=>e.style.display=$("tLoose").checked?"":"none");
  document.querySelectorAll(".timetext").forEach(e=>e.style.display=$("tTime").checked?"":"none");
  document.querySelectorAll(".letter").forEach(e=>e.style.display=$("tLetters").checked?"":"none");
  document.querySelectorAll("g[data-asp]").forEach(e=>{const a=e.getAttribute("data-asp");e.style.display=ioOnly&&a!=="input"&&a!=="output"?"none":""});
  if(!$("tLoose").checked)document.querySelectorAll(".bname").forEach(e=>e.style.display="none");drawEdges()}
["tBoundary","tLoose","tJLabel","tTime","tLetters"].forEach(i=>$(i).onchange=toggles);
$("bFit").onclick=fit;
$("bIO").onclick=()=>{ioOnly=!ioOnly;$("bIO").setAttribute("aria-pressed",ioOnly);$("bIO").textContent=ioOnly?"Show all aspects":"Inputs & outputs only";$("bIO").style.borderColor=ioOnly?"var(--blue)":"";toggles()};
$("bReset").onclick=()=>{pos=JSON.parse(JSON.stringify(POS0));joff={};try{localStorage.removeItem(KEY)}catch(e){}place();drawEdges();fit()};
function download(name,text,type){const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
$("bSave").onclick=()=>download("fram-layout.json",JSON.stringify({pos,joff},null,1),"application/json");
$("bLoad").onclick=()=>$("file").click();
$("file").onchange=ev=>{const f=ev.target.files[0];if(!f)return;f.text().then(t=>{try{const s=JSON.parse(t);for(const k in s.pos)if(pos[k])pos[k]=s.pos[k];joff=s.joff||{};persist();place();drawEdges()}catch(e){alert("Not a layout file")}})};
$("bSvg").onclick=()=>{const c=svg.cloneNode(true);const v=c.querySelector("#vp");v.removeAttribute("transform");
  const xs=M.functions.map(f=>pos[f.id][0]),ys=M.functions.map(f=>pos[f.id][1]);const x0=Math.min(...xs)-200,y0=Math.min(...ys)-120,w=Math.max(...xs)-x0+330,h=Math.max(...ys)-y0+160;
  c.setAttribute("viewBox",x0+" "+y0+" "+w+" "+h);c.setAttribute("width",w);c.setAttribute("height",h);
  const st=document.createElementNS(NS,"style");st.textContent=":root{--bg:#fff;--fg:#222;--muted:#777;--line:#555;--hex:#fff;--blue:#2471a3;--red:#c0392b;--time:#1a5276;--hl:#e67e22}"+document.querySelector("style").textContent.split("*{box-sizing")[0].slice(0,0)+".hexp{fill:#fff;stroke:#222;stroke-width:1.8}.hexp.bg{stroke-dasharray:7 4}.edge{fill:none;stroke:#555;stroke-width:1.4}.edge.dash{stroke-dasharray:6 4}.t{fill:#222}.mut{fill:#777}.lbl{fill:#222;paint-order:stroke;stroke:#fff;stroke-width:3px}.tm{fill:#1a5276;font-style:italic}.bl{fill:#2471a3;font-weight:600}.junc{fill:#fff;stroke:#222;stroke-width:1.6}.dim{opacity:1}";
  c.insertBefore(st,c.firstChild);download("fram-network.svg",new XMLSerializer().serializeToString(c),"image/svg+xml")};
$("bTheme").onclick=()=>{const r=document.documentElement,d=getComputedStyle(r).getPropertyValue("--bg").trim()==="#15181c";r.setAttribute("data-theme",d?"light":"dark")};
$("q").oninput=ev=>{const t=ev.target.value.trim().toLowerCase();M.functions.forEach(f=>{const hit=t&&(f.id.toLowerCase().includes(t)||f.name.toLowerCase().includes(t)||M.items.some(i=>i.function===f.id&&i.state.toLowerCase().includes(t)));hexEls[f.id].querySelector(".hexp").classList.toggle("match",!!hit)});
  Object.keys(juncEls).forEach(s=>juncEls[s].classList.toggle("match",!!t&&s.toLowerCase().includes(t)))};
place();toggles();setTimeout(fit,0);window.addEventListener("resize",fit);
</script></body></html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    m = json.load(open(a.model, encoding="utf-8"))
    m.setdefault("title", "FRAM network")
    m.setdefault("items", [])
    m.setdefault("couplings", [])
    m.setdefault("loose_ends", [])
    check(m)
    page = (TEMPLATE.replace("__TITLE__", m["title"].replace("<", "&lt;"))
            .replace("__MODEL__", json.dumps(m, ensure_ascii=False).replace("</", "<\\/"))
            .replace("__POS__", json.dumps(initial_layout(m))))
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write(page)
    print(json.dumps({"written": a.out, "functions": len(m["functions"]),
                      "couplings": len(m["couplings"]), "loose_ends": len(m["loose_ends"])}))


if __name__ == "__main__":
    main()
