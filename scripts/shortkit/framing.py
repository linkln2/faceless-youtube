"""Reframing a source inside a 1080x1920 frame with FilmCraft Motion (scale %, position).

A framing is [scale, src_x, src_y] or [scale, src_x, src_y, end_scale]: scale in % of the source's own pixels,
(src_x, src_y) the source pixel that should sit at the frame centre (clamped so the frame stays covered), end_scale
for a push / pull over the shot. "fill" = clip.fillFrame only. "push" on a still = fill-scale -> +6 % slow push.
Same maths as the per-video scripts' place_for(), generalised to any source size.
"""
FRAME_W, FRAME_H = 1080, 1920


def set_frame(width, height):
    """Use the sequence size from the house style / spec (default 1080x1920; v019 is 1920x1080)."""
    global FRAME_W, FRAME_H
    FRAME_W, FRAME_H = int(width), int(height)


def position_for(scale, px, py, src_w, src_h):
    k = scale / 100
    hx, hy = (src_w * k - FRAME_W) / 2, (src_h * k - FRAME_H) / 2
    x, y = FRAME_W / 2 - (px - src_w / 2) * k, FRAME_H / 2 - (py - src_h / 2) * k
    return [round(min(FRAME_W / 2 + hx, max(FRAME_W / 2 - hx, x)), 1),
            round(min(FRAME_H / 2 + hy, max(FRAME_H / 2 - hy, y)), 1)]


def fill_scale(src_w, src_h):
    return 100 * max(FRAME_W / src_w, FRAME_H / src_h)


def apply(fc, clip, framing, start, end, src_w, src_h, still=False, push_scale=1.06):
    """framing: name already resolved to a list, or 'fill' / 'push'. push_scale: house framing.push_scale."""
    fc("clip.fillFrame", {"clips": [clip]}, ok=True)
    if framing in (None, "fill"):
        return
    if framing == "push":
        f = fill_scale(src_w, src_h)
        framing = [f, src_w / 2, src_h / 2, f * push_scale]
    s0, px, py, *s1 = framing
    keys = [(None, s0)] if not s1 else [(start, s0), (end - 1 / fc.fps, s1[0])]
    for t, s in keys:
        kf = {"time": fc.t(t), "keyframe": True} if t is not None else {}
        fc("effects.setParam", {"clip": clip, "effect": "motion", "param": "scale", "value": s, **kf})
        fc("effects.setParam", {"clip": clip, "effect": "motion", "param": "position",
                                "value": position_for(s, px, py, src_w, src_h), **kf})
