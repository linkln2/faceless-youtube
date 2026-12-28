#!/usr/bin/env python3
"""Generate the v005 HyperFrames motion-graphics project (scenes + index.html).

Each scene matches one storyboard GFX slot; its duration is the slot length on the
FilmCraft timeline and cue times are seconds from the slot start, taken from the
real narration (captions/words.json). One render of index.html is later split
into one MP4 per slot.

Usage: python3 scripts/v005-gen-graphics.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRJ = os.path.join(ROOT, "videos", "v005-november-17-blackout", "animations")
COMP = os.path.join(PRJ, "compositions")

BASE_CSS = """
#root{position:absolute;inset:0;overflow:hidden;font-family:Inter,sans-serif;color:#e8eef6;
background:radial-gradient(120% 90% at 70% 10%,#13213a 0%,#0b1220 55%,#070c16 100%)}
#root .kick{position:absolute;left:120px;top:110px;font:700 28px Inter;letter-spacing:.16em;color:#5cc8e8;text-transform:uppercase}
#root .kick.amber{color:#f2b544}#root .kick.green{color:#6ee7a8}#root .kick.red{color:#ff6b5e}
#root .h1{position:absolute;left:116px;top:160px;font:900 88px/1.04 Inter;letter-spacing:-.02em;max-width:1500px}
#root .h2{position:absolute;font:700 56px/1.1 Inter;letter-spacing:-.01em}
#root .body{position:absolute;font:400 34px/1.35 Inter;color:#b8c6d8}
#root .mono{font-family:'JetBrains Mono',monospace}
#root .rule{position:absolute;left:120px;height:4px;background:#5cc8e8;transform-origin:0 50%}
#root .src{position:absolute;left:120px;top:52px;font:400 28px Inter;color:#7d8ea5;letter-spacing:.02em}
"""

MAP_JS = """
function buildMap(svg, opts){
  var G=window.GEO, ns='http://www.w3.org/2000/svg', regs={};
  Object.keys(G.regions).forEach(function(k){
    var g=document.createElementNS(ns,'g'); g.setAttribute('class','reg reg-'+k);
    var p=document.createElementNS(ns,'path'); p.setAttribute('d',G.regions[k]);
    p.setAttribute('fill',opts.land||'#14223a'); p.setAttribute('stroke',opts.stroke||'#24395a'); p.setAttribute('stroke-width','0.8');
    g.appendChild(p); svg.appendChild(g); regs[k]={g:g,path:p,lights:[]};
  });
  if(opts.lights!==false){
    var lg={};
    Object.keys(regs).forEach(function(k){var g=document.createElementNS(ns,'g');g.setAttribute('class','lights lights-'+k);svg.appendChild(g);lg[k]=g;});
    G.lights.forEach(function(L){
      var c=document.createElementNS(ns,'circle'); c.setAttribute('cx',L[0]); c.setAttribute('cy',L[1]);
      c.setAttribute('r',L[3]); c.setAttribute('fill','url(#'+(opts.glow||'glow')+')'); lg[L[2]].appendChild(c); regs[L[2]].lights.push({el:c,x:L[0],y:L[1],p:L[4]});
    });
    Object.keys(regs).forEach(function(k){regs[k].lg=lg[k];});
  }
  return regs;
}
"""

GLOW_DEFS = """<defs><radialGradient id="glow-SID"><stop offset="0" stop-color="#fff4d6"/><stop offset=".35" stop-color="#ffcf7a" stop-opacity=".85"/><stop offset="1" stop-color="#ff9d3a" stop-opacity="0"/></radialGradient></defs>"""


def scene(sid, dur, css, html, js):
    return f"""<template>
  <style>{BASE_CSS}{css}</style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080" data-layout-allow-overlap>
{html}
  </div>
  <script>
  (function(){{
    var tl = gsap.timeline({{ paused: true }});
    var R = document.querySelector('[data-composition-id="{sid}"]');
    function q(s){{ return R.querySelector(s); }}
    function qa(s){{ return R.querySelectorAll(s); }}
{js}
    window.__timelines["{sid}"] = tl;
  }})();
  </script>
</template>
"""


def fade_up(sel, t, d=0.6, y=24):
    return f'tl.fromTo(q("{sel}"),{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t});'


def rule(sel, t):
    return f'tl.fromTo(q("{sel}"),{{scaleX:0}},{{scaleX:1,duration:0.8,ease:"power3.inOut"}},{t});'


S = []  # (slot, id, dur, file content)

# 01.04 — no credible evidence
S.append(("01.04", "s0104", 8.4, scene("s0104", 8.4, "", """
    <div class="kick green" id="a-k">Fact</div>
    <div class="h1" id="a-h">There is no credible evidence<br>of a worldwide blackout.</div>
    <div class="rule" id="a-r" style="top:390px;width:560px;background:#6ee7a8"></div>
    <div class="body" id="a-b" style="left:120px;top:430px">Not on November 17. Not on any date.</div>""",
    "\n".join([fade_up("#a-k", 0.2), fade_up("#a-h", 0.45, 0.8), rule("#a-r", 1.2), fade_up("#a-b", 1.8)]))))

# 01.06 — the whole world goes dark
SID = "s0106"
S.append(("01.06", "s0106", 19.0, scene("s0106", 19.0, """
#root svg{position:absolute;inset:0}""", f"""
    <svg id="b-map" width="1920" height="1080" viewBox="0 0 1920 1080">{GLOW_DEFS.replace("SID", SID)}</svg>
    <div class="kick amber" id="b-k">Fictional simulation</div>
    <div class="h1" id="b-h" style="font-size:72px">What if the lights went out<br>everywhere?</div>""",
    MAP_JS + """
    var regs=buildMap(q('#b-map'),{glow:'glow-s0106'});
    tl.fromTo(q('#b-map'),{opacity:0},{opacity:1,duration:1.2},0);
    """ + fade_up("#b-k", 0.6) + fade_up("#b-h", 0.9, 0.8) + """
    var order=['na','sa','eu','af','me','as','oc'], t0=6.0;
    order.forEach(function(k,i){
      var g=regs[k].lg, t=t0+i*1.25;
      tl.to(g,{opacity:0.35,duration:0.08},t).to(g,{opacity:0.9,duration:0.08},t+0.1).to(g,{opacity:0.15,duration:0.1},t+0.22)
        .to(g,{opacity:0.6,duration:0.08},t+0.36).to(g,{opacity:0,duration:0.7,ease:'power2.in'},t+0.5);
    });
    tl.to(qa('.reg path'),{fill:'#0d1626',duration:2},14.5);
""")))

# 02.01 — 9:07 PM clock + cities
SID = "s0201"
S.append(("02.01", "s0201", 6.4, scene("s0201", 6.4, """
#root svg{position:absolute;inset:0}
#root .clock{position:absolute;left:116px;top:150px;font:700 120px 'JetBrains Mono',monospace;color:#fff;letter-spacing:-.02em}
#root .city{position:absolute;font:700 28px Inter;letter-spacing:.06em;color:#e8eef6;white-space:nowrap}
#root .city span{display:block;font:400 28px 'JetBrains Mono',monospace;color:#f2b544;letter-spacing:0}
#root .ring{position:absolute;width:44px;height:44px;margin:-22px 0 0 -22px;border:3px solid #ff6b5e;border-radius:50%}""", f"""
    <svg id="c-map" width="1920" height="1080" viewBox="0 0 1920 1080">{GLOW_DEFS.replace("SID", SID)}</svg>
    <div class="kick amber" id="c-k">Simulation · November 17</div>
    <div class="clock" id="c-clock">9:07 PM <span style="font-size:60px;color:#8aa0b8">ET</span></div>
    <div class="ring" id="c-ring"></div>
    <div class="city" id="c-ny">NEW YORK<span>9:07 PM</span></div>
    <div class="city" id="c-ld">LONDON<span>2:07 AM</span></div>
    <div class="city" id="c-tk">TOKYO<span>11:07 AM (+1)</span></div>""",
    MAP_JS + """
    var regs=buildMap(q('#c-map'),{glow:'glow-s0201'}); var G=window.GEO;
    function place(sel,c,dx,dy){var e=q(sel);e.style.left=(c[0]+dx)+'px';e.style.top=(c[1]+dy)+'px';}
    place('#c-ny',G.cities['New York'],-210,-10); place('#c-ld',G.cities['London'],-150,-90); place('#c-tk',G.cities['Tokyo'],24,-10);
    var ny=G.cities['New York']; q('#c-ring').style.left=ny[0]+'px'; q('#c-ring').style.top=ny[1]+'px';
    tl.fromTo(q('#c-map'),{opacity:0},{opacity:0.9,duration:0.6},0);
    """ + fade_up("#c-k", 0.1) + """
    tl.fromTo(q('#c-clock'),{opacity:0,scale:1.08},{opacity:1,scale:1,duration:0.5,ease:'power3.out',transformOrigin:'0 50%'},0.3);
    tl.fromTo(qa('.city'),{opacity:0,y:10},{opacity:1,y:0,duration:0.4,stagger:0.35},1.0);
    tl.fromTo(q('#c-ring'),{opacity:0,scale:0.4},{opacity:1,scale:1.6,duration:0.9,ease:'power2.out'},3.3);
    tl.to(q('#c-ring'),{opacity:0,duration:0.5},4.2);
    regs.na.lights.forEach(function(L){
      var d=Math.hypot(L.x-ny[0],L.y-ny[1]); var t=3.6+Math.min(2.4,d/260);
      tl.to(L.el,{opacity:0,duration:0.25},t);
    });
    tl.to(q('#c-ny span'),{color:'#ff6b5e',duration:0.2},3.6);
""")))

# 02.06 — grid cascade diagram
nodes = [(380, 420), (660, 300), (700, 600), (980, 430), (1000, 760), (1280, 300), (1300, 620), (1560, 460), (1560, 800), (420, 760)]
edges = [(0, 1), (0, 2), (1, 3), (2, 3), (2, 4), (3, 5), (3, 6), (4, 6), (5, 7), (6, 7), (6, 8), (0, 9), (9, 4), (7, 8)]
svg_e = "".join(f'<line class="e" id="d-e{i}" x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}"/>' for i, (a, b) in enumerate(edges))
svg_f = "".join(f'<line class="f" id="d-f{i}" x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}"/>' for i, (a, b) in enumerate(edges))
svg_n = "".join(f'<circle class="n" id="d-n{i}" cx="{x}" cy="{y}" r="18"/>' for i, (x, y) in enumerate(nodes))
ntype = {0: "POWER PLANT", 5: "POWER PLANT", 1: "SUBSTATION", 3: "SUBSTATION", 6: "SUBSTATION", 2: "SUBSTATION", 7: "SUBSTATION", 4: "CITY", 8: "CITY", 9: "CITY"}
svg_l = "".join(f'<text class="nl" x="{nodes[i][0]}" y="{nodes[i][1] + 52}" text-anchor="middle">{t}</text>' for i, t in ntype.items())
S.append(("02.06", "s0206", 12.2, scene("s0206", 12.2, """
#root svg{position:absolute;left:0;top:30px}
#root .e{stroke:#2b4466;stroke-width:6}#root .f{stroke:#5cc8e8;stroke-width:3;stroke-dasharray:10 22}
#root .n{fill:#0b1220;stroke:#5cc8e8;stroke-width:5}
#root .nl{font:700 28px Inter;letter-spacing:.08em;fill:#7f95b3}
#root .step{position:absolute;left:120px;font:700 30px Inter;color:#e8eef6}#root .step b{color:#f2b544;margin-right:14px}""", f"""
    <div class="kick" id="d-k">How a grid failure spreads</div>
    <svg width="1920" height="990" viewBox="0 0 1920 990">{svg_e}{svg_f}{svg_n}<g id="d-labels">{svg_l}</g></svg>
    <div class="step" id="d-s1" style="top:165px"><b>1</b>One part of the network trips</div>
    <div class="step" id="d-s2" style="top:165px"><b>2</b>Its load shifts onto the remaining lines</div>
    <div class="step" id="d-s3" style="top:165px"><b>3</b>Protection disconnects line after line</div>""",
    fade_up("#d-k", 0.1) + """
    tl.fromTo(qa('.f'),{strokeDashoffset:0},{strokeDashoffset:-320,duration:12.2,ease:'none'},0);
    tl.fromTo(qa('.n'),{scale:0,transformOrigin:'50% 50%'},{scale:1,duration:0.4,stagger:0.05,ease:'back.out(2)'},0.2);
    tl.fromTo(q('#d-labels'),{opacity:0},{opacity:1,duration:0.6},0.8);
    function trip(n,t){tl.to(q('#d-n'+n),{fill:'#ff6b5e',stroke:'#ff6b5e',duration:0.15},t).to(q('#d-n'+n),{scale:1.4,duration:0.15,yoyo:true,repeat:1,transformOrigin:'50% 50%'},t);}
    function cut(i,t){tl.to(q('#d-f'+i),{opacity:0,duration:0.2},t).to(q('#d-e'+i),{stroke:'#3a2630',duration:0.3},t);}
    function load(i,t){tl.to(q('#d-f'+i),{stroke:'#f2b544',strokeWidth:7,duration:0.4},t);}
    trip(3,2.6); [2,3,5,6].forEach(function(i){cut(i,2.7);});
    tl.fromTo(q('#d-s1'),{opacity:0,x:-20},{opacity:1,x:0,duration:0.4},2.4).to(q('#d-s1'),{opacity:0,duration:0.3},5.0);
    [0,1,4,7,11,12].forEach(function(i){load(i,5.3);});
    tl.fromTo(q('#d-s2'),{opacity:0,x:-20},{opacity:1,x:0,duration:0.4},5.3).to(q('#d-s2'),{opacity:0,duration:0.3},7.7);
    trip(2,7.8); [1,4].forEach(function(i){cut(i,7.9);});
    trip(6,8.6); [7,9,10].forEach(function(i){cut(i,8.7);});
    trip(4,9.3); [12].forEach(function(i){cut(i,9.4);});
    trip(7,10.0); [8,13].forEach(function(i){cut(i,10.1);});
    trip(0,10.6); [0,11].forEach(function(i){cut(i,10.7);});
    tl.fromTo(q('#d-s3'),{opacity:0,x:-20},{opacity:1,x:0,duration:0.4},8.0);
""")))

# 03.02 — chat bubbles
S.append(("03.02", "s0302", 4.0, scene("s0302", 4.0, """
#root .phone{position:absolute;left:660px;top:120px;width:600px;height:860px;border-radius:56px;background:#0f1a2c;border:2px solid #24395a}
#root .bub{position:absolute;max-width:420px;padding:22px 30px;border-radius:30px;font:500 34px Inter}
#root .in{left:700px;background:#22324a;color:#e8eef6;border-bottom-left-radius:8px}
#root .out{right:700px;background:#2f7fd6;color:#fff;border-bottom-right-radius:8px}
#root .who{position:absolute;left:700px;top:170px;font:700 28px Inter;color:#8aa0b8}""", """
    <div class="phone" id="e-p"></div>
    <div class="who" id="e-w">Neighbors · 23 people</div>
    <div class="bub in" id="e-1" style="top:300px">Is your power out?</div>
    <div class="bub out" id="e-2" style="top:440px">Is it just us??</div>
    <div class="bub in" id="e-3" style="top:580px">Whole street is dark</div>
    <div class="bub out" id="e-4" style="top:720px">No signal here either</div>""",
    """
    tl.fromTo(q('#e-p'),{opacity:0,y:40},{opacity:1,y:0,duration:0.5,ease:'power3.out'},0);
    tl.fromTo(q('#e-w'),{opacity:0},{opacity:1,duration:0.3},0.3);
    ['#e-1','#e-2','#e-3','#e-4'].forEach(function(s,i){
      tl.fromTo(q(s),{opacity:0,scale:0.75,transformOrigin:i%2?'100% 100%':'0% 100%'},{opacity:1,scale:1,duration:0.18,ease:'back.out(2)'},[0.7,1.3,1.9,2.4][i]);
    });
""")))

# 05.01 — flights
SID = "s0501"
S.append(("05.01", "s0501", 6.0, scene("s0501", 6.0, """
#root svg{position:absolute;inset:0}#root .pl{fill:#9fe3ff}""", f"""
    <svg id="f-map" width="1920" height="1080" viewBox="0 0 1920 1080">{GLOW_DEFS.replace("SID", SID)}<g id="f-pl"></g></svg>
    <div class="kick" id="f-k">Right now</div>
    <div class="h1" id="f-h" style="font-size:72px">Thousands of aircraft<br>are in the air</div>""",
    MAP_JS + """
    var svg=q('#f-map'); buildMap(svg,{lights:false,land:'#111d31'}); var ns='http://www.w3.org/2000/svg';
    var pg=document.createElementNS(ns,'g'); svg.appendChild(pg);
    window.GEO.planes.forEach(function(P,i){
      var p=document.createElementNS(ns,'path'); p.setAttribute('d','M7,0 L-6,-4.5 L-3,0 L-6,4.5 Z'); p.setAttribute('class','pl'); pg.appendChild(p);
      tl.fromTo(p,{x:P[0],y:P[1],rotation:P[4],opacity:0,transformOrigin:'0 0'},{x:P[2],y:P[3],rotation:P[4],duration:6,ease:'none'},0);
      tl.to(p,{opacity:1,duration:0.3},0.2+(i%30)*0.04);
    });
    tl.fromTo(svg,{opacity:0},{opacity:1,duration:0.6},0);
    """ + fade_up("#f-k", 0.3) + fade_up("#f-h", 0.5, 0.8))))

# 06.05 — food timers
def ring(cx, cid, color):
    return (f'<svg style="position:absolute;left:{cx-170}px;top:330px" width="340" height="340" viewBox="0 0 340 340">'
            f'<circle cx="170" cy="170" r="150" fill="none" stroke="#1d2c45" stroke-width="18"/>'
            f'<circle id="{cid}" cx="170" cy="170" r="150" fill="none" stroke="{color}" stroke-width="18" stroke-linecap="round" '
            f'stroke-dasharray="942.5" stroke-dashoffset="942.5" transform="rotate(-90 170 170)"/></svg>')
S.append(("06.05", "s0605", 10.63, scene("s0605", 10.63, """
#root .lab{position:absolute;top:700px;width:520px;text-align:center;font:700 34px Inter;letter-spacing:.08em}
#root .num{position:absolute;top:430px;width:520px;text-align:center;font:700 110px 'JetBrains Mono',monospace}
#root .num small{font-size:48px;color:#8aa0b8}""", f"""
    <div class="kick" id="g-k">U.S. emergency guidance · door closed</div>
    {ring(650, "g-r1", "#5cc8e8")}{ring(1270, "g-r2", "#f2b544")}
    <div class="num" id="g-n1" style="left:390px">≈4<small> h</small></div>
    <div class="num" id="g-n2" style="left:1010px">≈48<small> h</small></div>
    <div class="lab" id="g-l1" style="left:390px">REFRIGERATOR</div>
    <div class="lab" id="g-l2" style="left:1010px">FULL FREEZER</div>
    <div class="src" id="g-s">Source: Ready.gov (FEMA), Power Outages</div>""",
    fade_up("#g-k", 0.2) + fade_up("#g-l1", 0.6) + fade_up("#g-l2", 0.8) + fade_up("#g-s", 1.0) + """
    tl.fromTo(q('#g-r1'),{strokeDashoffset:942.5},{strokeDashoffset:880,duration:1,ease:'power2.out'},1.0);
    tl.fromTo(q('#g-r2'),{strokeDashoffset:942.5},{strokeDashoffset:880,duration:1,ease:'power2.out'},1.2);
    tl.to(q('#g-r1'),{strokeDashoffset:0,duration:1.4,ease:'power2.inOut'},5.9);
    tl.fromTo(q('#g-n1'),{opacity:0,scale:0.8},{opacity:1,scale:1,duration:0.35,ease:'back.out(2)'},6.4);
    tl.to(q('#g-r2'),{strokeDashoffset:0,duration:1.6,ease:'power2.inOut'},8.0);
    tl.fromTo(q('#g-n2'),{opacity:0,scale:0.8},{opacity:1,scale:1,duration:0.35,ease:'back.out(2)'},8.7);
""")))

# 07.03 — 2003 blackout fact
S.append(("07.03", "s0703", 8.73, scene("s0703", 8.73, "", """
    <div class="kick amber" id="h-k">Real event · August 14, 2003</div>
    <div class="h1" id="h-h">The Northeast blackout</div>
    <div class="rule" id="h-r" style="top:300px;width:420px;background:#f2b544"></div>
    <div class="h2 mono" id="h-n" style="left:120px;top:360px;font-size:120px;color:#fff">≈50 million</div>
    <div class="body" id="h-b" style="left:124px;top:520px">people without power in the U.S. and Canada</div>
    <div class="body" id="h-c" style="left:124px;top:610px;color:#e8eef6">Strangers gathered in the streets — and looked up.</div>
    <div class="src" id="h-s">Source: U.S.–Canada Power System Outage Task Force, Final Report (2004)</div>""",
    "\n".join([fade_up("#h-k", 0.2), fade_up("#h-h", 0.4, 0.8), rule("#h-r", 1.0), fade_up("#h-n", 1.6), fade_up("#h-b", 2.2),
               fade_up("#h-c", 3.4), fade_up("#h-s", 1.2)]))))

# 07.04 — rumors multiply
import random
rng = random.Random(1117)
words = ["CYBERATTACK?", "WAR?", "SOLAR STORM?", "EMP?", "HACKERS?", "THE GRID IS GONE", "FOR WEEKS?", "SHARE THIS", "IT'S GLOBAL", "TOLD YOU"]
extra = "".join(
    f'<div class="rw sm" id="i-x{i}" style="left:{rng.randint(80, 1500)}px;top:{rng.randint(180, 940)}px;font-size:{rng.randint(30, 54)}px;color:{rng.choice(["#ff6b5e", "#f2b544", "#8aa0b8", "#e8eef6"])}">{rng.choice(words)}</div>'
    for i in range(26))
S.append(("07.04", "s0704", 14.9, scene("s0704", 14.9, """
#root .rw{position:absolute;font:900 120px Inter;letter-spacing:-.01em;white-space:nowrap}#root .sm{font-weight:700}""", f"""
    <div class="kick red" id="i-k">Without information, rumors fill the gap</div>
    {extra}
    <div class="rw" id="i-1" style="left:150px;top:260px;color:#ff6b5e">CYBERATTACK?</div>
    <div class="rw" id="i-2" style="left:1150px;top:470px;color:#f2b544">WAR?</div>
    <div class="rw" id="i-3" style="left:360px;top:680px;color:#e8eef6">SOLAR STORM?</div>""",
    fade_up("#i-k", 0.3) + """
    [['#i-1',4.6],['#i-2',6.2],['#i-3',8.3]].forEach(function(a){
      tl.fromTo(q(a[0]),{opacity:0,scale:1.25},{opacity:1,scale:1,duration:0.25,ease:'power4.out'},a[1]);
    });
    var xs=qa('.sm'); for(var i=0;i<xs.length;i++){
      var t=9.6+i*0.15; tl.fromTo(xs[i],{opacity:0,scale:1.4},{opacity:0.75,scale:1,duration:0.2,ease:'power4.out'},t);
    }
    tl.to(qa('.rw'),{opacity:0.25,duration:1.2},13.5);
""")))

# 08.01 / 09.01 — elapsed-time counters
def counter(sid, slot, dur, hrs, label, cue):
    return (slot, sid, dur, scene(sid, dur, """
#root .big{position:absolute;left:0;right:0;top:380px;text-align:center;font:700 200px 'JetBrains Mono',monospace;color:#fff;letter-spacing:-.03em}
#root .cap{position:absolute;left:0;right:0;top:640px;text-align:center;font:700 36px Inter;letter-spacing:.3em;color:#f2b544}
#root .bar{position:absolute;left:460px;top:760px;width:1000px;height:8px;background:#1d2c45;border-radius:4px}
#root .fill{position:absolute;left:460px;top:760px;width:1000px;height:8px;background:#f2b544;border-radius:4px;transform-origin:0 50%}""", f"""
    <div class="kick amber" id="{sid}-k" style="left:0;right:0;text-align:center">Simulation</div>
    <div class="big" id="{sid}-n">+00:00</div>
    <div class="cap" id="{sid}-c">{label}</div>
    <div class="bar"></div><div class="fill" id="{sid}-f"></div>""", f"""
    var o={{v:0}}, el=q('#{sid}-n');
    tl.fromTo(q('#{sid}-k'),{{opacity:0}},{{opacity:1,duration:0.3}},0);
    tl.fromTo(o,{{v:{max(0, hrs - 24)}}},{{v:{hrs},duration:{cue},ease:'power2.out',onUpdate:function(){{var h=Math.floor(o.v),m=Math.floor((o.v-h)*60);el.textContent='+'+(h<10?'0':'')+h+':'+(m<10?'0':'')+m;}}}},0);
    tl.fromTo(q('#{sid}-f'),{{scaleX:{max(0, hrs - 24) / 72}}},{{scaleX:{hrs / 72},duration:{cue},ease:'power2.out'}},0);
    tl.fromTo(q('#{sid}-c'),{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.4}},{min(cue, dur - 0.6)});
"""))
S.append(counter("s0801", "08.01", 2.27, 24, "24 HOURS WITHOUT POWER", 1.2))
S.append(counter("s0901", "09.01", 7.1, 72, "72 HOURS WITHOUT POWER", 1.6))

# 08.04 — tall building water
floors = 12
fl = "".join(f'<div class="fl" style="top:{170 + i * 62}px"><div class="w" id="j-w{floors - i}"></div><span>{floors - i}</span></div>' for i in range(floors))
S.append(("08.04", "s0804", 6.83, scene("s0804", 6.83, """
#root .bld{position:absolute;left:1080px;top:150px;width:420px;height:800px;border:4px solid #2b4466;border-radius:6px}
#root .fl{position:absolute;left:1090px;width:400px;height:52px;background:#0f1a2c;border-radius:3px;overflow:hidden}
#root .fl span{position:absolute;right:14px;top:12px;font:700 28px 'JetBrains Mono',monospace;color:#5d7393}
#root .w{position:absolute;left:0;top:0;bottom:0;width:100%;background:linear-gradient(90deg,#1f6fb8,#3da0e6);transform-origin:0 50%}
#root .pipe{position:absolute;left:1040px;top:170px;width:14px;height:800px;background:#3da0e6;transform-origin:50% 100%}
#root .pump{position:absolute;left:990px;top:960px;width:116px;height:60px;border-radius:8px;background:#22324a;border:3px solid #ff6b5e;font:700 28px Inter;color:#ff6b5e;text-align:center;line-height:54px}""", f"""
    <div class="kick" id="j-k">Day 1 · Water pressure</div>
    <div class="h1" id="j-h" style="font-size:66px;max-width:820px">Upper floors are often first to lose water</div>
    <div class="body" id="j-b" style="left:120px;top:420px;max-width:780px">In tall buildings, electric pumps push water up. No power, no pumps.</div>
    <div class="bld"></div>{fl}<div class="pipe" id="j-p"></div><div class="pump" id="j-m">PUMP</div>""",
    fade_up("#j-k", 0.1) + fade_up("#j-h", 0.3, 0.8) + fade_up("#j-b", 1.2) + f"""
    tl.fromTo(q('#j-m'),{{opacity:0.4}},{{opacity:1,duration:0.15,yoyo:true,repeat:5}},0.8);
    tl.to(q('#j-p'),{{scaleY:0.35,duration:3.5,ease:'power1.in'}},1.8);
    for(var f={floors};f>=5;f--){{ tl.to(q('#j-w'+f),{{scaleX:0,duration:0.7,ease:'power2.in'}},1.9+({floors}-f)*0.42); }}
""")))

# 10.01 — end of simulation
S.append(("10.01", "s1001", 2.53, scene("s1001", 2.53, """
#root .t{position:absolute;left:0;right:0;top:470px;text-align:center;font:900 96px Inter;letter-spacing:.06em;color:#f2b544}""", """
    <div class="t" id="k-t">END OF SIMULATION</div>
    <div class="rule" id="k-r" style="left:660px;top:600px;width:600px;background:#f2b544;transform-origin:50% 50%"></div>""",
    """tl.fromTo(q('#k-t'),{opacity:0,scale:1.12},{opacity:1,scale:1,duration:0.7,ease:'power3.out'},0.1);
    tl.fromTo(q('#k-r'),{scaleX:0},{scaleX:1,duration:0.6,ease:'power3.out'},0.4);""")))

# 10.02 (+10.03) — real blackout timeline
def ycard(cid, x, top, year, place, line1, line2, color):
    return (f'<div class="ev" id="{cid}" style="left:{x - 200}px;top:{top}px"><div class="yr" style="color:{color}">{year}</div>'
            f'<div class="pl">{place}</div><div class="l1">{line1}</div><div class="l2">{line2}</div></div>'
            f'<div class="dot" id="{cid}-d" style="left:{x - 12}px;background:{color}"></div>')
xs = {1989: 360, 2003: 820, 2015: 1210, 2025: 1540}
S.append(("10.02", "s1002", 28.4, scene("s1002", 28.4, """
#root .axis{position:absolute;left:200px;top:600px;width:1520px;height:4px;background:#2b4466;transform-origin:0 50%}
#root .dot{position:absolute;top:590px;width:24px;height:24px;border-radius:50%}
#root .ev{position:absolute;width:400px;text-align:center}
#root .yr{font:700 72px 'JetBrains Mono',monospace}
#root .pl{font:700 30px Inter;color:#fff;margin-top:4px}#root .l1{font:400 28px Inter;color:#b8c6d8;margin-top:8px}#root .l2{font:400 28px Inter;color:#8aa0b8}
#root .tick{position:absolute;top:620px;font:400 28px 'JetBrains Mono',monospace;color:#5d7393}""", f"""
    <svg id="l-map" width="1920" height="1080" viewBox="0 0 1920 1080" style="position:absolute;left:1300px;top:70px;width:520px;height:292px"></svg>
    <div class="kick" id="l-k">Real blackouts</div>
    <div class="h1" id="l-h" style="font-size:66px">Large blackouts do happen</div>
    <div class="axis" id="l-a"></div>
    <div class="tick" style="left:190px">1985</div><div class="tick" style="left:1650px">2026</div>
    {ycard("l-03", xs[2003], 640, "2003", "North America", "≈50 million people", "Chain of failures from Ohio", "#5cc8e8")}
    {ycard("l-25", xs[2025], 640, "2025", "Spain &amp; Portugal", "Total blackout", "April 28 · mainland Iberia", "#6ee7a8")}
    {ycard("l-89", xs[1989], 330, "1989", "Québec", "Solar storm · grid down in &lt;90 s", "≈9 hours without power", "#f2b544")}
    {ycard("l-15", xs[2015], 330, "2015", "Ukraine", "Cyberattack", "≈225,000 customers", "#ff6b5e")}
    <div class="src" id="l-s">Sources: U.S.–Canada Task Force (2004) · ENTSO-E (2026) · Hydro-Québec · CISA ICS Alert IR-ALERT-H-16-056-01</div>""",
    MAP_JS + fade_up("#l-k", 0.1) + fade_up("#l-h", 0.3, 0.8) + fade_up("#l-s", 1.0) + """
    tl.fromTo(q('#l-a'),{scaleX:0},{scaleX:1,duration:1.2,ease:'power3.inOut'},0.6);
    buildMap(q('#l-map'),{lights:false,land:'#16243b',stroke:'#2b4466'});
    var ns='http://www.w3.org/2000/svg', G=window.GEO;
    var locs={'#l-03':['Detroit','#5cc8e8'],'#l-25':['Madrid','#6ee7a8'],'#l-89':['Montreal','#f2b544'],'#l-15':['Kyiv','#ff6b5e']};
    Object.keys(locs).forEach(function(k){var c=G.cities[locs[k][0]];var e=document.createElementNS(ns,'circle');
      e.setAttribute('cx',c[0]);e.setAttribute('cy',c[1]);e.setAttribute('r',26);e.setAttribute('fill',locs[k][1]);e.setAttribute('id','lm'+k.slice(3));
      q('#l-map').appendChild(e);});
    tl.fromTo(q('#l-map'),{opacity:0},{opacity:1,duration:0.8},0.8);
    [['#l-03',2.7],['#l-25',12.8],['#l-89',18.7],['#l-15',26.4]].forEach(function(a){
      tl.fromTo(q(a[0]+'-d'),{scale:0},{scale:1,duration:0.3,ease:'back.out(3)'},a[1]);
      tl.fromTo(q(a[0]),{opacity:0,y:20},{opacity:1,y:0,duration:0.5,ease:'power3.out'},a[1]+0.1);
      tl.fromTo(q('#lm'+a[0].slice(3)),{scale:0,transformOrigin:'50% 50%'},{scale:1,duration:0.4,ease:'back.out(3)'},a[1]);
    });
""")))

# 10.05 — no single global grid
SID = "s1005"
S.append(("10.05", "s1005", 17.53, scene("s1005", 17.53, """
#root svg{position:absolute;inset:0}
#root .rl{position:absolute;font:700 28px Inter;letter-spacing:.1em;color:#fff;white-space:nowrap;text-shadow:0 2px 8px #000}
#root #m-map{transform:translate(0px,25px) scale(.88);transform-origin:50% 100%}""", f"""
    <svg id="m-map" width="1920" height="1080" viewBox="0 0 1920 1080">{GLOW_DEFS.replace("SID", SID)}</svg>
    <div class="kick" id="m-k">How power grids are built</div>
    <div class="h1" id="m-h" style="font-size:66px">There is no single global grid</div>
    <div class="body" id="m-b" style="left:120px;top:250px">Many separate networks, built to disconnect from each other.</div>
    <div class="rl" id="m-l1" data-c="Denver">NORTH AMERICA</div>
    <div class="rl" id="m-l2" data-c="Belo Horizonte">SOUTH AMERICA</div>
    <div class="rl" id="m-l3" data-c="Berlin">EUROPE</div>
    <div class="rl" id="m-l4" data-c="Kinshasa">AFRICA</div>
    <div class="rl" id="m-l5" data-c="Xi'an">ASIA</div>
    <div class="rl" id="m-l6" data-c="Perth">OCEANIA</div>
    <div class="body" id="m-c" style="left:120px;top:300px;color:#f2b544">Illustration: one region fails — the others stay lit.</div>""",
    MAP_JS + """
    var regs=buildMap(q('#m-map'),{glow:'glow-s1005'});
    qa('.rl').forEach(function(e){var c=window.GEO.cities[e.getAttribute('data-c')];
      e.style.left=(960+(c[0]-960)*0.88-60)+'px'; e.style.top=(1080+(c[1]-1080)*0.88+25-12)+'px';});
    var cols={na:'#1a2d4a',sa:'#1b3340',eu:'#22304f',af:'#2a2c40',me:'#2a2c40',as:'#1d3049',oc:'#22344a'};
    var cen={na:[-1,-1],sa:[-1,1],eu:[0,-1],af:[0,1],me:[0.4,0],as:[1,-0.5],oc:[1,1]};
    tl.fromTo(q('#m-map'),{opacity:0},{opacity:1,duration:1},0);
    """ + fade_up("#m-k", 0.3) + fade_up("#m-h", 5.6, 0.8) + fade_up("#m-b", 6.4) + """
    Object.keys(regs).forEach(function(k){
      tl.to(regs[k].path,{fill:cols[k],stroke:'#4aa8c8',strokeWidth:1.0,duration:1},5.8);
      tl.to([regs[k].g,regs[k].lg],{x:cen[k][0]*14,y:cen[k][1]*10,duration:1.2,ease:'power2.inOut'},5.8);
    });
    tl.fromTo(qa('.rl'),{opacity:0},{opacity:1,duration:0.5,stagger:0.12},6.6);
    var g=regs.eu.lg;
    tl.to(g,{opacity:0.2,duration:0.08},11.2).to(g,{opacity:0.8,duration:0.08},11.32).to(g,{opacity:0,duration:0.6},11.5);
    tl.to(regs.eu.path,{stroke:'#ff6b5e',duration:0.4},11.3);
    tl.fromTo(q('#m-c'),{opacity:0},{opacity:1,duration:0.5},11.8);
""")))

# 11.01 — fact check
S.append(("11.01", "s1101", 3.23, scene("s1101", 3.23, """
#root .t{position:absolute;left:0;right:0;top:420px;text-align:center;font:900 140px Inter;letter-spacing:.04em;color:#6ee7a8}
#root .s{position:absolute;left:0;right:0;top:600px;text-align:center;font:400 40px Inter;color:#b8c6d8}""", """
    <div class="t" id="n-t">FACT CHECK</div><div class="s" id="n-s">Where did November 17 come from?</div>""",
    """tl.fromTo(q('#n-t'),{opacity:0,scale:1.15},{opacity:1,scale:1,duration:0.4,ease:'power4.out'},0.1);""" + fade_up("#n-s", 0.6))))

# 11.02 — the episode
S.append(("11.02", "s1102", 16.53, scene("s1102", 16.53, """
#root .stamp{position:absolute;left:1080px;top:560px;padding:18px 36px;border:8px solid #ff6b5e;color:#ff6b5e;font:900 64px Inter;letter-spacing:.06em;transform:rotate(-8deg)}""", """
    <div class="kick amber" id="o-k">Where the rumor points</div>
    <div class="h2" id="o-t" style="left:120px;top:250px;font-size:84px;color:#fff">“It's a Blunderful Life”</div>
    <div class="body" id="o-a" style="left:124px;top:370px">The Simpsons · episode aired November 19, 2023</div>
    <div class="body" id="o-b" style="left:124px;top:450px;color:#e8eef6">A fictional blackout in the fictional town of Springfield.</div>
    <div class="body" id="o-c" style="left:124px;top:520px;color:#e8eef6">No real date. No real-world forecast.</div>
    <div class="stamp" id="o-s">FICTION, NOT A FORECAST</div>""",
    fade_up("#o-k", 0.2) + fade_up("#o-t", 3.1, 0.7) + fade_up("#o-a", 4.6) + fade_up("#o-b", 7.0) + fade_up("#o-c", 11.0) + """
    tl.fromTo(q('#o-s'),{opacity:0,scale:1.6,rotation:-8},{opacity:1,scale:1,rotation:-8,duration:0.25,ease:'power4.in'},11.7);
""")))

# 11.03 — FCC notice
S.append(("11.03", "s1103", 15.43, scene("s1103", 15.43, """
#root .doc{position:absolute;left:300px;top:150px;width:1320px;height:780px;border-radius:10px;background:#f4f1ea;color:#1b2230;padding:70px 90px}
#root .doc .a{font:700 28px Inter;letter-spacing:.14em;color:#55607a}
#root .doc .b{font:900 64px/1.1 Inter;margin-top:24px}
#root .doc .c{font:400 32px/1.45 Inter;margin-top:30px;color:#38415a}
#root .hl{position:relative;display:inline-block;padding:0 6px;isolation:isolate}
#root .mk{position:absolute;left:0;top:8%;width:100%;height:84%;background:#ffd54a;transform-origin:0 50%;z-index:-1}
#root .doc .d{position:absolute;left:90px;bottom:60px;font:400 28px Inter;color:#6b7590}""", """
    <div class="doc" id="p-d">
      <div class="a">Real event · U.S. federal announcement</div>
      <div class="b">Nationwide test of the<br>Emergency Alert System</div>
      <div class="c">FEMA, in coordination with the FCC, will run the test on<br>
      <span class="hl" id="p-h"><span class="mk" id="p-m"></span><b>November 17, 2026 · 2:20 p.m. Eastern</b></span><br>
      Backup date: December 3, 2026. It is a communications test.</div>
      <div class="d">Summary of FCC Public Notice DA 26-989 (not a screenshot)</div>
    </div>""",
    """tl.fromTo(q('#p-d'),{opacity:0,y:40},{opacity:1,y:0,duration:0.7,ease:'power3.out'},0.2);
    tl.fromTo(q('#p-m'),{scaleX:0},{scaleX:1,duration:0.6,ease:'power2.out'},12.7);""")))

# 11.04 — EAS test card
S.append(("11.04", "s1104", 10.63, scene("s1104", 10.63, """
#root .bars{position:absolute;left:0;right:0;top:0;height:60px;background:repeating-linear-gradient(90deg,#f2b544 0 60px,#0b1220 60px 120px)}
#root .bars.b2{top:auto;bottom:0}
#root .t1{position:absolute;left:0;right:0;top:330px;text-align:center;font:900 92px Inter;letter-spacing:.04em;color:#fff}
#root .t2{position:absolute;left:0;right:0;top:470px;text-align:center;font:900 140px Inter;letter-spacing:.08em;color:#f2b544}
#root .t3{position:absolute;left:0;right:0;top:680px;text-align:center;font:400 38px Inter;color:#b8c6d8}
#root .t4{position:absolute;left:0;right:0;top:860px;text-align:center;font:400 28px Inter;color:#6b7c93}""", """
    <div class="bars" id="q-b1"></div><div class="bars b2" id="q-b2"></div>
    <div class="t1" id="q-1">EMERGENCY ALERT SYSTEM</div>
    <div class="t2" id="q-2">THIS IS A TEST</div>
    <div class="t3" id="q-3">TV and radio · about 2:20 p.m. ET · no action required</div>
    <div class="t4" id="q-4">Recreated illustration, not actual broadcast footage</div>""",
    """tl.fromTo([q('#q-b1'),q('#q-b2')],{opacity:0},{opacity:1,duration:0.3},0.1);
    tl.fromTo(q('#q-b1'),{backgroundPositionX:0},{backgroundPositionX:240,duration:10.5,ease:'none'},0);
    tl.fromTo(q('#q-b2'),{backgroundPositionX:0},{backgroundPositionX:-240,duration:10.5,ease:'none'},0);
    tl.fromTo(q('#q-1'),{opacity:0},{opacity:1,duration:0.4},0.3);
    tl.fromTo(q('#q-2'),{opacity:0,scale:1.1},{opacity:1,scale:1,duration:0.4,ease:'power4.out'},0.8);""" + fade_up("#q-3", 4.0) + fade_up("#q-4", 1.4))))

# 11.05 — UK campaign
items = ["Water · 3 litres per person per day", "Non-perishable food", "Torch and spare batteries", "Battery or wind-up radio", "Power bank", "First aid kit &amp; medicines"]
lis = "".join(f'<div class="li" id="r-i{i}" style="top:{380 + i * 70}px">✓&nbsp;&nbsp;{t}</div>' for i, t in enumerate(items))
S.append(("11.05", "s1105", 11.57, scene("s1105", 11.57, """
#root .li{position:absolute;left:124px;font:500 36px Inter;color:#e8eef6}
#root .qt{position:absolute;left:1060px;top:420px;width:720px;font:700 44px/1.3 Inter;color:#fff;border-left:6px solid #f2b544;padding-left:36px}
#root .qt small{display:block;margin-top:20px;font:400 28px Inter;color:#8aa0b8}""", f"""
    <div class="kick green" id="r-k">United Kingdom · preparedness campaign</div>
    <div class="h1" id="r-h" style="font-size:72px">Be ready for 72 hours</div>
    {lis}
    <div class="qt" id="r-q">“Not launched in response to a specific or imminent threat.”<small>UK Security Minister Dan Jarvis, to Parliament</small></div>""",
    fade_up("#r-k", 0.2) + fade_up("#r-h", 2.2, 0.8) + """
    tl.fromTo(qa('.li'),{opacity:0,x:-20},{opacity:1,x:0,duration:0.35,stagger:0.45},3.2);""" + fade_up("#r-q", 6.3, 0.8))))

# 11.06 — three things become a prophecy
S.append(("11.06", "s1106", 8.77, scene("s1106", 8.77, """
#root .cd{position:absolute;top:420px;width:440px;height:220px;border-radius:18px;background:#13213a;border:2px solid #2b4466;text-align:center;padding-top:70px;font:900 46px Inter;letter-spacing:.04em}
#root .post{position:absolute;left:610px;top:250px;width:700px;height:580px;border-radius:26px;background:#f4f1ea;color:#111;padding:44px}
#root .post .u{font:700 28px Inter;color:#555}#root .post .t{font:900 64px/1.08 Inter;margin-top:26px}
#root .post .v{position:absolute;left:44px;bottom:40px;font:400 28px Inter;color:#666}
#root .tag{position:absolute;left:1180px;top:210px;padding:12px 26px;background:#ff6b5e;color:#fff;font:900 40px Inter;letter-spacing:.08em;transform:rotate(6deg)}""", """
    <div class="cd" id="s-1" style="left:150px;color:#6ee7a8">A REAL TEST</div>
    <div class="cd" id="s-2" style="left:740px;color:#f2b544">A CARTOON</div>
    <div class="cd" id="s-3" style="left:1330px;color:#5cc8e8">A CAMPAIGN</div>
    <div class="post" id="s-p"><div class="u">@viral_account · Reel</div><div class="t">THE GREAT BLACKOUT IS COMING · NOV 17</div><div class="v">768K views · recreated example</div></div>
    <div class="tag" id="s-t">RUMOR</div>""",
    """['#s-1','#s-2','#s-3'].forEach(function(s,i){tl.fromTo(q(s),{opacity:0,y:30},{opacity:1,y:0,duration:0.4,ease:'power3.out'},0.3+i*0.9);});
    tl.to([q('#s-1'),q('#s-3')],{x:function(i){return i?-590:590;},opacity:0,scale:0.6,duration:0.6,ease:'power3.in'},4.0);
    tl.to(q('#s-2'),{opacity:0,scale:0.6,duration:0.6,ease:'power3.in'},4.0);
    tl.fromTo(q('#s-p'),{opacity:0,scale:0.7},{opacity:1,scale:1,duration:0.5,ease:'back.out(1.6)'},4.5);
    tl.fromTo(q('#s-t'),{opacity:0,scale:1.8,rotation:6},{opacity:1,scale:1,rotation:6,duration:0.25,ease:'power4.in'},5.6);""")))

# 12.05 — closing line
S.append(("12.05", "s1205", 4.73, scene("s1205", 4.73, """
#root .a{position:absolute;left:0;right:0;top:400px;text-align:center;font:700 72px Inter;color:#e8eef6}
#root .b{position:absolute;left:0;right:0;top:510px;text-align:center;font:900 96px Inter;color:#f2b544}""", """
    <div class="a" id="t-a">The best response isn't fear.</div><div class="b" id="t-b">It's being ready.</div>""",
    fade_up("#t-a", 0.2, 0.8) + fade_up("#t-b", 1.6, 0.8))))


# ---- New infographics (placed by v005-place-media.py as "g:" pieces) ----
# 04.01 — network overload (cue times from words.json: millions 4.37, calls 11.53, texts 12.35)
dots = "".join(f'<circle class="ph" cx="{rng.randint(80, 1840)}" cy="{rng.choice([rng.randint(240, 300), rng.randint(960, 1040)])}" r="7"/>' for _ in range(90))
S.append(("04.01", "s0401", 15.27, scene("s0401", 15.27, """
#root svg{position:absolute;inset:0}
#root .ph{fill:#9fe3ff}
#root .tw{stroke:#5cc8e8;stroke-width:8;fill:none;stroke-linecap:round}
#root .arc{stroke:#5cc8e8;stroke-width:6;fill:none;stroke-linecap:round}
#root .meter{position:absolute;left:1200px;top:520px;width:560px;height:40px;border-radius:20px;background:#1d2c45;overflow:hidden}
#root .mfill{position:absolute;left:0;top:0;height:100%;width:100%;background:#5cc8e8;transform-origin:0 50%}
#root .mlab{position:absolute;left:1200px;top:460px;font:700 28px Inter;letter-spacing:.12em;color:#9fb3cc}
#root .badge{position:absolute;left:1200px;padding:14px 26px;border-radius:12px;font:700 36px Inter}""", """
    <div class="kick" id="u-k">The first hour · mobile networks</div>
    <div class="h1" id="u-h" style="font-size:66px;max-width:900px">Built for normal traffic</div>
    <svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <g id="u-tw"><path class="tw" d="M560 900 L640 520 L720 900 M590 760 L690 760 M610 660 L670 660"/>
      <circle cx="640" cy="500" r="16" fill="#5cc8e8"/>
      <path class="arc" id="u-a1" d="M590 450 A70 70 0 0 1 690 450"/><path class="arc" id="u-a2" d="M555 415 A120 120 0 0 1 725 415"/><path class="arc" id="u-a3" d="M520 380 A170 170 0 0 1 760 380"/></g>
      <g id="u-dots">""" + dots + """</g>
    </svg>
    <div class="mlab" id="u-ml">CELL SITE LOAD</div>
    <div class="meter"><div class="mfill" id="u-mf"></div></div>
    <div class="badge" id="u-b1" style="top:620px;background:#3a1d24;color:#ff6b5e">✕ Call failed</div>
    <div class="badge" id="u-b2" style="top:710px;background:#2c2a1a;color:#f2b544">… Message delayed</div>""",
    fade_up("#u-k", 0.1) + fade_up("#u-h", 0.3, 0.8) + """
    tl.fromTo(q('#u-tw'),{opacity:0},{opacity:1,duration:0.6},0.4);
    tl.fromTo([q('#u-a1'),q('#u-a2'),q('#u-a3')],{opacity:0.2},{opacity:1,duration:0.5,stagger:0.2,repeat:6,yoyo:true},0.6);
    tl.fromTo(q('#u-ml'),{opacity:0},{opacity:1,duration:0.4},1.0);
    tl.fromTo(q('#u-mf'),{scaleX:0},{scaleX:0.35,duration:1.2,ease:'power2.out'},1.2);
    var ds=qa('.ph'); for(var i=0;i<ds.length;i++){var d=ds[i];
      tl.fromTo(d,{opacity:0,x:0,y:0},{opacity:1,duration:0.2},4.3+i*0.035);
      tl.to(d,{x:640-d.getAttribute('cx'),y:500-d.getAttribute('cy'),duration:1.6,ease:'power2.in'},4.4+i*0.035);
      tl.to(d,{opacity:0,duration:0.1},6.0+i*0.035);}
    tl.to(q('#u-mf'),{scaleX:1,background:'#ff6b5e',duration:2.2,ease:'power2.in'},4.6);
    tl.to(q('#u-ml'),{color:'#ff6b5e',duration:0.3},6.6);
    tl.to(q('#u-h'),{opacity:0,duration:0.3},7.2);
    tl.fromTo([q('#u-a1'),q('#u-a2'),q('#u-a3')],{stroke:'#5cc8e8'},{stroke:'#ff6b5e',duration:0.3},6.8);
    tl.fromTo(q('#u-b1'),{opacity:0,x:-20},{opacity:1,x:0,duration:0.35},11.4);
    tl.fromTo(q('#u-b2'),{opacity:0,x:-20},{opacity:1,x:0,duration:0.35},12.3);
""")))
S[-1] = (S[-1][0], S[-1][1], S[-1][2], S[-1][3].replace('<div class="h1" id="u-h" style="font-size:66px;max-width:900px">Built for normal traffic</div>',
    '<div class="h1" id="u-h" style="font-size:66px;max-width:900px">Built for normal traffic</div><div class="h1" id="u-h2" style="font-size:66px;max-width:900px;color:#ff6b5e">Millions call at once</div>'))
S[-1] = (S[-1][0], S[-1][1], S[-1][2], S[-1][3].replace("tl.to(q('#u-h'),{opacity:0,duration:0.3},7.2);",
    "tl.to(q('#u-h'),{opacity:0,duration:0.3},4.2);tl.fromTo(q('#u-h2'),{opacity:0,y:20},{opacity:1,y:0,duration:0.5},4.4);"))

# 08.02 — fuel dependency chain (starts 3.4 s into the slot; cues: fuel 0.35, deliveries 6.57, pumps 8.35)
def box(bid, x, y, title, sub, color):
    return (f'<div class="bx" id="{bid}" style="left:{x}px;top:{y}px;border-color:{color}">'
            f'<div class="bt" style="color:{color}">{title}</div><div class="bs">{sub}</div></div>')
S.append(("08.02", "s0802", 10.33, scene("s0802", 10.33, """
#root .bx{position:absolute;width:330px;height:170px;border:3px solid;border-radius:16px;background:#101b2e;padding:26px 24px}
#root .bt{font:900 34px Inter;letter-spacing:.02em}#root .bs{font:400 28px Inter;color:#9fb3cc;margin-top:10px}
#root .ar{position:absolute;top:540px;height:6px;background:#3a5577;transform-origin:0 50%}
#root svg{position:absolute;inset:0}""", f"""
    <div class="kick" id="w-k">24 hours in · what keeps the lights on</div>
    <div class="h1" id="w-h" style="font-size:62px">Every backup depends on something else</div>
    {box("w-1", 100, 455, "GENERATOR", "Hospital backup power", "#5cc8e8")}
    {box("w-2", 540, 455, "FUEL ON SITE", "Only a limited time", "#f2b544")}
    {box("w-3", 980, 455, "DELIVERIES", "Trucks need refuelling", "#f2b544")}
    {box("w-4", 1420, 455, "FUEL PUMPS", "Need electricity", "#ff6b5e")}
    <div class="ar" id="w-a1" style="left:430px;width:110px"></div>
    <div class="ar" id="w-a2" style="left:870px;width:110px"></div>
    <div class="ar" id="w-a3" style="left:1310px;width:110px"></div>
    <svg width="1920" height="1080" viewBox="0 0 1920 1080"><path id="w-loop" d="M1585 640 C1585 860 265 860 265 640" fill="none" stroke="#ff6b5e" stroke-width="6" stroke-dasharray="18 14"/>
    <text id="w-lt" x="925" y="850" text-anchor="middle" style="font:700 34px Inter;fill:#ff6b5e">No power → no fuel → no backup power</text></svg>""",
    fade_up("#w-k", 0.1) + fade_up("#w-h", 0.3, 0.8) + """
    [['#w-1',0.5],['#w-2',1.3],['#w-3',6.4],['#w-4',7.5]].forEach(function(a){tl.fromTo(q(a[0]),{opacity:0,y:30},{opacity:1,y:0,duration:0.45,ease:'power3.out'},a[1]);});
    [['#w-a1',1.1],['#w-a2',6.2],['#w-a3',7.3]].forEach(function(a){tl.fromTo(q(a[0]),{scaleX:0},{scaleX:1,duration:0.35},a[1]);});
    tl.fromTo(q('#w-loop'),{opacity:0,strokeDashoffset:400},{opacity:1,strokeDashoffset:0,duration:1.0,ease:'power2.out'},7.9);
    tl.fromTo(q('#w-lt'),{opacity:0},{opacity:1,duration:0.4},8.1);
""")))

# 10.06 — solar storm (cues: even 0.56, some 2.68, space-weather 4.91, warning 10.19)
S.append(("10.06", "s1006", 11.6, scene("s1006", 11.6, """
#root svg{position:absolute;inset:0}
#root .lab{position:absolute;font:700 30px Inter;letter-spacing:.08em}""", """
    <div class="kick amber" id="x-k">Space weather</div>
    <div class="h1" id="x-h" style="font-size:62px;max-width:1300px">A severe solar storm would hit some regions harder</div>
    <svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <defs><radialGradient id="x-sun"><stop offset="0" stop-color="#fff6d8"/><stop offset=".45" stop-color="#ffb347"/><stop offset=".75" stop-color="#ff7a2f" stop-opacity=".6"/><stop offset="1" stop-color="#ff5a1f" stop-opacity="0"/></radialGradient>
      <radialGradient id="x-cme"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".9"/><stop offset="1" stop-color="#ff7a2f" stop-opacity="0"/></radialGradient>
      <radialGradient id="x-earth" cx=".35" cy=".35"><stop offset="0" stop-color="#3d7fd0"/><stop offset="1" stop-color="#0d2547"/></radialGradient></defs>
      <circle id="x-glow" cx="330" cy="660" r="300" fill="url(#x-sun)"/>
      <circle cx="330" cy="660" r="150" fill="#ffd27a"/>
      <ellipse id="x-c" cx="520" cy="660" rx="90" ry="160" fill="url(#x-cme)"/>
      <circle cx="1500" cy="660" r="130" fill="url(#x-earth)"/>
      <path id="x-aur1" d="M1405 560 Q1500 520 1595 560" stroke="#6ee7a8" stroke-width="12" fill="none" stroke-linecap="round"/>
      <path id="x-aur2" d="M1405 760 Q1500 800 1595 760" stroke="#6ee7a8" stroke-width="12" fill="none" stroke-linecap="round"/>
    </svg>
    <div class="lab" id="x-l1" style="left:1660px;top:520px;color:#6ee7a8">HIGH<br>LATITUDES</div>
    <div class="lab" id="x-l2" style="left:120px;top:900px;color:#e8eef6">Forecasters usually get <span style="color:#f2b544">hours, sometimes days</span>, of warning</div>
    <div class="src" id="x-s" style="left:auto;right:120px">Reference: NOAA Space Weather Prediction Center</div>""",
    fade_up("#x-k", 0.1) + fade_up("#x-h", 0.4, 0.8) + fade_up("#x-s", 1.0) + """
    tl.fromTo(q('#x-glow'),{scale:0.9,transformOrigin:'50% 50%'},{scale:1.08,duration:1.5,yoyo:true,repeat:7,ease:'sine.inOut'},0);
    tl.fromTo(q('#x-c'),{x:0,opacity:0,scaleX:0.6,transformOrigin:'50% 50%'},{x:820,opacity:1,scaleX:1.4,duration:2.6,ease:'power1.in'},0.8);
    tl.to(q('#x-c'),{opacity:0,duration:0.4},3.3);
    tl.fromTo([q('#x-aur1'),q('#x-aur2')],{opacity:0},{opacity:1,duration:0.4,stagger:0.1},3.2);
    tl.to([q('#x-aur1'),q('#x-aur2')],{opacity:0.5,duration:0.6,yoyo:true,repeat:7},3.7);
    tl.fromTo(q('#x-l1'),{opacity:0},{opacity:1,duration:0.4},3.4);
    tl.fromTo(q('#x-l2'),{opacity:0,y:20},{opacity:1,y:0,duration:0.5},5.0);
""")))

# 12.02 — 72-hour kit (cues: water .25, food 4.96, flashlight 9.3, battery 11.53, charged 14.05, first 16.56, cash 20.19)
IC = {
 "water": '<rect x="38" y="30" width="44" height="80" rx="14"/><rect x="48" y="14" width="24" height="16" rx="4"/><path d="M38 62 H82"/>',
 "food": '<ellipse cx="60" cy="34" rx="34" ry="12"/><path d="M26 34 V96 A34 12 0 0 0 94 96 V34"/><path d="M26 62 A34 12 0 0 0 94 62"/>',
 "flash": '<rect x="20" y="52" width="56" height="26" rx="6"/><path d="M76 46 L98 36 V94 L76 84 Z"/><path d="M104 50 L118 44 M104 65 H120 M104 80 L118 86"/>',
 "batt": '<rect x="22" y="40" width="70" height="40" rx="6"/><rect x="92" y="52" width="8" height="16" rx="2"/><path d="M40 60 H56 M48 52 V68"/>',
 "radio": '<rect x="18" y="44" width="84" height="56" rx="8"/><circle cx="44" cy="72" r="14"/><path d="M68 62 H90 M68 74 H90 M68 86 H90 M30 44 L80 16"/>',
 "power": '<rect x="34" y="18" width="52" height="86" rx="10"/><path d="M64 38 L50 64 H66 L56 88"/>',
 "aid": '<rect x="18" y="34" width="84" height="66" rx="10"/><path d="M48 34 V24 H72 V34"/><path d="M60 50 V84 M43 67 H77"/>',
 "meds": '<rect x="22" y="44" width="76" height="32" rx="16" transform="rotate(-30 60 60)"/><path d="M60 38 L60 82" transform="rotate(-30 60 60)"/>',
 "cash": '<rect x="14" y="36" width="92" height="50" rx="6"/><circle cx="60" cy="61" r="13"/><path d="M26 48 V74 M94 48 V74"/>',
}
kit = [("water", "Water", "≈1 gallon / 4 L per person per day", 0.25), ("food", "Food", "No cooking or fridge needed", 4.96),
       ("flash", "Flashlight", "Safer than candles", 9.3), ("batt", "Spare batteries", "For light and radio", 9.9),
       ("radio", "Radio", "Battery or hand-crank", 11.53), ("power", "Power bank", "Fully charged", 14.05),
       ("aid", "First aid kit", "", 16.56), ("meds", "Medicines", "Any you depend on", 17.4), ("cash", "Cash", "Small notes", 20.19)]
tiles = ""
for i, (k, t, sub, cue) in enumerate(kit):
    x, y = 150 + (i % 3) * 560, 250 + (i // 3) * 255
    tiles += (f'<div class="tile" id="y-t{i}" style="left:{x}px;top:{y}px"><svg width="120" height="120" viewBox="0 0 120 120" class="ic">{IC[k]}</svg>'
              f'<div class="tt">{t}</div><div class="ts">{sub}</div></div>')
S.append(("12.02", "s1202", 21.7, scene("s1202", 21.7, """
#root .tile{position:absolute;width:520px;height:220px;border-radius:18px;background:#101b2e;border:2px solid #22344f}
#root .ic{position:absolute;left:28px;top:50px;fill:none;stroke:#f2b544;stroke-width:6;stroke-linejoin:round;stroke-linecap:round}
#root .tt{position:absolute;left:170px;top:62px;font:700 40px Inter;color:#fff}
#root .ts{position:absolute;left:170px;top:116px;width:330px;font:400 28px/1.25 Inter;color:#9fb3cc}""", f"""
    <div class="kick amber" id="y-k">Your 72-hour kit</div>
    <div class="src" id="y-s" style="left:auto;right:120px">Guidance: Ready.gov (FEMA) · UK Prepare</div>
    {tiles}""",
    fade_up("#y-k", 0.0) + fade_up("#y-s", 0.6) + "\n".join(
        f"tl.fromTo(q('#y-t{i}'),{{opacity:0,y:24,scale:0.96}},{{opacity:1,y:0,scale:1,duration:0.45,ease:'power3.out'}},{max(0.1, cue - 0.15)});"
        f"tl.fromTo(q('#y-t{i}'),{{borderColor:'#f2b544'}},{{borderColor:'#22344f',duration:1.4}},{cue + 0.3});"
        for i, (k, t, sub, cue) in enumerate(kit)))))


def main():
    os.makedirs(COMP, exist_ok=True)
    for f in os.listdir(COMP):
        if f.endswith(".html"):
            os.remove(os.path.join(COMP, f))
    t = 0.0
    hosts, manifest = [], []
    for slot, sid, dur, html in S:
        open(os.path.join(COMP, f"{sid}.html"), "w").write(html)
        hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                     f'data-start="{t:.3f}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" '
                     f'data-width="1920" data-height="1080"></div>')
        manifest.append({"slot": slot, "id": sid, "start": round(t, 3), "duration": dur})
        t += dur
    index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script src="assets/geo.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b1220; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{t:.3f}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    open(os.path.join(PRJ, "index.html"), "w").write(index)
    json.dump(manifest, open(os.path.join(PRJ, "scenes.json"), "w"), indent=1)
    print(f"{len(S)} scenes, {t:.1f}s total")


if __name__ == "__main__":
    main()
