#!/usr/bin/env python3
"""Transparent overlays for v005 (rendered as ProRes 4444 MOV with alpha):
  - city location titles (typewriter reveal, lower-left)
  - chapter titles with the simulation time-progression bar (top-left)
Project: videos/v005-november-17-blackout/animations-overlays/
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRJ = os.path.join(ROOT, "videos", "v005-november-17-blackout", "animations-overlays")
COMP = os.path.join(PRJ, "compositions")
DUR = 4.5

CSS = """
#root{position:absolute;inset:0;font-family:Inter,sans-serif;color:#f4efe6}
#root .plate{position:absolute;left:0;width:1100px;background:linear-gradient(90deg,rgba(5,9,18,.72) 0%,rgba(5,9,18,.45) 55%,rgba(5,9,18,0) 100%)}
"""

LOC_CSS = """
#root .plate{top:590px;height:240px}
#root .mk{position:absolute;left:118px;top:632px;width:4px;height:120px;background:#5cc8e8;transform-origin:50% 0}
#root .dot{position:absolute;left:110px;top:618px;width:20px;height:20px;border-radius:50%;border:3px solid #5cc8e8}
#root .city{position:absolute;left:150px;top:632px;font:700 64px Inter;letter-spacing:.06em;white-space:nowrap}
#root .city span{opacity:0}
#root .ctry{position:absolute;left:152px;top:716px;font:500 30px Inter;letter-spacing:.22em;color:#c9d6e6}
#root .acc{position:absolute;left:152px;top:768px;width:420px;height:3px;background:#5cc8e8;transform-origin:0 50%}
#root .tm{position:absolute;left:152px;top:782px;font:400 28px 'JetBrains Mono',monospace;color:#f2b544}
"""

CH_CSS = """
#root .plate{top:60px;height:330px}
#root .cn{position:absolute;left:120px;top:100px;font:700 28px Inter;letter-spacing:.2em;color:#f2b544}
#root .ct{position:absolute;left:116px;top:142px;font:900 72px Inter;letter-spacing:-.01em;color:#fff;white-space:nowrap}
#root .bar{position:absolute;left:120px;top:258px;display:flex;gap:10px}
#root .st{width:168px;padding-top:12px;border-top:5px solid #2b4466;font:700 22px Inter;letter-spacing:.08em;color:#6b809c}
#root .st.on{border-color:#f2b544;color:#f2b544}#root .st.done{border-color:#7a6a3a;color:#8a7d5a}
"""
STAGES = ["10 MIN", "1 HOUR", "FIRST NIGHT", "24 HOURS", "72 HOURS"]


def loc(sid, city, country, sub):
    letters = "".join(f"<span>{c if c != ' ' else '&nbsp;'}</span>" for c in city)
    html = f"""
    <div class="plate" id="{sid}-p"></div>
    <div class="dot" id="{sid}-d"></div><div class="mk" id="{sid}-m"></div>
    <div class="city" id="{sid}-c">{letters}</div>
    <div class="ctry" id="{sid}-n">{country}</div>
    <div class="acc" id="{sid}-a"></div>
    <div class="tm" id="{sid}-t">{sub}</div>"""
    n = len(city)
    js = f"""
    tl.fromTo(q('#{sid}-p'),{{opacity:0}},{{opacity:1,duration:0.4}},0);
    tl.fromTo(q('#{sid}-d'),{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.3,ease:'back.out(2)'}},0.1);
    tl.fromTo(q('#{sid}-m'),{{scaleY:0}},{{scaleY:1,duration:0.4,ease:'power3.out'}},0.2);
    tl.fromTo(qa('#{sid}-c span'),{{opacity:0}},{{opacity:1,duration:0.04,stagger:{0.7 / n:.4f},ease:'none'}},0.35);
    tl.fromTo(q('#{sid}-n'),{{opacity:0,y:8}},{{opacity:1,y:0,duration:0.5}},1.1);
    tl.fromTo(q('#{sid}-a'),{{scaleX:0}},{{scaleX:1,duration:0.6,ease:'power3.inOut'}},1.2);
    tl.fromTo(q('#{sid}-t'),{{opacity:0}},{{opacity:1,duration:0.4}},1.5);
    tl.to([q('#{sid}-p'),q('#{sid}-d'),q('#{sid}-m'),q('#{sid}-c'),q('#{sid}-n'),q('#{sid}-a'),q('#{sid}-t')],{{opacity:0,duration:0.5}},{DUR - 0.6});"""
    return LOC_CSS, html, js


def chapter(sid, num, title, stage):
    bar = ""
    if stage is not None:
        bar = '<div class="bar" id="%s-b">' % sid + "".join(
            f'<div class="st{" on" if i == stage else (" done" if i < stage else "")}">{s}</div>' for i, s in enumerate(STAGES)) + "</div>"
    html = f"""
    <div class="plate" id="{sid}-p"></div>
    <div class="cn" id="{sid}-n">CHAPTER {num:02d}</div>
    <div class="ct" id="{sid}-t">{title}</div>{bar}"""
    js = f"""
    tl.fromTo(q('#{sid}-p'),{{opacity:0}},{{opacity:1,duration:0.4}},0);
    tl.fromTo(q('#{sid}-n'),{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.4}},0.15);
    tl.fromTo(q('#{sid}-t'),{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.6,ease:'power3.out'}},0.3);"""
    if bar:
        js += f"\n    tl.fromTo(qa('#{sid}-b .st'),{{opacity:0}},{{opacity:1,duration:0.3,stagger:0.08}},0.7);"
    js += f"\n    tl.to([q('#{sid}-p'),q('#{sid}-n'),q('#{sid}-t')" + (f",q('#{sid}-b')" if bar else "") + f"],{{opacity:0,duration:0.5}},{DUR - 0.6});"
    return CH_CSS, html, js



def rumor(sid, dur):
    words = [("CYBERATTACK?", 4.6, 140, 300, "#ff6b5e"), ("WAR?", 6.2, 1180, 470, "#f2b544"), ("SOLAR STORM?", 8.3, 330, 640, "#ffffff")]
    css = """
#root .tag{position:absolute;left:120px;top:96px;padding:12px 22px;background:rgba(160,30,30,.85);font:900 34px Inter;letter-spacing:.12em;color:#fff}
#root .sub{position:absolute;left:122px;top:162px;font:600 28px Inter;color:#ffe2dc;text-shadow:0 2px 10px #000}
#root .rw{position:absolute;font:900 110px Inter;letter-spacing:-.01em;text-shadow:0 6px 30px rgba(0,0,0,.85)}"""
    html = f"""
    <div class="tag" id="{sid}-t">RUMOR</div>
    <div class="sub" id="{sid}-s">Fictional images · these events did not happen</div>""" + "".join(
        f'<div class="rw" id="{sid}-w{i}" style="left:{x}px;top:{y}px;color:{c}">{w}</div>' for i, (w, t, x, y, c) in enumerate(words))
    js = f"""
    tl.fromTo(q('#{sid}-t'),{{opacity:0}},{{opacity:1,duration:0.3}},0.2);
    tl.fromTo(q('#{sid}-s'),{{opacity:0}},{{opacity:1,duration:0.4}},0.5);""" + "".join(
        f"\n    tl.fromTo(q('#{sid}-w{i}'),{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:0.25,ease:'power4.out'}},{t});"
        f"\n    tl.to(q('#{sid}-w{i}'),{{opacity:0,duration:0.3}},{t + 1.3});" for i, (w, t, x, y, c) in enumerate(words)) + f"""
    tl.to([q('#{sid}-t'),q('#{sid}-s')],{{opacity:0,duration:0.4}},{dur - 0.5});"""
    return css, html, js, dur

OVERLAYS = [
    ("loc-nyc", "02.02", loc("o1", "NEW YORK CITY", "UNITED STATES", "9:07 PM")),
    ("loc-london", "02.04", loc("o2", "LONDON", "UNITED KINGDOM", "2:07 AM")),
    ("loc-tokyo", "02.05", loc("o9", "TOKYO", "JAPAN", "11:07 AM (+1 DAY)")),
    ("ch-03", "03", chapter("o3", 3, "THE FIRST 10 MINUTES", 0)),
    ("ch-04", "04", chapter("o4", 4, "THE FIRST HOUR", 1)),
    ("ch-05", "05.02", chapter("o5", 5, "WHAT HAPPENS TO AIRPLANES?", None)),
    ("ch-06", "06", chapter("o6", 6, "BANKS, PAYMENTS AND FOOD", None)),
    ("ch-07", "07", chapter("o7", 7, "THE FIRST NIGHT", 2)),
    ("ch-12", "12", chapter("o8", 12, "WOULD YOU SURVIVE?", None)),
    ("rumor", "07.04", rumor("o10", 14.9)),
]


def main():
    os.makedirs(COMP, exist_ok=True)
    for f in os.listdir(COMP):
        os.remove(os.path.join(COMP, f))
    hosts, manifest, t = [], [], 0.0
    for name, anchor, spec in OVERLAYS:
        css, html, js = spec[:3]
        dur = spec[3] if len(spec) > 3 else DUR
        sid = name.replace("-", "")
        page = f"""<template>
  <style>{CSS}{css}</style>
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
        open(os.path.join(COMP, f"{sid}.html"), "w").write(page)
        hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{t}" '
                     f'data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
        manifest.append({"name": name, "anchor": anchor, "start": t, "duration": dur})
        t += dur
    index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: transparent; }}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{t}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}
    </div>
    <script>window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
  </body>
</html>
"""
    open(os.path.join(PRJ, "index.html"), "w").write(index)
    json.dump(manifest, open(os.path.join(PRJ, "overlays.json"), "w"), indent=1)
    print(len(OVERLAYS), "overlays", t, "s")


if __name__ == "__main__":
    main()
