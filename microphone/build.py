"""Decorative microphone (handle, head, mic flag with logo). Units: mm.
Usage: python build.py   -> writes STL parts and two Bambu Studio 3MF files next to this script.
Needs: numpy trimesh manifold3d shapely contourpy pillow
"""
import math, os, zipfile
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection
from PIL import Image
from contourpy import contour_generator
from shapely import Polygon, affinity, unary_union
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
N = 128
HANDLE_D, HANDLE_L = 33.0, 154.0
FLAG_W, FLAG_D, FLAG_H = 75.0, 70.0, 45.0
HEAD_X, HEAD_Y, HEAD_H = 74.0, 76.0, 69.0
SHOULDER = 86.0                    # flag rests here; flag top = 131, head = 131..200
PEG_R, FLAT, CLR = 14.0, 11.75, 0.25   # D-shaped peg keys flag and head; clearance per side
SOCKET = HANDLE_L - SHOULDER - FLAG_H + 0.5
SMALL_TEXT_TOP, THICKEN = 0.162, 0.09   # logo: height fraction of the small text, growth per side
INLAY = 0.8                        # logo depth = 4 layers at 0.2

def cyl(r1, r2, h, z=0.0): return Manifold.cylinder(h, r1, r2, N).translate((0, 0, z))
def dprism(r, flat, h, z=0.0):
    c = CrossSection.circle(r, N) - CrossSection.square((4*r, 4*r), True).translate((0, flat + 2*r))
    return Manifold.extrude(c, h).translate((0, 0, z))

def handle():
    R = HANDLE_D/2
    m = cyl(R-1.5, R, 1.5) + cyl(R, R, SHOULDER-1.5, 1.5)
    top = HANDLE_L - 1.5
    m += dprism(PEG_R, FLAT, HANDLE_L - SHOULDER + 1, SHOULDER - 1) ^ (cyl(40, 40, top) + cyl(PEG_R, PEG_R-1.5, 1.5, top))
    for z in (5.0, 8.0):           # two 45-degree V grooves
        m -= (cyl(40, 40, 2, z) - cyl(R, R-1, 1, z) - cyl(R-1, R, 1, z+1))
    # switch on the front (-y)
    slot = \
           CrossSection.circle(4, 48).translate((0, 5)) + CrossSection.circle(4, 48).translate((0, -5)) + CrossSection.square((8, 10), True)
    ex = Manifold.extrude(slot, 6).rotate((90, 0, 0)).translate((0, -(R-1.4), SHOULDER-22))
    nub = CrossSection.square((5.6, 6), True)
    nb = Manifold.extrude(nub, 3.2).rotate((90, 0, 0)).translate((0, -(R-3.0), SHOULDER-20))
    return m - ex + (nb ^ cyl(R, R, SHOULDER))

def head():
    R, zc = 37.5, HEAD_H - 37.5
    nt, nz = 480, 300
    prof = []
    zb = -R/math.sqrt(2)
    # base disc -> 45-degree cone -> sphere (all printable without support)
    for z in np.linspace(-zc, zb, 12)[:-1]: prof.append((z, R/math.sqrt(2) - (zb - z), 0))
    for a in np.linspace(-math.pi/4, math.pi/2, nz)[:-1]: prof.append((R*math.sin(a), R*math.cos(a), a))
    V, RING = [], 0.92
    for z, r, a in prof:
        rr = math.hypot(z, r)
        for i in range(nt):
            t = 2*math.pi*i/nt
            # diamond grille from two spiral families in a conformal latitude coordinate
            lat = math.asin(max(-1, min(1, z/rr)))
            v = math.asinh(math.tan(min(lat, 1.4)))
            fade = max(0, min(1, (z + zc - 9)/2)) * max(0, min(1, (1.36 - lat)/0.03))
            # coarser upper tier keeps the cells even near the pole; ring grooves separate the tiers
            K = 40 if lat < RING else 20
            g = max(0, 1 - abs(lat-RING)/0.022, 1 - abs(lat-1.33)/0.022)
            for s in (1, -1):
                ph = (K*(t + s*v)/(2*math.pi)) % 1.0
                g = max(g, 1 - abs(ph-0.5)/(0.16 if K == 40 else 0.11))
            d = 0.8*g*fade
            # keep the outermost points exactly at the nominal size
            k = (rr - d)/rr
            V.append((r*k*math.cos(t)*HEAD_X/75, r*k*math.sin(t)*HEAD_Y/75, z*k + zc if fade else z + zc))
    F, m = [], len(prof)
    for j in range(m-1):
        for i in range(nt):
            a, b, c, d = j*nt+i, j*nt+(i+1)%nt, (j+1)*nt+i, (j+1)*nt+(i+1)%nt
            F += [(a, b, d), (a, d, c)]
    bot, topi = len(V), len(V)+1
    V += [(0, 0, 0), (0, 0, HEAD_H)]
    for i in range(nt):
        F += [(bot, (i+1) % nt, i), (topi, (m-1)*nt+i, (m-1)*nt+(i+1) % nt)]
    from manifold3d import Mesh
    b = Manifold(Mesh(np.array(V, np.float32), np.array(F, np.uint32)))
    r = PEG_R + CLR
    sock = dprism(r, FLAT+CLR, SOCKET+1, -1)
    # 45-degree roof so the socket needs no support
    roof = dprism(r, FLAT+CLR, r, SOCKET) ^ cyl(r, 0.6, r-0.6, SOCKET)
    return b - sock - roof - cyl(r+0.8, r, 0.8)

def logo(width):
    """Trace logo.png into (black, yellow) cross-sections, centred, with the given total width."""
    im = Image.open(f"{HERE}/logo.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im)
    a = np.pad(np.asarray(bg.convert("RGB"), float)/255, ((2, 2), (2, 2), (0, 0)), constant_values=1)
    R, Bl = a[::-1, :, 0], a[::-1, :, 2]
    def trace(f, level):
        rings = []
        for l in contour_generator(z=f).lines(level):
            if len(l) > 8 and Polygon(l).area > 12: rings.append(Polygon(l).simplify(0.35).buffer(0))
        g = Polygon()
        for r in sorted(rings, key=lambda r: -r.area): g = g.symmetric_difference(r)
        return g
    k, y = trace(1-R, 0.45), trace(R-Bl, 0.5)
    y = y.difference(k)
    x0, y0, x1, y1 = unary_union([k, y]).bounds
    sc = width/(x1-x0)
    # the small bottom line of text is thinner than one 0.42 mm extrusion: thicken only it
    small = Polygon([(x0-9, y0-9), (x1+9, y0-9), (x1+9, y0+SMALL_TEXT_TOP*(y1-y0)), (x0-9, y0+SMALL_TEXT_TOP*(y1-y0))])
    k = k.difference(small).union(k.intersection(small).buffer(THICKEN/sc))
    def cs(g):
        g = affinity.scale(affinity.translate(g, -(x0+x1)/2, -(y0+y1)/2), sc, sc, origin=(0, 0))
        out = CrossSection()
        for q in getattr(g, "geoms", [g]):
            q = orient(q)
            out += CrossSection([np.array(r.coords)[:-1] for r in (q.exterior, *q.interiors)])
        return out
    return cs(k), cs(y)

def flag():
    c = 2.0
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                X, Y, Z = FLAG_W/2, FLAG_D/2, FLAG_H/2
                pts += [(sx*(X-c), sy*(Y-c), sz*Z), (sx*(X-c), sy*Y, sz*(Z-c)), (sx*X, sy*(Y-c), sz*(Z-c))]
    b = Manifold.hull_points(np.array(pts)).translate((0, 0, FLAG_H/2))
    b -= dprism(PEG_R+CLR, FLAT+CLR, FLAG_H+2, -1)
    # logo, drawn in the front view (x right, y up)
    lk, ly = logo(68)
    def place(cs): return Manifold.extrude(cs, INLAY).rotate((90, 0, 0)).translate((0, -FLAG_D/2 + INLAY, FLAG_H/2))
    black, yellow = place(lk), place(ly)
    # same logo on the back face
    black += black.rotate((0, 0, 180)); yellow += yellow.rotate((0, 0, 180))
    return b - black - yellow, black, yellow

def tm(m):
    q = m.to_mesh()
    return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=True)

H, HD = handle(), head()
W, B, Y = flag()
print_flag = lambda m: m.rotate((90, 0, 0)).translate((0, FLAG_H/2, FLAG_D/2))   # logo face on the bed
PARTS = {"Base_handle": tm(H), "Head": tm(HD),
         "Flag_white": tm(print_flag(W)), "Flag_logo_black": tm(print_flag(B)), "Flag_logo_yellow": tm(print_flag(Y))}
ASM = [(tm(H), "#1c1c1e"), (tm(HD.translate((0, 0, SHOULDER+FLAG_H))), "#1c1c1e")] + \
      [(tm(m.translate((0, 0, SHOULDER))), c) for m, c in ((W, "#f4f4f4"), (B, "#1c1c1e"), (Y, "#ffc800"))]

def write_3mf(path, title, objs):
    """objs: [(name, object settings, (x, y), [(part name, mesh, filament slot)])]"""
    res, build, cfg, nid = [], [], [], 1
    for name, conf, (x, y), parts in objs:
        comp, pc = [], []
        for pn, m, slot in parts:
            res.append(f'  <object id="{nid}" type="model"><mesh><vertices>' +
                "".join(f'<vertex x="{a:.6g}" y="{b:.6g}" z="{c:.6g}"/>' for a, b, c in m.vertices) + "</vertices><triangles>" +
                "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces) + "</triangles></mesh></object>")
            comp.append(f'<component objectid="{nid}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
            pc.append(f'    <part id="{nid}" subtype="normal_part">\n      <metadata key="name" value="{pn}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{slot}"/>\n    </part>')
            nid += 1
        res.append(f'  <object id="{nid}" type="model"><components>{"".join(comp)}</components></object>')
        build.append(f'  <item objectid="{nid}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0" printable="1"/>')
        cfg.append(f'  <object id="{nid}">\n    <metadata key="name" value="{name}"/>\n    <metadata key="extruder" value="{parts[0][2]}"/>\n' +
            "".join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in conf.items()) + "\n".join(pc) + "\n  </object>")
        nid += 1
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
        f' <metadata name="Application">BambuStudio-02.00.00.00</metadata>\n <metadata name="Title">{title}</metadata>\n <resources>\n' + "\n".join(res) + "\n </resources>\n <build>\n" + "\n".join(build) + "\n </build>\n</model>\n")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "\n".join(cfg) + "\n</config>\n")

if __name__ == "__main__":
    os.makedirs(f"{HERE}/stl", exist_ok=True)
    for n, m in PARTS.items(): m.export(f"{HERE}/stl/{n}.stl")
    write_3mf(f"{HERE}/1_handle_head_black.3mf", "Microphone 1: handle and head",
        [("Base_handle", {"brim_type": "outer_only", "brim_width": "8"}, (75, 128), [("Base_handle", PARTS["Base_handle"], 2)]),
         ("Head", {}, (150, 128), [("Head", PARTS["Head"], 2)])])
    write_3mf(f"{HERE}/2_flag_logo.3mf", "Microphone 2: flag with logo",
        [("Flag_mektep_studia", {}, (128, 128), [("Flag_white", PARTS["Flag_white"], 1), ("Logo_black", PARTS["Flag_logo_black"], 2), ("Logo_yellow", PARTS["Flag_logo_yellow"], 3)])])
