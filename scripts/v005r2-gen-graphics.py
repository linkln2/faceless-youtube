#!/usr/bin/env python3
"""Revision-2 motion graphics (HyperFrames project in revision-2-world-went-dark/animations).

Reuses v005 scenes (with "simulation" wording changed to "fictional scenario") and adds new
scenes for the visitors / war / tsunami chapters. Every scene's duration and internal cue
times come from production/plan.json and captions/words.json of the revision, so animations
land on the spoken words.
Usage: python3 scripts/v005r2-gen-graphics.py
"""
import importlib.util, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "videos", "v005-november-17-blackout", "revision-2-world-went-dark")
PRJ = os.path.join(R, "animations")
COMP = os.path.join(PRJ, "compositions")

spec = importlib.util.spec_from_file_location("g1", os.path.join(ROOT, "scripts", "v005-gen-graphics.py"))
g1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(g1)
scene, fade_up, rule, MAP_JS, GLOW = g1.scene, g1.fade_up, g1.rule, g1.MAP_JS, g1.GLOW_DEFS

plan = json.load(open(os.path.join(R, "production", "plan.json")))["shots"]
words = json.load(open(os.path.join(R, "captions", "words.json")))


def shot(name):
    for s in plan:
        p = s["piece"]
        if p.startswith("g:") and p[2:].split("@")[0].split(":")[0] == name:
            src_in = next((float(o[3:]) for o in p.split("@")[0].split(":")[2:] if o.startswith("in=")), 0.0)
            return s["start"], s["dur"], src_in
    raise SystemExit(f"{name} not in plan")


def w(word, t0, nth=1, default=None):
    """Seconds from t0 to the nth spoken `word` after t0 (for in-scene cues)."""
    for x in words:
        if x["start"] >= t0 - 0.05 and x["w"].strip(".,?!:;—\"'").lower() == word.lower():
            nth -= 1
            if nth == 0:
                return round(x["start"] - t0, 2)
    if default is None:
        raise SystemExit(f"word {word} after {t0} not found")
    return default


REUSE = {"s0104": "gfx_01.04", "s0201": "gfx_02.01", "s0206": "gfx_02.06", "s0106": "gfx_01.06", "s0401": "gfx_04.01",
         "s0901": "gfx_09.01", "s1101": "gfx_11.01", "s1103": "gfx_11.03", "s1104": "gfx_11.04", "s1102": "gfx_11.02",
         "s1002": "gfx_10.02", "s1205": "gfx_12.05"}
WORDING = [("Fictional simulation", "Fictional scenario"), ("Simulation · November 17", "Fictional scenario · November 17"),
           ('>Simulation<', '>Fictional scenario<')]

OUT = []  # (name, html, duration)
by_id = {sid: html for (_, sid, _, html) in g1.S}
for sid, name in REUSE.items():
    st, dur, src_in = shot(name)
    html = by_id[sid]
    for a, b in WORDING:
        html = html.replace(a, b)
    OUT.append((name, html, round(src_in + dur + 0.4, 2)))

# ---------- new scenes ----------
def r2title():
    st, dur, _ = shot("r2title")
    return scene("r2title", dur, """
#root .big{position:absolute;left:0;right:0;top:330px;text-align:center;font:900 112px/1.02 Inter;letter-spacing:.01em;color:#fff}
#root .k{position:absolute;left:0;right:0;top:270px;text-align:center;font:700 30px Inter;letter-spacing:.3em;color:#f2b544}
#root .sub{position:absolute;left:0;right:0;top:600px;text-align:center;font:500 34px Inter;color:#c9d6e6}
#root .sub2{position:absolute;left:0;right:0;top:656px;text-align:center;font:400 30px Inter;color:#8aa0b8}""", """
    <div class="k" id="t-k">NOVEMBER 17, 2026</div>
    <div class="big" id="t-b">THE DAY THE WORLD<br>WENT DARK</div>
    <div class="sub" id="t-s">A fictional scenario</div>
    <div class="sub2" id="t-s2">The blackout follows how real grids fail · everything else is imagined</div>""",
        "tl.fromTo(q('#t-b'),{opacity:0,scale:1.06},{opacity:1,scale:1,duration:1.6,ease:'power2.out'},0.1);"
        + fade_up("#t-k", 0.4) + fade_up("#t-s", 1.2) + fade_up("#t-s2", 1.8)
        + f"tl.fromTo(q('#t-b'),{{scale:1}},{{scale:1.04,duration:{dur - 2},ease:'none'}},1.7);"), dur


def r2visitors():
    st, dur, _ = shot("r2visitors")
    cues = [w("new", st, default=0.6), w("london", st, default=1.6), w("tokyo", st, default=2.6)]
    return scene("r2visitors", dur, """
#root svg{position:absolute;inset:0}
#root .lab{position:absolute;font:700 28px Inter;letter-spacing:.1em;color:#fff;text-shadow:0 2px 10px #000;white-space:nowrap}
#root .ring{position:absolute;width:70px;height:70px;margin:-35px 0 0 -35px;border:4px solid #f2b544;border-radius:50%}""", f"""
    <svg id="v-map" width="1920" height="1080" viewBox="0 0 1920 1080">{GLOW.replace("SID", "r2v")}</svg>
    <div class="kick amber" id="v-k">Fictional scenario · unidentified objects</div>
    <div class="ring" id="v-r0"></div><div class="ring" id="v-r1"></div><div class="ring" id="v-r2"></div>
    <div class="lab" id="v-l0">NEW YORK</div><div class="lab" id="v-l1">LONDON</div><div class="lab" id="v-l2">TOKYO</div>""",
        MAP_JS + f"""
    buildMap(q('#v-map'),{{lights:false,land:'#0e1828',stroke:'#1c2c45'}});
    var C=['New York','London','Tokyo'], G=window.GEO;
    C.forEach(function(n,i){{var c=G.cities[n];q('#v-r'+i).style.left=c[0]+'px';q('#v-r'+i).style.top=c[1]+'px';
      q('#v-l'+i).style.left=(c[0]+(i==2?-150:30))+'px';q('#v-l'+i).style.top=(c[1]-60)+'px';}});
    tl.fromTo(q('#v-map'),{{opacity:0}},{{opacity:1,duration:0.6}},0);""" + fade_up("#v-k", 0.2) + "".join(
            f"tl.fromTo(q('#v-r{i}'),{{opacity:0,scale:2.5}},{{opacity:1,scale:1,duration:0.5,ease:'power3.out'}},{c});"
            f"tl.fromTo(q('#v-l{i}'),{{opacity:0}},{{opacity:1,duration:0.4}},{c + 0.2});"
            f"tl.to(q('#v-r{i}'),{{scale:1.35,duration:0.8,yoyo:true,repeat:{int(dur)},ease:'sine.inOut'}},{c + 0.5});"
            for i, c in enumerate(cues))), dur


def r2warn():
    st, dur, _ = shot("r2warn")
    return scene("r2warn", dur, """
#root svg{position:absolute;left:560px;top:150px}
#root .t{position:absolute;left:1260px;top:420px;font:900 64px Inter;color:#ff6b5e;letter-spacing:.04em}
#root .u{position:absolute;left:1262px;top:600px;font:700 30px 'JetBrains Mono',monospace;color:#f2b544}""", """
    <div class="kick amber" id="r-k">Fictional scenario · early-warning display</div>
    <svg width="800" height="800" viewBox="-400 -400 800 800">
      <circle r="380" fill="#06140f" stroke="#1f5a40" stroke-width="3"/><circle r="260" fill="none" stroke="#1f5a40" stroke-width="2"/>
      <circle r="140" fill="none" stroke="#1f5a40" stroke-width="2"/><path d="M-380 0H380M0 -380V380" stroke="#1f5a40" stroke-width="2"/>
      <g id="r-sw"><path d="M0 0 L0 -380 A380 380 0 0 1 120 -360 Z" fill="#3cff9a" opacity=".25"/><path d="M0 0 L0 -380" stroke="#3cff9a" stroke-width="4"/></g>
      <circle id="r-b1" cx="150" cy="-210" r="11" fill="#ff6b5e"/><circle id="r-b2" cx="190" cy="-160" r="11" fill="#ff6b5e"/>
      <circle id="r-b3" cx="120" cy="-250" r="11" fill="#ff6b5e"/>
    </svg>
    <div class="t" id="r-t">LAUNCH<br>DETECTED?</div><div class="u" id="r-u">UNCONFIRMED</div>""",
        fade_up("#r-k", 0.1) + f"""
    tl.fromTo(q('#r-sw'),{{rotation:0,svgOrigin:'0 0'}},{{rotation:{int(dur * 140)},svgOrigin:'0 0',duration:{dur},ease:'none'}},0);
    ['#r-b1','#r-b2','#r-b3'].forEach(function(s,i){{tl.fromTo(q(s),{{opacity:0,scale:0,svgOrigin:'0 0'}},{{opacity:1,scale:1,duration:0.2}},0.8+i*0.5);}});
    tl.fromTo(q('#r-t'),{{opacity:0}},{{opacity:1,duration:0.15,repeat:5,yoyo:true}},1.6);
    tl.to(q('#r-t'),{{opacity:1,duration:0.1}},3.3);""" + fade_up("#r-u", 2.2)), dur


def r2petrov():
    st, dur, _ = shot("r2petrov")
    c1, c2 = w("1983", st, default=1.5), w("duty", st, default=7.5)
    return scene("r2petrov", dur, "", f"""
    <div class="kick green" id="p-k">Real event · September 26, 1983</div>
    <div class="h1" id="p-h">Stanislav Petrov</div>
    <div class="rule" id="p-r" style="top:290px;width:420px;background:#6ee7a8"></div>
    <div class="body" id="p-1" style="left:124px;top:340px;max-width:1500px;color:#e8eef6">Soviet early-warning satellites reported U.S. missile launches.</div>
    <div class="body" id="p-2" style="left:124px;top:420px;max-width:1500px">The duty officer, Lt. Col. Petrov, judged it a false alarm — and he was right.</div>
    <div class="body" id="p-3" style="left:124px;top:500px;max-width:1500px;color:#8aa0b8">Cause: sunlight on high-altitude clouds, read by the Oko system as rocket exhaust.</div>
    <div class="src" id="p-s">Source: Encyclopaedia Britannica, "Stanislav Petrov"; APS News, 2026</div>""",
        fade_up("#p-k", 0.2) + fade_up("#p-h", 0.5, 0.8) + rule("#p-r", 1.0) + fade_up("#p-1", max(1.2, c1))
        + fade_up("#p-2", max(3.0, c2)) + fade_up("#p-3", max(4.5, c2 + 1.8)) + fade_up("#p-s", 1.2)), dur


def r2effects():
    st, dur, _ = shot("r2effects")
    cs = [w("blast", st, default=2), w("heat", st, default=3.5), w("radiation", st, default=4.5), w("fallout", st, default=6)]
    rings = [("Blast wave", "#e8eef6", 320), ("Intense heat", "#f2b544", 250), ("Radiation", "#ff6b5e", 175), ("Radioactive fallout", "#9fb3cc", 0)]
    html = """
    <div class="kick" id="e-k">The physics (real) · nuclear detonation effects</div>
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style="position:absolute;inset:0">
      <circle id="e-c3" cx="620" cy="600" r="320" fill="none" stroke="#e8eef6" stroke-width="4" stroke-dasharray="14 12"/>
      <circle id="e-c2" cx="620" cy="600" r="250" fill="none" stroke="#f2b544" stroke-width="6"/>
      <circle id="e-c1" cx="620" cy="600" r="175" fill="none" stroke="#ff6b5e" stroke-width="6"/>
      <circle cx="620" cy="600" r="30" fill="#fff4d6"/>
      <path id="e-fall" d="M620 620 C 860 700 1100 830 1420 870 L1420 990 C1100 960 860 840 620 680 Z" fill="#9fb3cc" opacity=".25"/>
    </svg>""" + "".join(
        f'<div class="h2" id="e-t{i}" style="left:1120px;top:{300 + i * 95}px;font-size:46px;color:{c}">{t}</div>' for i, (t, c, r) in enumerate(rings)) + """
    <div class="src" id="e-s" style="left:auto;right:120px">Reference: Ready.gov — Nuclear Explosion; CDC Radiation Emergencies</div>"""
    js = fade_up("#e-k", 0.1) + fade_up("#e-s", 0.8)
    for i, (sel, c) in enumerate([("#e-c3", cs[0]), ("#e-c2", cs[1]), ("#e-c1", cs[2]), ("#e-fall", cs[3])]):
        js += f"tl.fromTo(q('{sel}'),{{opacity:0,scale:0.4,svgOrigin:'620 600'}},{{opacity:1,scale:1,svgOrigin:'620 600',duration:0.7,ease:'power3.out'}},{c});"
        js += f"tl.fromTo(q('#e-t{i}'),{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.4}},{c});"
    js += "tl.fromTo(q('#e-fall'),{x:0},{x:120,duration:4,ease:'none'}," + str(cs[3] + 0.6) + ");"
    return scene("r2effects", dur, "", html, js), dur


def r2emp():
    st, dur, _ = shot("r2emp")
    c_pulse, c_1962, c_street = w("electromagnetic", st, default=2), w("1962", st, default=7), w("streetlights", st, default=13)
    return scene("r2emp", dur, """
#root svg{position:absolute;inset:0}
#root .lab{position:absolute;font:700 30px Inter;color:#fff;white-space:nowrap;text-shadow:0 2px 8px #000}""", f"""
    <svg id="m-svg" width="1920" height="1080" viewBox="0 0 1920 1080">
      <path d="M-100 1000 Q 960 760 2020 1000 L2020 1080 L-100 1080 Z" fill="#12233b"/>
      <path d="M-100 1000 Q 960 760 2020 1000" fill="none" stroke="#5cc8e8" stroke-width="4"/>
      <circle id="m-burst" cx="1250" cy="330" r="22" fill="#fff4d6"/>
      <g id="m-rings" fill="none" stroke="#f2b544" stroke-width="5">
        <circle cx="1250" cy="330" r="120"/><circle cx="1250" cy="330" r="260"/><circle cx="1250" cy="330" r="420"/></g>
      <path id="m-alt" d="M1250 360 L1250 880" stroke="#8aa0b8" stroke-width="3" stroke-dasharray="10 10"/>
    </svg>
    <div class="kick amber" id="m-k">Electromagnetic pulse · real history</div>
    <div class="lab" id="m-l1" style="left:1280px;top:590px">≈400 km above the Pacific</div>
    <div class="h2" id="m-t" style="left:120px;top:170px;font-size:60px">Starfish Prime · July 9, 1962</div>
    <div class="body" id="m-b" style="left:124px;top:250px;max-width:900px">U.S. high-altitude nuclear test. Its pulse knocked out streetlights in Hawaii — about 1,445 km (900 miles) away.</div>
    <div class="src" id="m-s" style="left:auto;right:120px">Reference: U.S. test records summarized in "Starfish Prime" (encyclopedic sources)</div>
    <svg id="m-map" width="1920" height="1080" viewBox="60 470 220 124" style="position:absolute;left:1240px;top:640px;width:560px;height:316px;border:2px solid #2b4466;border-radius:10px;background:#0b1626"></svg>""",
        MAP_JS + f"""
    buildMap(q('#m-map'),{{lights:false,land:'#2a3f5e',stroke:'#3b5578'}});
    var E=window.GEO.extra, ns='http://www.w3.org/2000/svg', mm=q('#m-map');
    function dot(p,c,r){{var e=document.createElementNS(ns,'circle');e.setAttribute('cx',p[0]);e.setAttribute('cy',p[1]);e.setAttribute('r',r);e.setAttribute('fill',c);mm.appendChild(e);return e;}}
    var j=dot(E['Johnston Atoll'],'#f2b544',3.2), h=dot(E['Honolulu'],'#5cc8e8',3.2);
    var ln=document.createElementNS(ns,'line');ln.setAttribute('x1',E['Johnston Atoll'][0]);ln.setAttribute('y1',E['Johnston Atoll'][1]);
    ln.setAttribute('x2',E['Honolulu'][0]);ln.setAttribute('y2',E['Honolulu'][1]);ln.setAttribute('stroke','#fff');ln.setAttribute('stroke-width','0.8');ln.setAttribute('stroke-dasharray','2 2');mm.appendChild(ln);
    function txt(p,s,dx,dy){{var t=document.createElementNS(ns,'text');t.setAttribute('x',p[0]+dx);t.setAttribute('y',p[1]+dy);t.setAttribute('fill','#fff');t.setAttribute('font-size','11');t.setAttribute('font-family','Inter');t.setAttribute('font-weight','700');t.textContent=s;mm.appendChild(t);return t;}}
    txt(E['Johnston Atoll'],'Johnston Atoll',-40,16); txt(E['Honolulu'],'Hawaii',6,-6); txt([128,548],'≈1,445 km',0,0);
    """ + fade_up("#m-k", 0.1) + f"""
    tl.fromTo(q('#m-burst'),{{scale:0,svgOrigin:'1250 330'}},{{scale:1,svgOrigin:'1250 330',duration:0.3}},{c_pulse});
    tl.fromTo(q('#m-rings').children,{{scale:0.2,opacity:1,svgOrigin:'1250 330'}},{{scale:2.2,opacity:0,svgOrigin:'1250 330',duration:2.4,stagger:0.5,repeat:3,ease:'power1.out'}},{c_pulse + 0.2});
    tl.fromTo(q('#m-alt'),{{opacity:0}},{{opacity:1,duration:0.5}},{c_pulse + 0.6});
    tl.fromTo(q('#m-l1'),{{opacity:0}},{{opacity:1,duration:0.5}},{c_pulse + 0.8});""" + fade_up("#m-t", c_1962) + fade_up("#m-b", c_1962 + 1.0)
        + f"tl.fromTo(q('#m-map'),{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.6}},{min(c_street, dur - 4)});" + fade_up("#m-s", c_1962)), dur


def r2cascadia():
    st, dur, _ = shot("r2cascadia")
    c_1700, c_japan = w("1700", st, default=9), w("japan", st, default=14)
    c_cas = w("cascadia", st, default=1.0)
    return scene("r2cascadia", dur, """
#root .lab{position:absolute;font:700 28px Inter;color:#fff;white-space:nowrap;text-shadow:0 2px 8px #000}""", f"""
    <svg id="c-map" width="1920" height="1080" viewBox="300 330 220 124" style="position:absolute;inset:0"></svg>
    <div class="kick" id="c-k">Real geology · Pacific Northwest</div>
    <div class="h2" id="c-o" style="left:120px;top:170px;font-size:56px">Two days later · the Pacific Northwest coast</div>
    <div class="h2" id="c-t" style="left:120px;top:170px;font-size:56px">Cascadia Subduction Zone</div>
    <div class="body" id="c-b" style="left:124px;top:245px;max-width:760px">About 1,000 km (600 miles) of fault, from northern California to Vancouver Island.</div>
    <div class="h2" id="c-t2" style="left:120px;top:880px;font-size:46px;color:#f2b544">January 26, 1700 · magnitude ~9 · tsunami reached Japan ≈10 hours later</div>
    <div class="src" id="c-s" style="left:auto;right:120px">Sources: USGS; Atwater et al., "The Orphan Tsunami of 1700"</div>""",
        MAP_JS + f"""
    var svg=q('#c-map'); buildMap(svg,{{lights:false,land:'#1b2c45',stroke:'#3b5578'}});
    var E=window.GEO.extra, ns='http://www.w3.org/2000/svg';
    var pts=['fault0','fault1','fault2','fault3','fault4','fault5','fault6'].map(function(k){{return E[k].join(',');}}).join(' ');
    var f=document.createElementNS(ns,'polyline');f.setAttribute('points',pts);f.setAttribute('fill','none');f.setAttribute('stroke','#ff6b5e');
    f.setAttribute('stroke-width','1.6');f.setAttribute('stroke-dasharray','300');f.setAttribute('stroke-dashoffset','300');svg.appendChild(f);
    ['Seattle','Portland'].forEach(function(n){{var p=E[n];var c=document.createElementNS(ns,'circle');c.setAttribute('cx',p[0]);c.setAttribute('cy',p[1]);c.setAttribute('r',1.2);c.setAttribute('fill','#fff');svg.appendChild(c);
      var t=document.createElementNS(ns,'text');t.setAttribute('x',p[0]+2);t.setAttribute('y',p[1]+1);t.setAttribute('fill','#fff');t.setAttribute('font-size','3.6');t.setAttribute('font-family','Inter');t.textContent=n;svg.appendChild(t);}});
    var J=E['Japan coast (Miyako)'], S=E['fault3'];
    var arc=document.createElementNS(ns,'path');arc.setAttribute('d','M'+S[0]+' '+S[1]+' Q 960 250 '+J[0]+' '+J[1]);arc.setAttribute('fill','none');
    arc.setAttribute('stroke','#f2b544');arc.setAttribute('stroke-width','3');arc.setAttribute('stroke-dasharray','6000');arc.setAttribute('stroke-dashoffset','6000');svg.appendChild(arc);
    tl.fromTo(svg,{{opacity:0}},{{opacity:1,duration:0.8}},0);""" + fade_up("#c-k", 0.2) + fade_up("#c-o", 0.5) + f"tl.to(q('#c-o'),{{opacity:0,duration:0.4}},{c_cas - 0.3});" + fade_up("#c-t", c_cas) + fade_up("#c-b", c_cas + 0.9) + f"""
    tl.fromTo(svg,{{attr:{{viewBox:'330 355 130 73'}}}},{{attr:{{viewBox:'300 330 220 124'}},duration:{max(2.0, c_cas)},ease:'power1.inOut'}},0);
    tl.to(f,{{attr:{{'stroke-dashoffset':0}},duration:2.2,ease:'power2.inOut'}},{c_cas + 0.3});
    tl.to(svg,{{attr:{{viewBox:'0 120 1920 1080'}},duration:2.4,ease:'power2.inOut'}},{c_1700});
    tl.to([q('#c-t'),q('#c-b')],{{opacity:0,duration:0.4}},{c_1700});
    tl.to(f,{{attr:{{'stroke-width':6}},duration:2.4}},{c_1700});
    tl.to(arc,{{attr:{{'stroke-dashoffset':0}},duration:3.0,ease:'power1.inOut'}},{max(c_1700 + 1.6, c_japan - 2.5)});""" + fade_up("#c-t2", c_1700 + 0.6) + fade_up("#c-s", 1.0)), dur


def r2speed():
    st, dur, _ = shot("r2speed")
    c_wash, c_first = w("along", st, default=10), w("first", st, nth=2, default=16)
    return scene("r2speed", dur, """
#root svg{position:absolute;inset:0}
#root .lab{position:absolute;font:700 34px Inter;color:#fff;white-space:nowrap}""", """
    <svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <path d="M0 520 H1920 V1080 H0 Z" fill="#0f2a46"/>
      <path d="M0 1000 L1100 1000 Q1450 990 1600 760 L1920 600 L1920 1080 L0 1080 Z" fill="#2a2a24"/>
      <path id="s-w1" d="M-600 520 Q-300 480 0 520" fill="none" stroke="#5cc8e8" stroke-width="8"/>
      <path id="s-w2" d="M0 520 Q60 430 120 520" fill="none" stroke="#ff6b5e" stroke-width="10" opacity="0"/>
    </svg>
    <div class="kick" id="s-k">How a tsunami travels (real physics)</div>
    <div class="lab" id="s-l1" style="left:180px;top:420px">Deep ocean: faster than 500 mph — as fast as a jet</div>
    <div class="lab" id="s-l2" style="left:1150px;top:330px;color:#ff6b5e">Near shore: slows down and grows</div>
    <div class="h2" id="s-t1" style="left:120px;top:170px;font-size:52px;color:#f2b544">Washington's outer coast: first waves in ≈15 minutes (models)</div>
    <div class="h2" id="s-t2" style="left:120px;top:250px;font-size:44px">The first wave is often not the largest</div>
    <div class="src" id="s-s" style="left:auto;right:120px">Sources: NOAA; Washington State DNR tsunami simulations</div>""",
        fade_up("#s-k", 0.1) + fade_up("#s-s", 0.6) + f"""
    tl.fromTo(q('#s-w1'),{{x:0}},{{x:1700,duration:4.5,ease:'none'}},0.4);
    tl.fromTo(q('#s-l1'),{{opacity:0}},{{opacity:1,duration:0.5}},0.8);
    tl.to(q('#s-w1'),{{opacity:0,duration:0.3}},4.6);
    tl.fromTo(q('#s-w2'),{{x:1300,opacity:0,scaleY:0.5,svgOrigin:'60 520'}},{{x:1560,opacity:1,scaleY:2.4,svgOrigin:'60 520',duration:3.2,ease:'power2.in'}},4.6);
    tl.fromTo(q('#s-l2'),{{opacity:0}},{{opacity:1,duration:0.5}},5.4);""" + fade_up("#s-t1", c_wash) + fade_up("#s-t2", c_first)), dur


def r2kit():
    st, dur, _ = shot("r2kit")
    keys = ["water", "food", "flashlight", "spare", "battery", "charged", "first", "medicines", "cash"]
    cues = [w(k, st, default=1.0 + i * 1.6) for i, k in enumerate(keys)]
    html = by_id["s1202"]
    for i, c in enumerate(cues):  # retime each tile to the new narration
        old = g1.kit[i][3]
        html = html.replace(f"tl.fromTo(q('#y-t{i}'),{{opacity:0,y:24,scale:0.96}},{{opacity:1,y:0,scale:1,duration:0.45,ease:'power3.out'}},{max(0.1, old - 0.15)});",
                            f"tl.fromTo(q('#y-t{i}'),{{opacity:0,y:24,scale:0.96}},{{opacity:1,y:0,scale:1,duration:0.45,ease:'power3.out'}},{max(0.1, c - 0.15)});")
        html = html.replace(f"tl.fromTo(q('#y-t{i}'),{{borderColor:'#f2b544'}},{{borderColor:'#22344f',duration:1.4}},{old + 0.3});",
                            f"tl.fromTo(q('#y-t{i}'),{{borderColor:'#f2b544'}},{{borderColor:'#22344f',duration:1.4}},{c + 0.3});")
    return html.replace('data-composition-id="s1202"', 'data-composition-id="r2kit"').replace('window.__timelines["s1202"]', 'window.__timelines["r2kit"]').replace(
        "[data-composition-id=\"s1202\"]", "[data-composition-id=\"r2kit\"]"), dur


def r2lights():
    st, dur, _ = shot("r2lights")
    dots = "".join(f'<div class="lt" id="l-d{i}" style="left:{x}px;top:{y}px"></div>' for i, (x, y) in enumerate(
        [(620, 300), (700, 330), (780, 360), (860, 390), (940, 420), (540, 330), (460, 360), (380, 390), (300, 420)]))
    return scene("r2lights", dur, """
#root .bg{position:absolute;inset:-40px;background:url(assets/n14b.png) center/cover}
#root .lt{position:absolute;width:16px;height:16px;margin:-8px;border-radius:50%;background:#fff6e0;
 box-shadow:0 0 18px 6px rgba(255,220,160,.85),0 0 60px 20px rgba(160,200,255,.35)}""", f"""
    <div class="bg" id="l-bg"></div>{dots}
    <div class="kick amber" id="l-k">Fictional scenario</div>""", f"""
    tl.fromTo(q('#l-bg'),{{scale:1.0}},{{scale:1.08,duration:{dur},ease:'none'}},0);""" + fade_up("#l-k", 0.2) + "".join(
        f"tl.fromTo(q('#l-d{i}'),{{opacity:0,x:-260,y:40}},{{opacity:1,x:{220 + i * 6},y:-30,duration:{dur - 0.4},ease:'none'}},{0.3 + i * 0.12});"
        for i in range(9))), dur


def r2radar():
    st, dur, _ = shot("r2radar")
    blips = "".join(f'<circle class="bp" id="d-b{i}" cx="{x}" cy="{y}" r="10"/>' for i, (x, y) in enumerate(
        [(140, -200), (-180, -120), (220, 60), (-90, 210), (60, -300), (-260, 40), (300, -80), (-40, 120), (180, 240), (-200, -260), (100, 20), (-310, 180)]))
    return scene("r2radar", dur, """
#root svg{position:absolute;left:180px;top:150px}#root .bp{fill:#f2b544}
#root .t{position:absolute;left:1060px;top:360px;font:900 60px Inter;color:#f2b544;letter-spacing:.03em}
#root .n{position:absolute;left:1064px;top:450px;font:700 120px 'JetBrains Mono',monospace;color:#fff}
#root .u{position:absolute;left:1066px;top:610px;font:700 30px Inter;letter-spacing:.14em;color:#ff6b5e}""", f"""
    <div class="kick amber" id="d-k">Fictional scenario · air-defense radar on backup power</div>
    <svg width="800" height="800" viewBox="-400 -400 800 800">
      <circle r="380" fill="#06140f" stroke="#1f5a40" stroke-width="3"/><circle r="260" fill="none" stroke="#1f5a40" stroke-width="2"/>
      <circle r="140" fill="none" stroke="#1f5a40" stroke-width="2"/><path d="M-380 0H380M0 -380V380" stroke="#1f5a40" stroke-width="2"/>
      <g id="d-sw"><path d="M0 0 L0 -380 A380 380 0 0 1 120 -360 Z" fill="#3cff9a" opacity=".25"/><path d="M0 0 L0 -380" stroke="#3cff9a" stroke-width="4"/></g>
      {blips}
    </svg>
    <div class="t" id="d-t">UNKNOWN CONTACTS</div><div class="n" id="d-n">0</div><div class="u" id="d-u">INTENT: UNKNOWN</div>""",
        fade_up("#d-k", 0.1) + f"""
    tl.fromTo(q('#d-sw'),{{rotation:0,svgOrigin:'0 0'}},{{rotation:{int(dur * 120)},svgOrigin:'0 0',duration:{dur},ease:'none'}},0);
    var bs=qa('.bp'); for(var i=0;i<bs.length;i++){{tl.fromTo(bs[i],{{opacity:0,scale:0,svgOrigin:'0 0'}},{{opacity:1,scale:1,duration:0.2}},0.6+i*0.55);}}
    var o={{v:0}}; tl.to(o,{{v:12,duration:{min(7.0, dur - 1.5)},ease:'none',onUpdate:function(){{q('#d-n').textContent=Math.round(o.v);}}}},0.6);""" + fade_up("#d-t", 0.5) + fade_up("#d-u", 2.0)), dur


def r2radio():
    st, dur, _ = shot("r2radio")
    return scene("r2radio", dur, """
#root .dial{position:absolute;left:220px;top:380px;width:1480px;height:120px;border:3px solid #3b5578;border-radius:12px;background:#0d1828}
#root .tick{position:absolute;top:400px;width:3px;height:30px;background:#3b5578}
#root .ptr{position:absolute;left:300px;top:370px;width:6px;height:140px;background:#ff6b5e;border-radius:3px}
#root .fq{position:absolute;left:0;right:0;top:560px;text-align:center;font:700 64px 'JetBrains Mono',monospace;color:#fff}
#root .ok{position:absolute;left:0;right:0;top:680px;text-align:center;font:900 54px Inter;letter-spacing:.08em;color:#6ee7a8}
#root svg{position:absolute;left:220px;top:780px}""", """
    <div class="kick amber" id="o-k">Fictional scenario · shortwave link, no grid required</div>
    <div class="dial"></div>""" + "".join(f'<div class="tick" style="left:{240 + i * 72}px"></div>' for i in range(20)) + """
    <div class="ptr" id="o-p"></div>
    <div class="fq" id="o-f">SEARCHING…</div>
    <div class="ok" id="o-ok">CONTACT ESTABLISHED</div>
    <svg width="1480" height="140" viewBox="0 0 1480 140"><path id="o-w" d="M0 70 Q 20 10 40 70 T 80 70 T 120 70 T 160 70 T 200 70 T 240 70 T 280 70 T 320 70 T 360 70 T 400 70 T 440 70 T 480 70 T 520 70 T 560 70 T 600 70 T 640 70 T 680 70 T 720 70 T 760 70 T 800 70 T 840 70 T 880 70 T 920 70 T 960 70 T 1000 70 T 1040 70 T 1080 70 T 1120 70 T 1160 70 T 1200 70 T 1240 70 T 1280 70 T 1320 70 T 1360 70 T 1400 70 T 1440 70 T 1480 70" fill="none" stroke="#5cc8e8" stroke-width="4"/></svg>""",
        fade_up("#o-k", 0.1) + f"""
    tl.fromTo(q('#o-p'),{{x:0}},{{x:1100,duration:{min(4.5, dur * 0.5)},ease:'power2.inOut'}},0.3);
    tl.fromTo(q('#o-p'),{{x:1100}},{{x:820,duration:1.2,ease:'power2.out'}},{min(4.8, dur * 0.5 + 0.3)});
    tl.fromTo(q('#o-f'),{{opacity:0}},{{opacity:1,duration:0.3}},0.3);
    tl.to(q('#o-f'),{{opacity:0,duration:0.2}},{min(5.6, dur * 0.6)});
    tl.fromTo(q('#o-w'),{{scaleY:0.1,svgOrigin:'740 70'}},{{scaleY:1,svgOrigin:'740 70',duration:0.6}},{min(5.6, dur * 0.6)});
    tl.fromTo(q('#o-w'),{{x:0}},{{x:-80,duration:{dur},ease:'none'}},0);
    tl.fromTo(q('#o-ok'),{{opacity:0,scale:1.15}},{{opacity:1,scale:1,duration:0.35,ease:'power3.out'}},{min(5.8, dur * 0.62)});"""), dur


def r2quake():
    st, dur, _ = shot("r2quake")
    pts = []
    import math, random as _r
    rr = _r.Random(1700)
    for i in range(0, 1601, 4):
        amp = 6 if i < 300 else (6 + (i - 300) * 0.35 if i < 700 else 150 * math.exp(-(i - 700) / 900) + 20)
        pts.append(f"{i},{150 + rr.uniform(-1, 1) * amp:.1f}")
    path = "M" + " L".join(pts)
    return scene("r2quake", dur, """
#root svg{position:absolute;left:160px;top:330px}
#root .m{position:absolute;left:160px;top:720px;font:700 40px Inter;color:#ff6b5e}""", f"""
    <div class="kick amber" id="q-k">Fictional scenario · the Cascadia fault ruptures</div>
    <svg width="1600" height="300" viewBox="0 0 1600 300"><rect width="1600" height="300" fill="#0d1828" rx="10"/>
      <path id="q-p" d="{path}" fill="none" stroke="#ff6b5e" stroke-width="3" stroke-dasharray="20000" stroke-dashoffset="20000"/></svg>
    <div class="m" id="q-m">Shaking lasts for minutes</div>""",
        fade_up("#q-k", 0.1) + f"""
    tl.to(q('#q-p'),{{attr:{{'stroke-dashoffset':0}},duration:{dur - 0.4},ease:'none'}},0.2);
    tl.fromTo(q('#q-p'),{{x:0}},{{x:3,duration:0.05,repeat:{int(dur * 10)},yoyo:true}},1.0);""" + fade_up("#q-m", 1.5)), dur


def r2recede():
    st, dur, _ = shot("r2recede")
    return scene("r2recede", dur, """
#root svg{position:absolute;inset:0}
#root .lab{position:absolute;font:700 36px Inter;color:#fff}""", """
    <div class="kick amber" id="r-k">Fictional scenario · natural warning sign (real)</div>
    <svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <path d="M0 980 L900 980 Q1250 960 1450 760 L1920 560 L1920 1080 L0 1080 Z" fill="#2a2a24"/>
      <path id="r-sea" d="M0 600 H1520 L1520 1080 H0 Z" fill="#0f2a46"/>
      <path d="M1450 700 L1530 640 L1600 690 L1680 610 L1760 660" fill="none" stroke="#8aa0b8" stroke-width="4"/>
    </svg>
    <div class="lab" id="r-l1" style="left:1150px;top:430px">The sea draws back, exposing the sea floor</div>
    <div class="lab" id="r-l2" style="left:120px;top:250px;color:#f2b544;font-size:44px">A warning: move to high ground immediately</div>""",
        fade_up("#r-k", 0.1) + f"""
    tl.fromTo(q('#r-sea'),{{x:0,y:0}},{{x:-700,y:0,duration:{max(4.0, dur * 0.6)},ease:'power2.inOut'}},0.6);""" + fade_up("#r-l1", 1.6) + fade_up("#r-l2", max(3.0, dur * 0.5))), dur



for fn in (r2title, r2visitors, r2warn, r2petrov, r2effects, r2emp, r2cascadia, r2speed, r2kit, r2lights, r2radar, r2radio, r2quake, r2recede):
    html, dur = fn()
    OUT.append((fn.__name__, html, round(dur + 0.4, 2)))


def main():
    os.makedirs(COMP, exist_ok=True)
    for f in os.listdir(COMP):
        os.remove(os.path.join(COMP, f))
    t, hosts, man = 0.0, [], []
    for name, html, dur in OUT:
        cid = name.replace(".", "_")
        # each scene keeps its own composition id; write it under the file/host id used by the root
        import re
        m = re.search(r'data-composition-id="([^"]+)"', html)
        sid = m.group(1)
        open(os.path.join(COMP, f"{sid}.html"), "w").write(html)
        hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{t:.3f}" '
                     f'data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
        man.append({"name": name, "id": sid, "start": round(t, 3), "duration": dur})
        t += dur
    open(os.path.join(PRJ, "index.html"), "w").write(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script src="assets/geo.js"></script>
    <style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b1220; }}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{t:.3f}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}
    </div>
    <script>window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
  </body>
</html>
""")
    json.dump(man, open(os.path.join(PRJ, "scenes.json"), "w"), indent=1)
    print(len(OUT), "scenes", round(t, 1), "s")


if __name__ == "__main__":
    main()
