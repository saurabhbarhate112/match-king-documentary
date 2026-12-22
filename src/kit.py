"""Geometry + material kit: planes, boxes, lathes, tubes, extruded type, relief photos, matches, flames."""
import math, os, json, functools
import numpy as np
from engine import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = lambda *p: os.path.join(ROOT, 'assets', *p)

def grid(w, h, nx=1, ny=1, plane='xy'):
    """centred grid; 'xy' faces +z, 'xz' faces +y (v grows away from the viewer, -z)"""
    u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1)); x, y = (u - .5) * w, (v - .5) * h; z = np.zeros_like(x)
    p = np.stack([x, y, z], -1) if plane == 'xy' else np.stack([x, z, -y], -1); n = np.zeros_like(p); n[..., 2 if plane == 'xy' else 1] = 1
    i = np.arange((nx + 1) * (ny + 1)).reshape(ny + 1, nx + 1); a, b, c, d = i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]
    return Mesh(p, n, np.stack([u, 1 - v], -1), np.stack([a, b, c, a, c, d], -1).reshape(-1))

def box(sx, sy, sz, bev=.0, uvs=1.):
    """box with chamfered edges, centred"""
    if bev <= 0: bev = min(sx, sy, sz) * .04
    P, N, U, I = [], [], [], []; h = np.array([sx, sy, sz]) / 2
    def face(pts, n, uv): o = len(P); P.extend(pts); N.extend([n] * len(pts)); U.extend(uv); I.extend([k + o for t in range(1, len(pts) - 1) for k in (0, t, t + 1)])
    for ax in range(3):
        for sg in (1, -1):
            a, b = (ax + 1) % 3, (ax + 2) % 3; n = np.zeros(3); n[ax] = sg; q = []
            for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = np.zeros(3); v[ax] = sg * h[ax]; v[a] = sa * (h[a] - bev); v[b] = sb * (h[b] - bev); q.append(v)
            def uvf(v):
                if ax == 2: return (v[0] * sg / sx + .5, .5 - v[1] / sy)
                if ax == 1: return (v[0] / sx + .5, .5 + v[2] * sg / sz)
                return (-v[2] * sg / sz + .5, .5 - v[1] / sy)
            uv = [np.array(uvf(v)) * uvs for v in q]; face(q if sg > 0 else q[::-1], n, uv if sg > 0 else uv[::-1])
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for sb in (1, -1):
            for sc in (1, -1):
                q = []
                for sa, w in ((-1, 0), (1, 0), (1, 1), (-1, 1)): v = np.zeros(3); v[a] = sa * (h[a] - bev); v[b] = sb * (h[b] - (0 if w == 0 else bev)); v[c] = sc * (h[c] - (bev if w == 0 else 0)); q.append(v)
                n = np.zeros(3); n[b], n[c] = sb, sc; face(q if sb * sc > 0 else q[::-1], n / 2 ** .5, [(.02, .02)] * 4)
    return Mesh(P, N, U, I)

def lathe(prof, seg=64, sm=True):
    """revolve [(r,y),...] around y"""
    pr = np.array(prof, float); d = np.gradient(pr, axis=0); nr = np.stack([d[:, 1], -d[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
    a = np.linspace(0, 2 * np.pi, seg + 1); c, s_ = np.cos(a), np.sin(a); P = np.stack([pr[:, :1] * c, np.repeat(pr[:, 1:2], seg + 1, 1), pr[:, :1] * s_], -1); N = np.stack([nr[:, :1] * c, np.repeat(nr[:, 1:2], seg + 1, 1), nr[:, :1] * s_], -1)
    u, v = np.meshgrid(np.linspace(0, 1, seg + 1), np.linspace(0, 1, len(pr))); i = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2]); a_, b, c_, d_ = i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]
    return Mesh(P, N, np.stack([u, v], -1), np.stack([a_, c_, b, a_, d_, c_], -1).reshape(-1))

def tube(path, r, seg=12):
    p = np.array(path, float); r = np.broadcast_to(r, len(p)); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    n = np.cross(t[0], (0, 1, .1)); n /= np.linalg.norm(n); P, N = [], []; a = np.linspace(0, 2 * np.pi, seg + 1)
    for k in range(len(p)):
        n = n - t[k] * np.dot(n, t[k]); n /= np.linalg.norm(n); b = np.cross(t[k], n); d = np.cos(a)[:, None] * n + np.sin(a)[:, None] * b; N.append(d); P.append(p[k] + d * r[k])
    P, N = np.array(P), np.array(N); u, v = np.meshgrid(np.linspace(0, 1, seg + 1), np.linspace(0, 1, len(p))); i = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2]); a_, b_, c_, d_ = i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]
    return Mesh(P, N, np.stack([u, v], -1), np.stack([a_, b_, c_, a_, c_, d_], -1).reshape(-1))

# ------------------------------------------------------------------ type
@functools.lru_cache(None)
def _font(name):
    from fontTools.ttLib import TTFont; return TTFont(A('fonts', name))

def _glyphs(txt, font, track=0.):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = _font(font); gs, cm, hm = f.getGlyphSet(), f.getBestCmap(), f['hmtx']; upm = f['head'].unitsPerEm; x = 0; out = []
    for ch in txt:
        g = cm.get(ord(ch), '.notdef'); pen = DecomposingRecordingPen(gs); gs[g].draw(pen); cs, cur, p0 = [], [], None
        for op, a in pen.value:
            if op == 'moveTo': cur = [a[0]]; p0 = a[0]
            elif op == 'lineTo': cur.append(a[0]); p0 = a[0]
            elif op == 'curveTo':
                P = [p0, *a]; cur += [tuple(sum(b * q[k] for b, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), P)) for k in (0, 1)) for t in np.linspace(0, 1, 11)[1:]]; p0 = a[-1]
            elif op == 'qCurveTo':
                pts = list(a)
                if pts[-1] is None:
                    pts = pts[:-1]; p0 = ((pts[-1][0] + pts[0][0]) / 2, (pts[-1][1] + pts[0][1]) / 2); cur = [p0]; pts = pts + [p0]
                for i in range(len(pts) - 1):
                    c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2)
                    cur += [tuple((1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * c[k] + t * t * e[k] for k in (0, 1)) for t in np.linspace(0, 1, 9)[1:]]; p0 = e
            elif op in ('closePath', 'endPath') and len(cur) > 2: cs.append(np.array(cur) / upm)
        out.append((x, cs)); x += hm[g][0] / upm + track
    return out, x - track

def _shape(cs):
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    r = None
    for c in cs:
        p = Polygon(c).buffer(0); r = p if r is None else r.symmetric_difference(p)
    return r

def extrude(poly, d, bev, uvbox=None):
    """bevelled extrusion of a shapely (multi)polygon; front at z=+d/2"""
    import mapbox_earcut as ec
    P, N, U, I = [], [], [], []; o = 0
    x0, y0, x1, y1 = uvbox or poly.bounds; uvf = lambda q: np.stack([(q[:, 0] - x0) / (x1 - x0), 1 - (q[:, 1] - y0) / (y1 - y0)], 1)
    polys = lambda g: [] if g.is_empty else (list(g.geoms) if hasattr(g, 'geoms') else [g])
    inner = poly.buffer(-bev, join_style=2) if bev else poly
    for g in polys(inner):
        if g.geom_type != 'Polygon': continue
        rs = [np.array(g.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in g.interiors]; v = np.concatenate(rs); t = ec.triangulate_float64(v, np.cumsum([len(r) for r in rs]).astype('u4')).reshape(-1, 3)
        a = v[t]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); t = np.where(cr[:, None] < 0, t[:, ::-1], t)
        for z, sg in ((d / 2, 1), (-d / 2, -1)):
            P.append(np.c_[v, np.full(len(v), z)]); N.append(np.tile((0, 0, sg), (len(v), 1))); U.append(uvf(v)); I.append((t if sg > 0 else t[:, ::-1]).reshape(-1) + o); o += len(v)
    from shapely.geometry.polygon import orient
    for g in polys(poly):
        if g.geom_type != 'Polygon': continue
        g = orient(g)
        for ring in [g.exterior, *g.interiors]:
            q = np.array(ring.coords)[:-1]; k = len(q); e = np.roll(q, -1, 0) - q; en = np.stack([e[:, 1], -e[:, 0]], 1); en /= np.linalg.norm(en, axis=1, keepdims=True) + 1e-9
            for i in range(k):
                a, b, n = q[i], q[(i + 1) % k], en[i]; np_, nn = en[i - 1], en[(i + 1) % k]
                na, nb = (n + np_ if n @ np_ > .5 else n), (n + nn if n @ nn > .5 else n); na, nb = na / np.linalg.norm(na), nb / np.linalg.norm(nb); zf = d / 2 - bev
                rows = [(a, b, -zf, -zf, 0), (a, b, zf, zf, 0)] + ([(a - na * bev, b - nb * bev, d / 2, d / 2, 1)] if bev else [])
                for r0, r1 in zip(rows[:-1], rows[1:]):
                    tilt = .7 if r1[4] else 0
                    P.append([(*r0[0], r0[2]), (*r0[1], r0[3]), (*r1[1], r1[3]), (*r1[0], r1[2])]); N.append([(*(x * (1 - tilt * .3)), tilt) for x in (na, nb, nb, na)]); U.append(uvf(np.array([r0[0], r0[1], r1[1], r1[0]]))); I.append(np.array([0, 1, 2, 0, 2, 3]) + o); o += 4
    if not P: return None
    N = np.concatenate([np.asarray(n, float).reshape(-1, 3) for n in N]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    return Mesh(np.concatenate([np.asarray(p, float).reshape(-1, 3) for p in P]), N, np.concatenate(U), np.concatenate([np.asarray(i).reshape(-1) for i in I]))

@functools.lru_cache(None)
def text3d(txt, font='Anton-Regular.ttf', size=1., depth=.12, bev=.008, track=0., align='c'):
    """one mesh for the whole string; size = em height; origin on the baseline"""
    from shapely.affinity import translate
    g, w = _glyphs(txt, font, track); ms = []; sh = [(x, _shape(c)) for x, c in g if c]; off = {'c': -w / 2, 'l': 0, 'r': -w}[align]
    for x, p in sh:
        m = extrude(translate(p, x + off), depth, bev, (off, -.2, off + w, .8)); ms.append(m)
    m = Mesh.join([m for m in ms if m]); m.pos *= size; m.width = w * size; return m

@functools.lru_cache(None)
def letters3d(txt, font='Anton-Regular.ttf', size=1., depth=.12, bev=.008, track=0.):
    """[(mesh centred on its own x, x offset)] for per-letter animation"""
    from shapely.affinity import translate
    g, w = _glyphs(txt, font, track); out = []
    for x, c in g:
        if not c: continue
        p = _shape(c); b = p.bounds; cx = (b[0] + b[2]) / 2; m = extrude(translate(p, -cx), depth, bev, (-.5, -.2, .5, .8)); m.pos *= size; out.append((m, (x + cx - w / 2) * size))
    return out

def relief(depth, w, h, amt, nx=360, ny=None, curve=1.):
    """plane displaced by a 0..1 depth map (1 = near)"""
    import cv2
    ny = ny or int(nx * h / w); m = grid(w, h, nx, ny); d = cv2.resize(depth.astype('f4'), (nx + 1, ny + 1), interpolation=cv2.INTER_AREA)[::-1]; z = (d ** curve) * amt
    p = m.pos.reshape(ny + 1, nx + 1, 3).copy(); p[..., 2] = z; gx = np.gradient(z, axis=1) / (w / nx); gy = np.gradient(z, axis=0) / (h / ny); n = np.stack([-gx, -gy, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return Mesh(p, n, m.uv, m.idx)
