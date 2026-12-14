"""Orthographic wireframe globe with precomputed keyframes for SMIL."""

import math

from svgkit import f1, smoothstep


def vec(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo))


def rot_y(v, deg):
    """Spin about the polar axis; rot_y(vec(lat, lon), a) == vec(lat, lon + a)."""
    a = math.radians(deg)
    x, y, z = v
    return (x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a))


def slerp(a, b, t):
    dot = max(-1.0, min(1.0, sum(i * j for i, j in zip(a, b))))
    om = math.acos(dot)
    if om < 1e-6:
        return a
    s = math.sin(om)
    wa, wb = math.sin((1 - t) * om) / s, math.sin(t * om) / s
    return tuple(wa * i + wb * j for i, j in zip(a, b))


def poly(pts, fmt=f1):
    return "M" + " ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts)


def i0(v):
    return str(round(v))


class Globe:
    def __init__(self, cx, cy, r, tilt=22.0, theta0=-10.0, period=48.0):
        self.cx, self.cy, self.r = cx, cy, r
        self.tilt = math.radians(tilt)
        self.theta0 = theta0
        self.period = period

    def project(self, v):
        """Tilt the north pole toward the viewer, then project: (x, y, depth)."""
        x, y, z = v
        t = self.tilt
        y2 = y * math.cos(t) - z * math.sin(t)
        z2 = y * math.sin(t) + z * math.cos(t)
        return self.cx + self.r * x, self.cy - self.r * y2, z2

    def visible(self, v):
        """Depth score: positive when a (possibly lifted) point is not hidden."""
        x, y, z = self.project(v)
        inside = (x - self.cx) ** 2 + (y - self.cy) ** 2 < (self.r * 0.995) ** 2
        return z if inside else 1.0

    def meridian(self, lon, k):
        """Front and back halves of a meridian.

        The horizon cuts every meridian exactly once, at latitude
        atan(-cos(lon)·cos(tilt) / sin(tilt)), so each half keeps a fixed point
        count and SMIL can interpolate the path between keyframes.
        """
        lo = math.radians(lon)
        cut = math.degrees(math.atan2(-math.cos(lo) * math.cos(self.tilt), math.sin(self.tilt)))
        xy = lambda lat: self.project(vec(lat, lon))[:2]
        front = [xy(90 - (90 - cut) * i / (k - 1)) for i in range(k)]
        back = [xy(cut - (cut + 90) * i / (k - 1)) for i in range(k)]
        return poly(front, i0), poly(back, i0)

    def parallel(self, lat):
        """Parallels don't change under spin, so their halves are static."""
        pts = [self.project(vec(lat, -180 + i * 2.5)) for i in range(145)]

        def runs(keep):
            out, cur = [], []
            for i, (x, y, z) in enumerate(pts):
                if keep(z):
                    if not cur and i:
                        cur.append(pts[i - 1][:2])
                    cur.append((x, y))
                elif cur:
                    cur.append((x, y))
                    out.append(cur)
                    cur = []
            if cur:
                out.append(cur)
            return "".join(poly(r) for r in out if len(r) > 1)

        return runs(lambda z: z >= 0), runs(lambda z: z < 0)

    def wireframe(self, lats, spacing=30, steps=10, k=12):
        """(back, front) markup for meridians + parallels.

        Meridians repeat every `spacing` degrees of spin, so each one only
        animates through that slice and loops; the swap is invisible.
        """
        dur = self.period * spacing / 360
        back, front = [], []
        for lat in lats:
            fr, bk = self.parallel(lat)
            if bk:
                back.append(f'<path d="{bk}"/>')
            if fr:
                eq = ' stroke-opacity="1"' if lat == 0 else ""
                front.append(f'<path d="{fr}"{eq}/>')
        for j in range(360 // spacing):
            frames = [self.meridian(j * spacing + self.theta0 + spacing * i / steps, k) for i in range(steps + 1)]
            for side, out in ((1, back), (0, front)):
                vals = ";".join(f[side] for f in frames)
                out.append(f'<path d="{frames[0][side]}"><animate attributeName="d" dur="{dur:g}s" '
                           f'repeatCount="indefinite" values="{vals}"/></path>')
        return "".join(back), "".join(front)

    def thetas(self, n):
        return [self.theta0 + 360 * i / (n - 1) for i in range(n)]

    def arc_frames(self, a, b, n_kf=37, pts=12):
        """Lifted great-circle arc a→b: per-keyframe paths and opacities."""
        va, vb = vec(*a), vec(*b)
        om = math.acos(max(-1, min(1, sum(i * j for i, j in zip(va, vb)))))
        lift = 0.06 + 0.16 * om / math.pi
        base = [tuple(c * (1 + lift * math.sin(math.pi * u / (pts - 1))) for c in slerp(va, vb, u / (pts - 1)))
                for u in range(pts)]
        ds, ops = [], []
        for th in self.thetas(n_kf):
            p = [rot_y(q, th) for q in base]
            ds.append(poly((self.project(q)[:2] for q in p), i0))
            ops.append(f"{smoothstep(-0.02, 0.28, min(self.visible(q) for q in p)):.2f}")
        return ds, ops

    def point_frames(self, ll, n_kf=37):
        v = vec(*ll)
        tr, ops = [], []
        for th in self.thetas(n_kf):
            x, y, z = self.project(rot_y(v, th))
            tr.append(f"{f1(x)} {f1(y)}")
            ops.append(f"{smoothstep(-0.05, 0.22, z):.2f}")
        return tr, ops
