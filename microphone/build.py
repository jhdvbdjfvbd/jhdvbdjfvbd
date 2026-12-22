"""Decorative microphone (handle, head, mic flag with logo). Units: mm.
Usage: python build.py   -> writes STL parts and two Bambu Studio 3MF files next to this script.
Needs: numpy trimesh manifold3d shapely fonttools
"""
import math, os, zipfile
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
if not os.path.exists(FONT): FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
N = 128
HANDLE_D, HANDLE_L = 33.0, 104.0
FLAG_W, FLAG_D, FLAG_H = 75.0, 70.0, 45.0
HEAD_X, HEAD_Y, HEAD_H = 74.0, 76.0, 69.0
SHOULDER = 36.0                    # flag rests here; flag top = 81, head = 81..150
PEG_R, FLAT, CLR = 14.0, 11.75, 0.25   # D-shaped peg keys flag and head; clearance per side
SOCKET = HANDLE_L - SHOULDER - FLAG_H + 0.5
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
    ex = Manifold.extrude(slot, 6).rotate((90, 0, 0)).translate((0, -(R-1.4), 23))
    nub = CrossSection.square((5.6, 6), True)
    nb = Manifold.extrude(nub, 3.2).rotate((90, 0, 0)).translate((0, -(R-3.0), 25))
    return m - ex + (nb ^ cyl(R, R, SHOULDER))

def head():
    R, zc = 37.5, HEAD_H - 37.5
    nt, nz = 480, 300
    prof = []
    zb = -R/math.sqrt(2)
    # base disc -> 45-degree cone -> sphere (all printable without support)
    for z in np.linspace(-zc, zb, 12)[:-1]: prof.append((z, R/math.sqrt(2) - (zb - z), 0))
    for a in np.linspace(-math.pi/4, math.pi/2, nz)[:-1]: prof.append((R*math.sin(a), R*math.cos(a), a))
    V, K = [], 40
    for z, r, a in prof:
        rr = math.hypot(z, r)
        for i in range(nt):
            t = 2*math.pi*i/nt
            # diamond grille from two spiral families in a conformal latitude coordinate
            lat = math.asin(max(-1, min(1, z/rr)))
            v = math.asinh(math.tan(min(lat, 1.35)))
            fade = max(0, min(1, (z + zc - 9)/2)) * max(0, min(1, (1.12 - lat)/0.05))
            g = 0
            for s in (1, -1):
                ph = (K*(t + s*v)/(2*math.pi)) % 1.0
                g = max(g, max(0, 1 - abs(ph-0.5)/0.16))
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

def text(s, width=None, height=None):
    f = TTFont(FONT); gs, cm, hm = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    polys, x = [], 0
    for ch in s:
        g = cm[ord(ch)]; pen = DecomposingRecordingPen(gs); gs[g].draw(pen); cur, p0 = [], None
        for op, a in pen.value:
            if op == "moveTo": cur = [a[0]]
            elif op == "lineTo": cur.append(a[0])
            elif op == "curveTo":
                p = [np.array(cur[-1], float)] + [np.array(q, float) for q in a]
                for t in np.linspace(0, 1, 11)[1:]:
                    cur.append(tuple((1-t)**3*p[0] + 3*(1-t)**2*t*p[1] + 3*(1-t)*t*t*p[2] + t**3*p[3]))
            elif op == "qCurveTo": raise SystemExit("use an OTF font")
            elif op in ("closePath", "endPath"): polys.append([(u+x, v) for u, v in cur])
        x += hm[g][0]
    c = CrossSection(polys)
    x0, y0, x1, y1 = c.bounds()
    k = width/(x1-x0) if width else height/(y1-y0)
    return c.translate((-(x0+x1)/2, -(y0+y1)/2)).scale((k, k))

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
    top = text("mektep", width=68).translate((0, 9.2))
    pill = (CrossSection.square((68-13, 13), True) + CrossSection.circle(6.5, 96).translate((-27.5, 0)) + CrossSection.circle(6.5, 96).translate((27.5, 0))).translate((0, -11.8))
    st = text("studia", height=8.2).translate((0, -11.8))
    def place(cs): return Manifold.extrude(cs, INLAY).rotate((90, 0, 0)).translate((0, -FLAG_D/2 + INLAY, FLAG_H/2))
    black, yellow = place(top + (pill - st)), place(st)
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
        [("Base_handle", {"brim_type": "outer_only", "brim_width": "7"}, (75, 128), [("Base_handle", PARTS["Base_handle"], 2)]),
         ("Head", {}, (150, 128), [("Head", PARTS["Head"], 2)])])
    write_3mf(f"{HERE}/2_flag_logo.3mf", "Microphone 2: flag with logo",
        [("Flag_mektep_studia", {}, (128, 128), [("Flag_white", PARTS["Flag_white"], 1), ("Logo_black", PARTS["Flag_logo_black"], 2), ("Logo_yellow", PARTS["Flag_logo_yellow"], 3)])])
