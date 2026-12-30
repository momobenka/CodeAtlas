"""JSON and self-contained HTML exporters."""

from __future__ import annotations

import html
import json
from pathlib import Path

from codeatlas.models import Graph


def write_json(graph: Graph, destination: str | Path) -> Path:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(graph.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def write_html(graph: Graph, destination: str | Path) -> Path:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(graph.to_dict(), ensure_ascii=False).replace("</", "<\\/")
    summary = graph.to_dict()["summary"]
    title = "CodeAtlas — Architecture report"
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root{{--bg:#0b1020;--panel:#121a2d;--line:#25324a;--text:#e8eefc;--muted:#9aabc8;--accent:#7dd3fc}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.5 system-ui,sans-serif}}
header{{padding:24px 28px;border-bottom:1px solid var(--line);display:flex;gap:20px;align-items:center;justify-content:space-between;flex-wrap:wrap}}
h1{{font-size:22px;margin:0}}p{{color:var(--muted);margin:4px 0 0}}main{{padding:22px;display:grid;grid-template-columns: minmax(240px,320px) 1fr;gap:18px}}
.panel{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px;min-width:0}}
.stats{{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}}.stat{{padding:12px;background:#0d1426;border:1px solid var(--line);border-radius:10px}}
.stat strong{{display:block;font-size:23px}}.stat span,.muted{{color:var(--muted);font-size:12px}}
input,select{{width:100%;padding:10px;margin:6px 0 12px;border-radius:8px;border:1px solid var(--line);background:#0b1020;color:var(--text)}}
#items{{max-height:58vh;overflow:auto}}.item{{padding:9px;border-bottom:1px solid var(--line);cursor:pointer}}.item:hover,.item.active{{background:#1b2942}}
#canvas{{width:100%;height:68vh;min-height:440px;display:block;background:#0d1426;border-radius:10px}}
.legend{{display:flex;gap:12px;flex-wrap:wrap;margin:10px 0;color:var(--muted);font-size:12px}}.dot{{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px}}
footer{{padding:0 22px 22px;color:var(--muted);font-size:12px}}
@media(max-width:850px){{main{{grid-template-columns:1fr}}#items{{max-height:300px}}#canvas{{height:55vh}}}}
</style>
</head>
<body>
<header><div><h1>⌘ CodeAtlas</h1><p>Static architecture map · {html.escape(graph.root)}</p></div><div class="muted">Generated locally · No network required</div></header>
<main>
<section class="panel">
<h2>Repository overview</h2>
<div class="stats">
<div class="stat"><strong>{summary["files"]}</strong><span>Python files</span></div>
<div class="stat"><strong>{summary["modules"]}</strong><span>Modules</span></div>
<div class="stat"><strong>{summary["classes"]}</strong><span>Classes</span></div>
<div class="stat"><strong>{summary["functions"]}</strong><span>Functions</span></div>
<div class="stat"><strong>{summary["internal_imports"]}</strong><span>Internal imports</span></div>
<div class="stat"><strong>{summary["dependency_cycles"]}</strong><span>Dependency cycles</span></div>
<div class="stat"><strong>{summary["isolated_modules"]}</strong><span>Isolated modules</span></div>
<div class="stat"><strong>{summary["issues"]}</strong><span>Parse issues</span></div>
</div>
<h2>Explore symbols</h2>
<label for="filter">Search by name or path</label><input id="filter" type="search" placeholder="Filter files, modules, classes...">
<label for="kind">Node type</label><select id="kind"><option value="all">All types</option><option>directory</option><option>package</option><option>file</option><option>module</option><option>class</option><option>function</option></select>
<div id="items"></div>
</section>
<section class="panel">
<h2>Dependency graph</h2>
<div class="legend"><span><i class="dot" style="background:#64748b"></i>Directory</span><span><i class="dot" style="background:#38bdf8"></i>Package</span><span><i class="dot" style="background:#60a5fa"></i>File</span><span><i class="dot" style="background:#34d399"></i>Module</span><span><i class="dot" style="background:#fbbf24"></i>Class</span><span><i class="dot" style="background:#c084fc"></i>Function</span><span>Solid line: contains / defines · Dashed: imports</span></div>
<canvas id="canvas" aria-label="Interactive architecture graph"></canvas>
<p class="muted">Select a symbol in the list to highlight it. Scroll to zoom; drag to pan. Graph layout is deterministic and intended for exploration, not exact UML.</p>
<div id="details" class="muted">Select a node to inspect its details.</div>
</section>
</main>
<footer>CodeAtlas schema v2 · Source files are parsed, never imported or executed.</footer>
<script>
const graph = {data};
const colors = {{directory:"#64748b",package:"#38bdf8",file:"#60a5fa",module:"#34d399",class:"#fbbf24",function:"#c084fc"}};
const canvas=document.getElementById("canvas"),ctx=canvas.getContext("2d");
const filter=document.getElementById("filter"),kind=document.getElementById("kind"),items=document.getElementById("items"),details=document.getElementById("details");
let selected=null,scale=1,offset={{x:0,y:0}},drag=null;
const nodes=graph.nodes, byId=new Map(nodes.map(n=>[n.id,n]));
const modules=nodes.filter(n=>n.kind==="module");
const positions=new Map();
const width=1000,height=700;
nodes.forEach((n,i)=>{{
 const group=n.kind==="file"?0:n.kind==="module"?1:n.kind==="class"?2:3;
 const same=nodes.filter(x=>x.kind===n.kind);
 const index=same.indexOf(n);
 const angle=(index/Math.max(1,same.length))*Math.PI*2;
 const radius=[90,190,290,360][group];
 positions.set(n.id,{{x:width/2+Math.cos(angle)*radius,y:height/2+Math.sin(angle)*radius}});
}});
function resize(){{const r=canvas.getBoundingClientRect(),dpr=window.devicePixelRatio||1;canvas.width=r.width*dpr;canvas.height=r.height*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);draw()}}
function draw(){{
 const w=canvas.clientWidth,h=canvas.clientHeight;ctx.clearRect(0,0,w,h);ctx.save();ctx.translate(w/2+offset.x,h/2+offset.y);ctx.scale(scale,scale);ctx.translate(-width/2,-height/2);
 for(const e of graph.edges){{const a=positions.get(e.source),b=positions.get(e.target);if(!a||!b)continue;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.strokeStyle=e.kind==="imports"?"#64748b":"#334155";ctx.lineWidth=e.kind==="imports"?1.5:1;ctx.setLineDash(e.kind==="imports"?[5,5]:[]);ctx.stroke()}}
 ctx.setLineDash([]);
 for(const n of nodes){{const p=positions.get(n.id),r=n.kind==="module"?8:n.kind==="file"?7:5;ctx.beginPath();ctx.arc(p.x,p.y,r,0,Math.PI*2);ctx.fillStyle=colors[n.kind]||"#fff";ctx.fill();if(n.id===selected){{ctx.strokeStyle="#fff";ctx.lineWidth=3;ctx.stroke()}}if(n.kind==="module"||n.id===selected){{ctx.fillStyle="#e2e8f0";ctx.font="12px system-ui";ctx.fillText(n.label,p.x+10,p.y+4)}}}}
 ctx.restore();
}}
function renderList(){{const q=filter.value.toLowerCase(),k=kind.value;items.innerHTML="";nodes.filter(n=>(k==="all"||n.kind===k)&&(`${{n.label}} ${{n.path}} ${{n.qualified_name||""}}`).toLowerCase().includes(q)).slice(0,500).forEach(n=>{{const el=document.createElement("div");el.className="item"+(n.id===selected?" active":"");el.textContent=`${{n.kind}} · ${{n.qualified_name||n.label}} · ${{n.path}}${{n.line?" : "+n.line:""}}`;el.onclick=()=>select(n.id);items.appendChild(el)}})}}
function select(id){{selected=id;const n=byId.get(id);if(n)details.textContent=`${{n.kind.toUpperCase()}} · ${{n.qualified_name||n.label}} · ${{n.path}}${{n.line?" · line "+n.line:""}}`;renderList();draw()}}
filter.oninput=renderList;kind.onchange=renderList;
canvas.addEventListener("wheel",e=>{{e.preventDefault();scale=Math.max(.35,Math.min(3,scale*(e.deltaY<0?1.1:.9)));draw()}},{{passive:false}});
canvas.addEventListener("pointerdown",e=>{{drag={{x:e.clientX-offset.x,y:e.clientY-offset.y}};canvas.setPointerCapture(e.pointerId)}});
canvas.addEventListener("pointermove",e=>{{if(drag){{offset={{x:e.clientX-drag.x,y:e.clientY-drag.y}};draw()}}}});
canvas.addEventListener("pointerup",()=>drag=null);canvas.addEventListener("pointercancel",()=>drag=null);
window.addEventListener("resize",resize);renderList();resize();
</script>
</body></html>"""
    path.write_text(page, encoding="utf-8")
    return path
