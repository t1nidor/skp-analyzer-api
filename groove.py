"""Groove detection from board geometry.
A groove with a board seated in it (backing) is a BACKING groove; a groove with no board through it is an LED groove."""

def _vals(b):
    return [sorted(set(round(p[ax], 1) for p in b['pts'])) for ax in range(3)]

def groove(b, others, tol=0.2):
    """-> dict(kind='backing'|'led', width, depth, from_edge, axis, face, region) or None"""
    if b.get('nverts', b.get('nv', 8)) <= 8: return None
    t = b['thin']; v = _vals(b)
    if len(v[t]) != 3: return None
    ga = [ax for ax in range(3) if ax != t and len(v[ax]) == 4]
    if len(ga) != 1: return None
    ax = ga[0]; run = [a for a in range(3) if a not in (t, ax)][0]
    if len(v[run]) != 2: return None
    lo_t, mid_t, hi_t = v[t]
    if (mid_t - lo_t) < (hi_t - mid_t): t0, t1, face, depth = lo_t, mid_t, "lo", mid_t - lo_t
    else: t0, t1, face, depth = mid_t, hi_t, "hi", hi_t - mid_t
    region = {ax: (v[ax][1], v[ax][2]), t: (t0, t1), run: (v[run][0], v[run][1])}
    seated = False
    for o in others:
        if o is b: continue
        if all(min(o['hi'][a], region[a][1]) - max(o['lo'][a], region[a][0]) > tol for a in range(3)):
            seated = True; break
    return dict(kind="backing" if seated else "led", width=round(v[ax][2] - v[ax][1], 1), depth=round(depth, 1),
                from_edge=round(v[ax][1] - v[ax][0], 1), axis="xyz"[ax], thin_axis="xyz"[t], face=face)
