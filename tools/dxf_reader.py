"""Lightweight DXF reader (no dependencies) for the BAC/MAMCO plans.

Reads the ENTITIES section of an ASCII DXF and returns simple dicts:
  LINE        -> {"type", "layer", "pts": [(x1,y1),(x2,y2)]}
  LWPOLYLINE  -> {"type", "layer", "pts": [...], "closed": bool}
  ARC/CIRCLE  -> {"type", "layer", "c": (x,y), "r", "a0", "a1"}
  MTEXT/TEXT  -> {"type", "layer", "p": (x,y), "text": raw, "plain": cleaned}
  INSERT      -> {"type", "layer", "name", "p": (x,y)}
Only model-space entities are returned (paper space, code 67 = 1, is skipped).
"""
import re

_FMT = re.compile(r"\\[ACcFfHhLlOoKkpQqTtWw][^;\\{}]*;|\\[LlOoKk]|\\S[^;]*;|[{}]")


def clean_mtext(raw: str) -> str:
    s = raw.replace("\\P", "\n").replace("^I", " ")
    s = _FMT.sub("", s)
    s = s.replace("\\~", " ")
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in s.split("\n")]
    return "\n".join(ln for ln in lines if ln)


def _pairs(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        while True:
            code = f.readline()
            if not code:
                return
            yield int(code.strip()), f.readline().rstrip("\r\n")


def read_entities(path, types=("LINE", "LWPOLYLINE", "ARC", "CIRCLE", "MTEXT", "TEXT", "INSERT")):
    out = []
    in_ent = False
    prev = None
    cur = None  # (type, list of (code, value))

    def flush(rec):
        if rec is None:
            return
        t, data = rec
        if t not in types:
            return
        d = {}
        xs, ys = [], []
        layer, paper = "0", False
        text = ""
        for c, v in data:
            if c == 8:
                layer = v
            elif c == 67:
                paper = v.strip() == "1"
            elif c == 10:
                xs.append(float(v))
            elif c == 20:
                ys.append(float(v))
            elif c == 11 and t == "LINE":
                d["x2"] = float(v)
            elif c == 21 and t == "LINE":
                d["y2"] = float(v)
            elif c == 70 and t == "LWPOLYLINE":
                d["closed"] = bool(int(v) & 1)
            elif c == 40 and t in ("ARC", "CIRCLE"):
                d["r"] = float(v)
            elif c == 50 and t == "ARC":
                d["a0"] = float(v)
            elif c == 51 and t == "ARC":
                d["a1"] = float(v)
            elif c in (1, 3) and t in ("MTEXT", "TEXT"):
                text += v
            elif c == 2 and t == "INSERT":
                d["name"] = v
            elif c == 1 and t == "ATTRIB":
                text += v
            elif c == 2 and t == "ATTRIB":
                d["tag"] = v
            elif c == 5:
                d["handle"] = v
            elif c == 330:
                d["owner"] = v
        if paper:
            return
        e = {"type": t, "layer": layer}
        if t == "LINE":
            e["pts"] = [(xs[0], ys[0]), (d.get("x2"), d.get("y2"))]
        elif t == "LWPOLYLINE":
            e["pts"] = list(zip(xs, ys))
            e["closed"] = d.get("closed", False)
        elif t in ("ARC", "CIRCLE"):
            e["c"] = (xs[0], ys[0])
            e["r"] = d.get("r")
            e["a0"], e["a1"] = d.get("a0", 0.0), d.get("a1", 360.0)
        elif t in ("MTEXT", "TEXT"):
            e["p"] = (xs[0], ys[0]) if xs else None
            e["text"] = text
            e["plain"] = clean_mtext(text) if t == "MTEXT" else text
        elif t == "INSERT":
            e["p"] = (xs[0], ys[0]) if xs else None
            e["name"] = d.get("name")
        elif t == "ATTRIB":
            e["p"] = (xs[0], ys[0]) if xs else None
            e["tag"] = d.get("tag")
            e["plain"] = clean_mtext(text)
        e["handle"], e["owner"] = d.get("handle"), d.get("owner")
        out.append(e)

    for code, val in _pairs(path):
        if code == 0 and val == "SECTION":
            prev = "SECTION"
            continue
        if code == 2 and prev == "SECTION":
            in_ent = val == "ENTITIES"
            prev = None
            continue
        prev = None
        if not in_ent:
            continue
        if code == 0:
            flush(cur)
            cur = None
            if val == "ENDSEC":
                in_ent = False
            else:
                cur = (val, [])
        elif cur is not None:
            cur[1].append((code, val))
    flush(cur)
    return out


def read_hatches(path, layer_pattern=None):
    """HATCH boundary loops of model space: [{"layer", "pattern", "solid", "loops": [[(x, y), ...], ...]}].

    Polyline loops keep their vertices (bulges ignored: arcs become chords); edge loops keep line
    edges and approximate circular arcs with 8 segments. Seed points are skipped."""
    import math
    lay = re.compile(layer_pattern, re.I) if layer_pattern else None
    out = []
    in_ent, prev, cur = False, None, None

    def parse(data):
        d = {"layer": "0", "pattern": "", "solid": False, "loops": []}
        paper = False
        i, n = 0, len(data)
        while i < n:
            c, v = data[i]
            if c == 8:
                d["layer"] = v
            elif c == 67:
                paper = v.strip() == "1"
            elif c == 2:
                d["pattern"] = v
            elif c == 70:
                d["solid"] = v.strip() == "1"
            elif c == 91:
                nloops = int(v)
                i += 1
                for _ in range(nloops):
                    while i < n and data[i][0] != 92:
                        i += 1
                    if i >= n:
                        break
                    btype = int(data[i][1])
                    i += 1
                    pts = []
                    if btype & 2:  # polyline loop
                        while data[i][0] != 93:
                            i += 1
                        nv = int(data[i][1])
                        i += 1
                        while len(pts) < nv and i < n:
                            if data[i][0] == 10:
                                pts.append((float(data[i][1]), float(data[i + 1][1])))
                                i += 2
                            else:
                                i += 1
                    else:  # edge loop
                        while data[i][0] != 93:
                            i += 1
                        ne = int(data[i][1])
                        i += 1
                        for _e in range(ne):
                            while data[i][0] != 72:
                                i += 1
                            et = int(data[i][1])
                            i += 1
                            vals = {}
                            while i < n and data[i][0] not in (72, 97, 92, 75):
                                vals.setdefault(data[i][0], float(data[i][1]))
                                i += 1
                            if et == 1:
                                pts.append((vals[10], vals[20]))
                                pts.append((vals[11], vals[21]))
                            elif et == 2:
                                cx, cy, r = vals[10], vals[20], vals[40]
                                a0, a1 = vals.get(50, 0.0), vals.get(51, 360.0)
                                ccw = vals.get(73, 1.0) == 1.0
                                if not ccw:
                                    a0, a1 = -a0, -a1
                                if a1 < a0:
                                    a1 += 360
                                for k in range(9):
                                    a = math.radians(a0 + (a1 - a0) * k / 8)
                                    pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * (1 if ccw else -1)))
                    # skip source boundary refs
                    if i < n and data[i][0] == 97:
                        cnt = int(data[i][1])
                        i += 1 + cnt
                    clean = []
                    for p in pts:
                        if not clean or abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6:
                            clean.append(p)
                    if len(clean) >= 3:
                        d["loops"].append(clean)
                break  # seed points etc. follow: not needed
            i += 1
        return None if paper else d

    for code, val in _pairs(path):
        if code == 0 and val == "SECTION":
            prev = "SECTION"
            continue
        if code == 2 and prev == "SECTION":
            in_ent = val == "ENTITIES"
            prev = None
            continue
        prev = None
        if not in_ent:
            continue
        if code == 0:
            if cur is not None:
                h = parse(cur)
                if h and h["loops"] and (lay is None or lay.search(h["layer"])):
                    out.append(h)
            cur = [] if val == "HATCH" else None
            if val == "ENDSEC":
                in_ent = False
        elif cur is not None:
            cur.append((code, val))
    return out


def bbox(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def poly_area(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return a / 2.0
