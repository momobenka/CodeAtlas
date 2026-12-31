"""JSON, Graphviz DOT and self-contained HTML exporters."""
from __future__ import annotations

import html
import json
from pathlib import Path

from codeatlas.models import Graph


def write_json(graph: Graph, destination: str | Path) -> Path:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(graph.to_dict(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return path


def _dot_quote(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def write_dot(graph: Graph, destination: str | Path) -> Path:
    """Export the module dependency graph as a Graphviz DOT digraph."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    modules = {node.id: node for node in graph.nodes if node.kind == "module"}
    lines = [
        "digraph CodeAtlas {",
        '  graph [rankdir="LR", bgcolor="transparent", overlap="false", splines="true"];',
        '  node [shape="box", style="rounded,filled", fillcolor="#e0f2fe", '
        'color="#0284c7", fontname="Arial"];',
        '  edge [color="#64748b", arrowsize="0.7"];',
    ]
    for node in sorted(modules.values(), key=lambda item: item.id):
        label = node.qualified_name or node.label
        lines.append(f"  {_dot_quote(node.id)} [label={_dot_quote(label)}];")
    for edge in sorted(
        (edge for edge in graph.edges if edge.kind == "imports"),
        key=lambda item: (item.source, item.target),
    ):
        if edge.source in modules and edge.target in modules:
            lines.append(f"  {_dot_quote(edge.source)} -> {_dot_quote(edge.target)};")
    lines.append("}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def write_html(graph: Graph, destination: str | Path) -> Path:
    """Write an offline report with hierarchy, dependency graph and module details."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(graph.to_dict(), ensure_ascii=False).replace("</", "<\\/")
    summary = graph.to_dict()["summary"]
    metrics = graph.analysis
    template = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>CodeAtlas — Architecture report</title>
<style>
:root{color-scheme:dark;--bg:#090e1b;--panel:#111a2b;--panel2:#0d1525;--line:#25334a;--text:#e7edf8;--muted:#91a1bb;--accent:#69d5c5;--blue:#77b7ff;--purple:#c3a6ff;--orange:#ffc477}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:14px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,sans-serif}
header{height:auto;min-height:76px;padding:17px 26px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;background:#0b1220}
.brand{display:flex;align-items:center;gap:12px}.mark{width:36px;height:36px;border-radius:11px;background:linear-gradient(135deg,#62d9c7,#5897ff);display:grid;place-items:center;color:#071321;font-weight:900;font-size:18px}h1{font-size:19px;letter-spacing:-.4px;margin:0}.sub{color:var(--muted);font-size:12px;max-width:65vw;overflow-wrap:anywhere}
.header-right{color:var(--muted);font-size:12px}main{max-width:1680px;margin:auto;padding:20px;display:grid;gap:16px}
.stats{display:grid;grid-template-columns:repeat(8,minmax(100px,1fr));gap:10px}.stat,.panel{background:var(--panel);border:1px solid var(--line);border-radius:13px}.stat{padding:13px 15px}.stat strong{font-size:23px;display:block;letter-spacing:-.6px}.stat span{font-size:11px;color:var(--muted)}
.workspace{display:grid;grid-template-columns:minmax(290px,370px) minmax(0,1fr);gap:16px;align-items:start}.panel{padding:16px;min-width:0}.panel-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:12px}h2{font-size:14px;margin:0;font-weight:650;letter-spacing:.1px}.hint{color:var(--muted);font-size:11px}
input,select,button{font:inherit;color:var(--text);background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:9px 10px}input:focus,select:focus,button:focus{outline:2px solid #4b9fbb;outline-offset:1px}input{width:100%;margin-bottom:9px}select{width:100%;margin:0 0 10px}button{cursor:pointer}button:hover{border-color:#5a7899;background:#17243a}.tabs{display:flex;gap:6px;margin-bottom:12px}.tabs button{flex:1;font-size:12px}.tabs button.active{background:#183044;border-color:#3e9c9b;color:#a6f4e4}
#tree,#results{max-height:62vh;overflow:auto;padding-right:3px}.tree-row,.result-row{display:flex;align-items:center;gap:7px;min-height:29px;padding:4px 7px;border-radius:6px;cursor:pointer;min-width:0}.tree-row:hover,.result-row:hover,.tree-row.selected,.result-row.selected{background:#1b2b42}.tree-row .name,.result-row .name{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1}.tree-row .type,.result-row .type{font-size:10px;color:var(--muted);flex:none}.tree-toggle{width:16px;color:var(--muted);font-size:10px;text-align:center;flex:none}.tree-children{margin-left:14px;border-left:1px solid #26364c;padding-left:5px}.tree-row.hidden{display:none}.kind{width:7px;height:7px;border-radius:50%;display:inline-block;flex:none}
.content{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:14px}.graph-panel{min-width:0}#graph{width:100%;height:590px;display:block;background:radial-gradient(ellipse at center,#101d31,#0b1322 72%);border:1px solid var(--line);border-radius:10px;touch-action:none}
.legend{display:flex;gap:13px;flex-wrap:wrap;color:var(--muted);font-size:11px;margin:10px 0}.legend i{width:8px;height:8px;border-radius:50%;display:inline-block;margin-right:5px}
.details{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:13px;min-height:180px;overflow-wrap:anywhere}.details h3{font-size:13px;margin:0 0 5px}.details .path{color:var(--muted);font-size:11px;word-break:break-all}.kv{display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-bottom:1px solid #1d2b40;font-size:11px}.kv span:first-child{color:var(--muted)}.dep-list{margin:5px 0 0;padding:0;list-style:none}.dep-list button{width:100%;text-align:left;margin:3px 0;font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.metric-card{background:var(--panel2);border:1px solid var(--line);border-radius:9px;padding:12px}.metric-card strong{font-size:19px;display:block}.metric-card span{font-size:11px;color:var(--muted)}
.table-wrap{overflow:auto}table{width:100%;border-collapse:collapse;font-size:12px}th,td{text-align:left;padding:9px;border-bottom:1px solid var(--line);white-space:nowrap}th{color:var(--muted);font-weight:550}td button{padding:4px 7px;font-size:11px}
.empty{padding:20px;color:var(--muted);text-align:center;font-size:12px}.toolbar{display:flex;gap:7px;flex-wrap:wrap}.toolbar button{font-size:11px}
footer{max-width:1680px;margin:0 auto;padding:0 20px 20px;color:var(--muted);font-size:11px}
@media(max-width:1150px){.stats{grid-template-columns:repeat(4,1fr)}.content{grid-template-columns:1fr}.details{min-height:0}}
@media(max-width:760px){main{padding:12px}.workspace{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}#tree,#results{max-height:330px}#graph{height:430px}.sub{max-width:80vw}header{padding:14px}.metrics{grid-template-columns:repeat(2,1fr)}}
</style>
</head>
<body>
<header><div class="brand"><div class="mark">⌘</div><div><h1>CodeAtlas</h1><div class="sub">Static architecture report · __ROOT__</div></div></div><div class="header-right">Offline report · schema v3</div></header>
<main>
<section class="stats">
<div class="stat"><strong>__FILES__</strong><span>Python files</span></div><div class="stat"><strong>__DIRS__</strong><span>Directories</span></div><div class="stat"><strong>__PACKAGES__</strong><span>Packages</span></div><div class="stat"><strong>__MODULES__</strong><span>Modules</span></div><div class="stat"><strong>__CLASSES__</strong><span>Classes</span></div><div class="stat"><strong>__FUNCTIONS__</strong><span>Functions</span></div><div class="stat"><strong>__CYCLES__</strong><span>Cycle groups</span></div><div class="stat"><strong>__ISSUES__</strong><span>Parse issues</span></div>
</section>
<section class="workspace">
<aside class="panel">
<div class="panel-head"><h2>Repository explorer</h2><span class="hint" id="visible-count"></span></div>
<input id="search" type="search" placeholder="Search names, symbols, paths…" aria-label="Search repository">
<select id="type-filter" aria-label="Filter node type"><option value="all">All node types</option><option>directory</option><option>package</option><option>file</option><option>module</option><option>class</option><option>function</option></select>
<div class="tabs"><button class="active" data-tab="tree">Hierarchy</button><button data-tab="results">Search results</button></div>
<div id="tree"></div><div id="results" hidden></div>
</aside>
<section class="panel graph-panel">
<div class="panel-head"><div><h2>Dependency graph</h2><div class="hint">Select a module or edge endpoint · scroll to zoom · drag to pan</div></div><div class="toolbar"><button id="fit">Fit graph</button><button id="reset">Reset view</button><button id="download-dot">Download DOT</button></div></div>
<div class="content">
<div><canvas id="graph" aria-label="Interactive module dependency graph"></canvas><div class="legend"><span><i style="background:#70d6c6"></i>Module</span><span><i style="background:#ffc477"></i>Has dependents</span><span>Solid arrow: imports</span></div></div>
<aside><div class="panel-head"><h2>Node details</h2><span class="hint" id="selection-kind">Nothing selected</span></div><div id="details" class="details"><div class="empty">Select a node in the hierarchy or graph to inspect it.</div></div></aside>
</div>
</section>
</section>
<section class="panel">
<div class="panel-head"><h2>Architecture metrics</h2><span class="hint">Static estimates · no runtime execution</span></div>
<div class="metrics">
<div class="metric-card"><strong>__LINES__</strong><span>Total parsed source lines</span></div><div class="metric-card"><strong>__AVG_COMPLEXITY__</strong><span>Average module complexity</span></div><div class="metric-card"><strong>__ISOLATED__</strong><span>Isolated modules</span></div><div class="metric-card"><strong>__IMPORTS__</strong><span>Internal import edges</span></div><div class="metric-card"><strong>__AVG_FUNCTION_COMPLEXITY__</strong><span>Average function complexity</span></div><div class="metric-card"><strong>__MAX_FUNCTION_COMPLEXITY__</strong><span>Highest function complexity</span></div><div class="metric-card"><strong>__BOUNDARY_VIOLATIONS__</strong><span>Boundary violations</span></div>
</div>
<div class="table-wrap" style="margin-top:14px"><table><thead><tr><th>Module</th><th>Lines</th><th>Complexity</th><th>Imports</th><th>Imported by</th><th>Action</th></tr></thead><tbody id="metrics-body"></tbody></table></div>
</section>
</main>
<footer>CodeAtlas · Source files are parsed with Python AST and never imported or executed. Dynamic imports may not be represented.</footer>
<script>
const graphData = __DATA__;
const nodes=graphData.nodes, edges=graphData.edges, analysis=graphData.analysis||{};
const byId=new Map(nodes.map(n=>[n.id,n]));
const colors={directory:"#8292a8",package:"#77b7ff",file:"#7c9df5",module:"#70d6c6",class:"#ffc477",function:"#c3a6ff"};
let selected=null,activeTab="tree";
const search=document.getElementById("search"),typeFilter=document.getElementById("type-filter");
const treeEl=document.getElementById("tree"),resultsEl=document.getElementById("results");
const detailsEl=document.getElementById("details"),selectionKind=document.getElementById("selection-kind");
const children=new Map(),parents=new Map();
for(const edge of edges){if(edge.kind!=="contains")continue;if(!children.has(edge.source))children.set(edge.source,[]);children.get(edge.source).push(edge.target);parents.set(edge.target,edge.source)}
for(const list of children.values())list.sort((a,b)=>(byId.get(a)?.label||"").localeCompare(byId.get(b)?.label||""));
function searchable(n){return (n.label+" "+n.path+" "+(n.qualified_name||"")).toLowerCase()}
function matches(n){return (typeFilter.value==="all"||n.kind===typeFilter.value)&&searchable(n).includes(search.value.toLowerCase())}
function makeTreeNode(node,depth=0){
 const wrap=document.createElement("div"),row=document.createElement("div"),toggle=document.createElement("span"),dot=document.createElement("i"),name=document.createElement("span"),type=document.createElement("span");
 const childIds=children.get(node.id)||[];row.className="tree-row"+(node.id===selected?" selected":"");row.style.paddingLeft=(7+depth*3)+"px";
 toggle.className="tree-toggle";toggle.textContent=childIds.length?"▾":"·";dot.className="kind";dot.style.background=colors[node.kind]||"#fff";name.className="name";name.textContent=node.qualified_name||node.label;type.className="type";type.textContent=node.kind;
 row.append(toggle,dot,name,type);row.onclick=()=>selectNode(node.id);wrap.append(row);
 if(childIds.length){const nested=document.createElement("div");nested.className="tree-children";for(const id of childIds){const child=byId.get(id);if(child)nested.append(makeTreeNode(child,depth+1))}wrap.append(nested);toggle.onclick=e=>{e.stopPropagation();nested.hidden=!nested.hidden;toggle.textContent=nested.hidden?"▸":"▾"}}
 return wrap;
}
function renderExplorer(){
 treeEl.replaceChildren();resultsEl.replaceChildren();
 const roots=nodes.filter(n=>["directory","file","module","package"].includes(n.kind)&&!parents.has(n.id));
 for(const root of roots.sort((a,b)=>a.path.localeCompare(b.path)||a.kind.localeCompare(b.kind)))treeEl.append(makeTreeNode(root));
 const filtered=nodes.filter(matches).sort((a,b)=>a.path.localeCompare(b.path)||a.label.localeCompare(b.label));
 document.getElementById("visible-count").textContent=filtered.length+" matches";
 for(const n of filtered.slice(0,1000)){const row=document.createElement("div");row.className="result-row"+(n.id===selected?" selected":"");const dot=document.createElement("i"),name=document.createElement("span"),type=document.createElement("span");dot.className="kind";dot.style.background=colors[n.kind]||"#fff";name.className="name";name.textContent=(n.qualified_name||n.label)+" · "+n.path;type.className="type";type.textContent=n.kind;row.append(dot,name,type);row.onclick=()=>selectNode(n.id);resultsEl.append(row)}
}
function selectNode(id){selected=id;const n=byId.get(id);if(!n)return;selectionKind.textContent=n.kind;
 const related=edges.filter(e=>e.kind==="imports"&&(e.source===id||e.target===id));
 const incoming=related.filter(e=>e.target===id).map(e=>byId.get(e.source)).filter(Boolean);
 const outgoing=related.filter(e=>e.source===id).map(e=>byId.get(e.target)).filter(Boolean);
 const moduleNode=n.kind==="module"?n:nodes.find(x=>x.kind==="module"&&x.path===n.path);
 const metric=(analysis.modules||[]).find(x=>moduleNode&&x.module===(moduleNode.qualified_name||moduleNode.label)&&x.path===moduleNode.path);
 const functionMetric=(analysis.functions||[]).find(x=>x.path===n.path&&x.name===n.qualified_name);
 detailsEl.replaceChildren();const h=document.createElement("h3");h.textContent=n.qualified_name||n.label;const p=document.createElement("div");p.className="path";p.textContent=n.path+(n.line?" · line "+n.line:"");detailsEl.append(h,p);
 function kv(label,value){const d=document.createElement("div");d.className="kv";const a=document.createElement("span"),b=document.createElement("strong");a.textContent=label;b.textContent=String(value);d.append(a,b);detailsEl.append(d)}
 kv("Type",n.kind);if(metric){kv("Source lines",metric.lines);kv("Complexity estimate",metric.complexity);kv("Imports",metric.imports);kv("Imported by",metric.imported_by)}if(functionMetric){kv("Function complexity",functionMetric.complexity);kv("Line range",functionMetric.line+"–"+functionMetric.end_line)}
 function depSection(label,list){const title=document.createElement("div");title.className="hint";title.style.marginTop="12px";title.textContent=label+" ("+list.length+")";detailsEl.append(title);const ul=document.createElement("ul");ul.className="dep-list";for(const item of list){const li=document.createElement("li"),button=document.createElement("button");button.textContent=item.qualified_name||item.label;button.onclick=()=>selectNode(item.id);li.append(button);ul.append(li)}if(!list.length){const none=document.createElement("div");none.className="hint";none.textContent="None detected";detailsEl.append(none)}else detailsEl.append(ul)}
 if(n.kind==="module"){depSection("Imports",outgoing);depSection("Imported by",incoming)}
 renderExplorer();drawGraph();
}
const canvas=document.getElementById("graph"),ctx=canvas.getContext("2d");
let positions=new Map(),scale=1,offset={x:0,y:0},drag=null,hitTargets=[];
const modules=nodes.filter(n=>n.kind==="module");
const moduleEdges=edges.filter(e=>e.kind==="imports"&&byId.has(e.source)&&byId.has(e.target));
function layout(){positions.clear();const count=Math.max(1,modules.length),radius=Math.max(150,Math.min(330,45*count));modules.forEach((n,i)=>{const angle=(i/count)*Math.PI*2-Math.PI/2;positions.set(n.id,{x:500+Math.cos(angle)*radius,y:380+Math.sin(angle)*radius})})}
function resize(){const r=canvas.getBoundingClientRect(),dpr=window.devicePixelRatio||1;canvas.width=Math.max(1,r.width*dpr);canvas.height=Math.max(1,r.height*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);drawGraph()}
function drawGraph(){
 const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;ctx.clearRect(0,0,w,h);ctx.save();ctx.translate(w/2+offset.x,h/2+offset.y);ctx.scale(scale,scale);ctx.translate(-500,-380);hitTargets=[];
 for(const edge of moduleEdges){const a=positions.get(edge.source),b=positions.get(edge.target);if(!a||!b)continue;const dx=b.x-a.x,dy=b.y-a.y,len=Math.hypot(dx,dy)||1,ux=dx/len,uy=dy/len;const sx=a.x+ux*14,sy=a.y+uy*14,ex=b.x-ux*17,ey=b.y-uy*17;ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ey);ctx.strokeStyle="#52657d";ctx.lineWidth=1.5;ctx.stroke();const angle=Math.atan2(ey-sy,ex-sx);ctx.beginPath();ctx.moveTo(ex,ey);ctx.lineTo(ex-8*Math.cos(angle-.45),ey-8*Math.sin(angle-.45));ctx.lineTo(ex-8*Math.cos(angle+.45),ey-8*Math.sin(angle+.45));ctx.closePath();ctx.fillStyle="#8ca2bc";ctx.fill()}
 for(const n of modules){const p=positions.get(n.id),out=moduleEdges.filter(e=>e.source===n.id).length,inc=moduleEdges.filter(e=>e.target===n.id).length,r=selected===n.id?11:8;ctx.beginPath();ctx.arc(p.x,p.y,r,0,Math.PI*2);ctx.fillStyle=inc>0?"#ffc477":"#70d6c6";ctx.fill();if(n.id===selected){ctx.strokeStyle="#fff";ctx.lineWidth=2.5;ctx.stroke()}ctx.font="12px system-ui";ctx.fillStyle="#e6edf8";ctx.fillText(n.qualified_name||n.label,p.x+13,p.y+4);hitTargets.push({id:n.id,x:p.x,y:p.y,r:Math.max(14,r+3)})}
 if(!modules.length){ctx.fillStyle="#91a1bb";ctx.font="14px system-ui";ctx.fillText("No modules found in this scan.",350,380)}
 ctx.restore();
}
function fitGraph(){if(!modules.length)return;scale=Math.min(canvas.clientWidth/1050,canvas.clientHeight/800,1);offset={x:0,y:0};drawGraph()}
function pointerPoint(e){const r=canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;return{x:(x-canvas.clientWidth/2-offset.x)/scale+500,y:(y-canvas.clientHeight/2-offset.y)/scale+380}}
canvas.addEventListener("pointerdown",e=>{const p=pointerPoint(e),hit=[...hitTargets].reverse().find(t=>Math.hypot(t.x-p.x,t.y-p.y)<=t.r);if(hit){selectNode(hit.id);return}drag={x:e.clientX-offset.x,y:e.clientY-offset.y};canvas.setPointerCapture(e.pointerId)});
canvas.addEventListener("pointermove",e=>{if(drag){offset={x:e.clientX-drag.x,y:e.clientY-drag.y};drawGraph()}});
canvas.addEventListener("pointerup",()=>drag=null);canvas.addEventListener("pointercancel",()=>drag=null);
canvas.addEventListener("wheel",e=>{e.preventDefault();const factor=e.deltaY<0?1.1:.9;scale=Math.max(.35,Math.min(3,scale*factor));drawGraph()},{passive:false});
search.addEventListener("input",renderExplorer);typeFilter.addEventListener("change",renderExplorer);
document.querySelectorAll("[data-tab]").forEach(button=>button.addEventListener("click",()=>{activeTab=button.dataset.tab;document.querySelectorAll("[data-tab]").forEach(b=>b.classList.toggle("active",b===button));treeEl.hidden=activeTab!=="tree";resultsEl.hidden=activeTab!=="results"}));
document.getElementById("fit").onclick=fitGraph;document.getElementById("reset").onclick=()=>{scale=1;offset={x:0,y:0};drawGraph()};
document.getElementById("download-dot").onclick=()=>{const lines=["digraph CodeAtlas {",'  graph [rankdir="LR"];','  node [shape="box", style="rounded,filled", fillcolor="#e0f2fe"];'];for(const n of modules)lines.push("  "+JSON.stringify(n.id)+" [label="+JSON.stringify(n.qualified_name||n.label)+"];");for(const e of moduleEdges)lines.push("  "+JSON.stringify(e.source)+" -> "+JSON.stringify(e.target)+";");lines.push("}");const blob=new Blob([lines.join("\n")+"\n"],{type:"text/vnd.graphviz;charset=utf-8"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="codeatlas-dependencies.dot";a.click();URL.revokeObjectURL(url)};
const metricBody=document.getElementById("metrics-body");for(const m of analysis.modules||[]){const tr=document.createElement("tr");for(const value of [m.module,m.lines,m.complexity,m.imports,m.imported_by]){const td=document.createElement("td");td.textContent=String(value);tr.append(td)}const action=document.createElement("td"),button=document.createElement("button");button.textContent="Inspect";button.onclick=()=>{const n=modules.find(x=>(x.qualified_name||x.label)===m.module&&x.path===m.path);if(n)selectNode(n.id)};action.append(button);tr.append(action);metricBody.append(tr)}
renderExplorer();layout();resize();fitGraph();
</script>
</body></html>"""
    replacements = {
        "__ROOT__": html.escape(graph.root),
        "__FILES__": str(summary["files"]),
        "__DIRS__": str(summary.get("directories", 0)),
        "__PACKAGES__": str(summary.get("packages", 0)),
        "__MODULES__": str(summary["modules"]),
        "__CLASSES__": str(summary["classes"]),
        "__FUNCTIONS__": str(summary["functions"]),
        "__CYCLES__": str(summary.get("dependency_cycles", 0)),
        "__ISSUES__": str(summary["issues"]),
        "__LINES__": str(metrics.get("total_lines", 0)),
        "__AVG_COMPLEXITY__": str(metrics.get("average_complexity", 0)),
        "__ISOLATED__": str(len(metrics.get("isolated_modules", []))),
        "__IMPORTS__": str(summary["internal_imports"]),
        "__AVG_FUNCTION_COMPLEXITY__": str(metrics.get("average_function_complexity", 0)),
        "__MAX_FUNCTION_COMPLEXITY__": str(metrics.get("max_function_complexity", 0)),
        "__BOUNDARY_VIOLATIONS__": str(len(metrics.get("boundary_violations", []))),
        "__DATA__": payload,
    }
    for marker, value in replacements.items():
        template = template.replace(marker, value)
    path.write_text(template, encoding="utf-8")
    return path
