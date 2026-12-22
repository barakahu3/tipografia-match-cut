"""Objetos em 3D vistos de cima, com a FACE ESCURA sempre no mesmo lugar do quadro (é o que faz o corte casado funcionar).
Uso: blender --background --factory-startup --gpu-backend opengl --python scripts/objetos.py -- [nome1,nome2] [--previa]
Saída: public/objetos/<nome>.jpg (1080x1920). 1 unidade = 100 px. Âncoras: retângulo 560x782 e círculo de diâmetro 620, centro (540, 900).
Para criar um objeto: escreva ob_<nome>() e registre em OBJ com o chão. A face escura tem de cobrir RET ou CIRC exatamente.
"""
import bpy, math, random, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIA = "--previa" in arg
quais = [a for a in arg if not a.startswith("--")]
RW, RH, CR, CY = 5.6, 7.82, 3.1, 0.6
ESC = (0.017, 0.020, 0.025)


def mat(nome, cor, rough=0.5, metal=0.0, verniz=0.0, textura=None, relevo=0.0, escala=6.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = verniz
    if textura:
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(str(RAIZ / "public/texturas" / f"{textura}.jpg"))
        t.links.new(i.outputs[0], b.inputs["Base Color"])
    if relevo:
        n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = escala; n.inputs["Detail"].default_value = 8
        c = t.nodes.new("ShaderNodeTexCoord"); t.links.new(c.outputs["Object"], n.inputs["Vector"])
        u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = relevo; u.inputs["Distance"].default_value = 0.1
        t.links.new(n.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
    return m


def bev(o, r, seg=4):
    if r:
        k = o.modifiers.new("b", "BEVEL"); k.width = r; k.segments = seg; k.limit_method = "ANGLE"
    for p in o.data.polygons: p.use_smooth = False
    return o


def placa(w, h, z0, z1, m, r=0.12, x=0, y=CY, rot=0, chanfro=0.03):
    """retângulo de cantos redondos, de z0 a z1"""
    vs = []; r = max(r, 0.001)
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for k in range(9):
            a = math.radians(a0 + k * 90 / 8); vs.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    n = len(vs); me = bpy.data.meshes.new("p")
    me.from_pydata([(a, b, z0) for a, b in vs] + [(a, b, z1) for a, b in vs], [],
                   [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])
    o = bpy.data.objects.new("p", me); bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, 0); o.rotation_euler[2] = math.radians(rot); me.materials.append(m)
    return bev(o, min(chanfro, (z1-z0)*0.45), 3)


def disco(r, z0, z1, m, x=0, y=CY, chanfro=0.03, seg=128):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1-z0, vertices=seg, location=(x, y, (z0+z1)/2))
    o = bpy.context.object; o.data.materials.append(m); return bev(o, min(chanfro, (z1-z0)*0.45), 3)


def anel(r, esp, z, m, x=0, y=CY):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=esp, major_segments=128, minor_segments=16, location=(x, y, z))
    o = bpy.context.object; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o


def fio(pts, esp, m):
    c = bpy.data.curves.new("f", "CURVE"); c.dimensions = "3D"; c.bevel_depth = esp; c.bevel_resolution = 4
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts)-1)
    for b, p in zip(s.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    o = bpy.data.objects.new("f", c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); return o


preto = lambda **k: mat("preto", ESC, **{"rough": 0.55, **k})
creme = lambda: mat("creme", (0.72, 0.66, 0.55), 0.6)
branco = lambda: mat("branco", (0.80, 0.77, 0.70), 0.7)
prata = lambda: mat("prata", (0.62, 0.62, 0.62), 0.28, 1.0)


# ---------- retângulo ----------
def ob_carta():
    placa(6.3, 8.55, 0, 0.05, branco(), 0.32); placa(RW, RH, 0.04, 0.07, preto(verniz=0.4, rough=0.35), 0.12)

def ob_pilha():
    random.seed(3); b = branco()
    for i in range(9): placa(5.95, 8.2, i*0.09, i*0.09+0.07, b, 0.25, random.uniform(-.16, .16), CY+random.uniform(-.16, .16), random.uniform(-4, 4))
    placa(5.95, 8.2, 0.82, 0.9, b, 0.25); placa(RW, RH, 0.89, 0.92, preto(), 0.1)

def ob_pacote():
    m = mat("foil", (0.02, 0.023, 0.03), 0.32, 0.75, relevo=0.35, escala=1.6); p = mat("solda", (0.30, 0.30, 0.32), 0.3, 1.0)
    placa(RW, RH, 0, 0.55, m, 0.08, chanfro=0.25)
    for s in (1, -1):
        for k in range(56): placa(0.07, 0.62, 0.1, 0.2, p, 0.01, -2.76 + k*0.1004, CY + s*(RH/2+0.28), 0, 0.01)

def ob_livro():
    c = mat("couro", (0.020, 0.019, 0.020), 0.5, relevo=0.6, escala=5); q = creme(); f = mat("fecho", (0.35, 0.25, 0.12), 0.35, 1)
    placa(5.75, 7.98, 0, 0.12, c, 0.12, 0.08); placa(5.62, 7.6, 0.12, 0.95, q, 0.02, 0.18); placa(RW, RH, 0.95, 1.1, c, 0.1)
    for y in (2.4, -1.2): placa(0.85, 0.34, 1.0, 1.2, f, 0.1, 2.95, y)

def ob_fichario():
    c = preto(rough=0.45, relevo=0.12, escala=40); a = prata()
    placa(6.35, 8.3, 0, 0.7, branco(), 0.1, -0.1); placa(RW, RH, 0.7, 0.8, c, 0.22)
    for y in (3.4, 0.6, -2.2):
        anel(0.42, 0.055, 0.78, a, -3.0, y).rotation_euler[0] = math.radians(68)

def ob_envelope():
    c = mat("env", (0.028, 0.034, 0.042), 0.7, relevo=0.08, escala=30); placa(RW, RH, 0, 0.12, c, 0.05)
    t = CY + RH/2; fio([(-2.78, t-0.05, 0.13), (0, t-2.5, 0.15), (2.78, t-0.05, 0.13)], 0.02, mat("dobra", (0.09, 0.1, 0.12), 0.6))
    disco(0.55, 0.12, 0.3, mat("lacre", (0.23, 0.02, 0.03), 0.35, verniz=0.6), 0, t-2.35, 0.09); anel(0.36, 0.05, 0.3, mat("lacre2", (0.23, 0.02, 0.03), 0.3), 0, t-2.35)

def ob_tv():
    c = mat("plast", (0.70, 0.62, 0.48), 0.35, verniz=0.3)
    placa(7.6, 10.1, 0, 1.2, c, 0.9, 0, CY-0.35, chanfro=0.3); placa(6.1, 8.3, 1.2, 1.3, mat("moldura", (0.32, 0.28, 0.22), 0.5), 0.6)
    placa(RW, RH, 1.28, 1.36, mat("tela", (0.012, 0.022, 0.028), 0.12, verniz=1), 0.5, chanfro=0.04)
    for x in (1.9, 2.75): disco(0.27, 1.2, 1.55, prata(), x, CY-4.75, 0.08)
    for k in range(6): placa(0.06, 0.55, 1.18, 1.23, mat("grade", (0.05, 0.05, 0.05), 0.6), 0.02, -2.8+k*0.22, CY-4.75)
    fio([(-0.3, 5.0, 0.6), (-2.2, 9.4, 0.8)], 0.05, prata()); fio([(0.3, 5.0, 0.6), (2.0, 9.4, 0.8)], 0.05, prata())

def ob_celular():
    placa(5.95, 11.6, 0, 0.5, mat("aro", (0.4, 0.4, 0.42), 0.25, 1), 0.95, 0, CY, chanfro=0.12)
    placa(RW+0.12, 11.3, 0.5, 0.53, mat("vidro", (0.010, 0.012, 0.016), 0.1, verniz=1), 0.85); placa(1.5, 0.36, 0.53, 0.54, mat("n", (0, 0, 0), 0.3), 0.18, 0, CY+5.1)

def ob_portatil():
    c = mat("casco", (0.60, 0.58, 0.54), 0.4, verniz=0.2); d = preto()
    placa(7.5, 14.6, 0, 1.0, c, 0.7, 0, CY-2.2, chanfro=0.2); placa(6.5, 8.6, 1.0, 1.08, mat("m", (0.16, 0.16, 0.19), 0.5), 0.35)
    placa(RW, RH, 1.07, 1.12, mat("tela2", (0.016, 0.024, 0.022), 0.15, verniz=1), 0.1)
    y = CY-6.5
    disco(0.85, 1.0, 1.15, d, -2.1, y, 0.1); disco(0.5, 1.15, 1.35, mat("dir", (0.12, 0.12, 0.13), 0.5), -2.1, y, 0.12)
    for dx, dy in ((0.62, 0), (-0.62, 0), (0, 0.62), (0, -0.62)): disco(0.34, 1.0, 1.2, d, 2.1+dx, y+dy, 0.1)

def ob_caixa():
    placa(6.0, 8.22, 0, 1.6, mat("cx", (0.05, 0.05, 0.055), 0.6), 0.06); placa(RW, RH, 1.6, 1.75, preto(rough=0.6, relevo=0.05, escala=60), 0.05)
    placa(RW+0.02, 0.05, 1.752, 1.76, mat("vinco", (0.1, 0.1, 0.11), 0.6), 0.01, 0, CY+3.0)


# ---------- círculo ----------
def ob_tazo():
    disco(CR+0.32, 0, 0.12, branco()); disco(CR, 0.12, 0.15, preto(verniz=0.7, rough=0.25)); anel(CR-0.25, 0.03, 0.15, prata())

def ob_moeda():
    m = mat("moeda", (0.075, 0.066, 0.055), 0.38, 0.9, relevo=0.5, escala=4); disco(CR+0.05, 0, 0.32, m, chanfro=0.05); anel(CR-0.1, 0.12, 0.32, m)
    for k in range(48):
        a = k*math.tau/48; disco(0.06, 0.3, 0.36, m, (CR-0.42)*math.cos(a), CY+(CR-0.42)*math.sin(a), 0.02, 12)

def ob_vinil():
    m = mat("vinil", (0.014, 0.014, 0.016), 0.28, verniz=0.5); disco(CR+0.02, 0, 0.1, m)
    for k in range(26): anel(1.2+k*0.073, 0.012, 0.1, m)

def ob_lente():
    m = preto(rough=0.35); disco(CR+0.75, 0, 0.8, mat("corpo", (0.05, 0.05, 0.055), 0.45)); anel(CR+0.45, 0.16, 0.8, prata()); disco(CR, 0.8, 0.86, mat("vd", (0.010, 0.013, 0.022), 0.08, verniz=1))
    for r in (2.7, 2.2): anel(r, 0.03, 0.87, m)

def ob_cafe():
    c = mat("louca", (0.78, 0.76, 0.72), 0.2, verniz=0.8); disco(CR+1.5, 0, 0.14, c, chanfro=0.06); anel(CR+0.14, 0.15, 1.5, c); disco(CR+0.2, 0.14, 1.4, c)
    disco(CR, 1.38, 1.44, mat("cafe", (0.018, 0.009, 0.005), 0.12, verniz=0.5)); fio([(3.1, 1.6, 1.0), (4.5, 1.5, 1.0), (4.4, -0.3, 1.0), (3.1, -0.4, 1.0)], 0.24, c)

def ob_botao():
    disco(CR+0.5, 0, 0.3, prata(), chanfro=0.12); disco(CR+0.12, 0.3, 0.34, mat("vao", (0.01, 0.01, 0.01), 0.8)); disco(CR, 0.3, 0.7, preto(rough=0.4), chanfro=0.2)


OBJ = {  # nome: chão
    "carta": "papel", "pilha": "concreto", "pacote": "sol", "livro": "gesso", "fichario": "papel", "envelope": "papel", "tv": "papel",
    "celular": "tecido", "portatil": "sol", "caixa": "madeira", "tazo": "sol", "moeda": "pedra", "vinil": "madeira", "lente": "concreto", "cafe": "madeira", "botao": "papel",
}


def cena(nome):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    ch = mat("chao", (1, 1, 1), 0.85, textura=OBJ[nome])
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (13.5, 24, 1); o.data.materials.append(ch)
    globals()["ob_" + nome]()
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 19.2; co = bpy.data.objects.new("c", cam); co.location = (0, 0, 20)
    s.collection.objects.link(co); s.camera = co
    l = bpy.data.lights.new("sol", "SUN"); l.energy = 3.4; l.angle = math.radians(5); l.color = (1, 0.95, 0.87)
    lo = bpy.data.objects.new("sol", l); lo.rotation_euler = (math.radians(-38), math.radians(-40), 0); s.collection.objects.link(lo)
    a = bpy.data.lights.new("area", "AREA"); a.energy = 260; a.size = 7; ao = bpy.data.objects.new("area", a); ao.location = (-7, 9, 9)
    ao.rotation_euler = (math.radians(-42), math.radians(-33), 0); s.collection.objects.link(ao)
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.86, 0.90, 1, 1); bg.inputs[1].default_value = 0.42
    s.render.engine = "CYCLES"; s.cycles.samples = 24 if PREVIA else 20; s.cycles.use_denoising = True
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "CUDA"; pr.get_devices()
        for d in pr.devices: d.use = d.type == "CUDA"
        s.cycles.device = "GPU"
    except Exception as e: print("CPU:", e)
    s.view_settings.view_transform = "Standard"
    s.render.resolution_x, s.render.resolution_y = 1080, 1920; s.render.resolution_percentage = 25 if PREVIA else 100
    s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 93
    s.render.filepath = str(RAIZ / ("out/previa" if PREVIA else "public/objetos") / f"{nome}.jpg"); bpy.ops.render.render(write_still=True)


for n in (quais[0].split(",") if quais else OBJ): cena(n)
