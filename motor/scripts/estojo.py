"""Cena 3D: carta num estojo de colecionador diante da lua. Uso (dentro da pasta do motor):
blender --background --factory-startup --gpu-backend opengl --python scripts/estojo.py -- cartas/x.png saida giro|olhos|vitrine quadros "NOME" "COLEÇÃO · ANO" "10" [--previa 0,30,60] [--olhos x,y,x,y] [--cor 7a3cff]
Saída: public/clipes/<saida>.mp4 (30 fps) ou out/previa_<saida>_<q>.png. A etiqueta é genérica de propósito: não imite a de empresas de avaliação."""
import bpy, math, random, subprocess, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent; A = sys.argv[sys.argv.index("--") + 1:]
def op(n, d=None): return A[A.index(n) + 1] if n in A else d
carta, saida, modo, N, nome, col, nota = A[:7]; N = int(N); c = op("--cor", "7a3cff"); COR = tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)); PREV = op("--previa"); OLHOS = [float(x) for x in op("--olhos", "").split(",") if x]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; L = S.collection; random.seed(3)
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: S.render.engine = e; break
    except TypeError: pass
S.eevee.taa_render_samples = int(op("--amostras", 16)); S.render.resolution_percentage = int(op("--escala", 100)); S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.fps = 30; q0, q1 = (int(x) for x in op("--de", f"0-{N - 1}").split("-")); S.frame_start, S.frame_end = q0, q1
S.view_settings.view_transform = "Standard"
def mat(n, f):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(f(t).outputs[0], o.inputs[0]); return m
def nd(t, tipo, **k):
    n = t.nodes.new("ShaderNode" + tipo)
    for a, v in k.items(): n.inputs[a.replace("_", " ")].default_value = v
    return n
def emi(cor, f): return mat("e", lambda t: nd(t, "Emission", Color=(*cor, 1), Strength=f))
def pri(cor, r, me=0): return mat("p", lambda t: nd(t, "BsdfPrincipled", Base_Color=(*cor, 1), Roughness=r, Metallic=me))
def caixa(w, h, d, m, x=0, y=0, z=0, r=.08, pai=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, scale=True)
    b = o.modifiers.new("b", "BEVEL"); b.width = min(r, d * .45); b.segments = 4; o.data.materials.append(m); o.parent = pai; return o
def plano(w, h, m, x=0, y=0, z=0, pai=None):
    me = bpy.data.meshes.new("pl"); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new()
    for i, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = p
    o = bpy.data.objects.new("pl", me); L.objects.link(o); o.location = (x, y, z); me.materials.append(m); o.parent = pai; return o
def texto(s, tam, x, z, m, pai, al="LEFT", y=-.17):
    f = bpy.data.curves.new("t", "FONT"); f.body = s; f.size = tam; f.align_x = al; f.align_y = "CENTER"; f.extrude = .002
    try: f.font = bpy.data.fonts.load("C:/Windows/Fonts/arialbd.ttf")
    except RuntimeError: pass
    o = bpy.data.objects.new("t", f); L.objects.link(o); o.location = (x, y, z); o.rotation_euler = (math.pi / 2, 0, 0); f.materials.append(m); o.parent = pai; return o
# estojo ------------------------------------------------------------
E = bpy.data.objects.new("estojo", None); L.objects.link(E)
def vidro(t):
    f = nd(t, "Fresnel", IOR=1.35); g = nd(t, "BsdfGlossy", Color=(1, 1, 1, 1), Roughness=.06); tr = nd(t, "BsdfTransparent", Color=(.94, .95, 1, 1)); x = nd(t, "MixShader"); t.links.new(f.outputs[0], x.inputs[0]); t.links.new(tr.outputs[0], x.inputs[1]); t.links.new(g.outputs[0], x.inputs[2]); return x
V = mat("vidro", vidro); V.surface_render_method = "BLENDED"
img = bpy.data.images.load(str(RAIZ / "public" / carta)); emo = []
def arte(t):
    i = t.nodes.new("ShaderNodeTexImage"); i.image = img; p = nd(t, "BsdfPrincipled", Roughness=.32); t.links.new(i.outputs[0], p.inputs["Base Color"]); t.links.new(i.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .22
    if not OLHOS: return p
    uv = nd(t, "TexCoord"); tot = None  # brilho vermelho só em volta dos olhos informados
    for x, y in zip(OLHOS[::2], OLHOS[1::2]):
        d = nd(t, "VectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (x, 1 - y, 0); t.links.new(uv.outputs["UV"], d.inputs[0]); r = nd(t, "MapRange", From_Min=.062, From_Max=.035); t.links.new(d.outputs["Value"], r.inputs["Value"])
        if tot: s = nd(t, "Math"); s.operation = "ADD"; t.links.new(tot, s.inputs[0]); t.links.new(r.outputs[0], s.inputs[1]); tot = s.outputs[0]
        else: tot = r.outputs[0]
    sep = nd(t, "SeparateColor"); t.links.new(i.outputs[0], sep.inputs[0]); dif = nd(t, "Math"); dif.operation = "SUBTRACT"; dif.use_clamp = True; t.links.new(sep.outputs[0], dif.inputs[0]); t.links.new(sep.outputs[1], dif.inputs[1])
    a = nd(t, "Math"); a.operation = "MULTIPLY"; t.links.new(tot, a.inputs[0]); li = nd(t, "MapRange", From_Min=.38, From_Max=.6); t.links.new(dif.outputs[0], li.inputs["Value"]); t.links.new(li.outputs[0], a.inputs[1]); b = nd(t, "Math"); b.operation = "MULTIPLY"; b.inputs[1].default_value = 0; t.links.new(a.outputs[0], b.inputs[0]); emo.append(b.inputs[1])
    em = nd(t, "Emission", Color=(1, .03, .05, 1)); t.links.new(b.outputs[0], em.inputs["Strength"]); ad = nd(t, "AddShader"); t.links.new(p.outputs[0], ad.inputs[0]); t.links.new(em.outputs[0], ad.inputs[1]); return ad
CW, CH = 2.5, 2.5 * img.size[1] / img.size[0]
plano(CW, CH, mat("arte", arte), 0, -.03, -.55, E); caixa(CW + .1, CH + .1, .04, pri((.02, .015, .035), .6), 0, .02, -.55, .02, E)
caixa(3.1, 5.3, .3, V, 0, 0, 0, .1, E); prata = pri((.75, .75, .85), .25, 1)
for w, h, x, z in ((3.16, .07, 0, 2.63), (3.16, .07, 0, -2.63), (.07, 5.3, 1.56, 0), (.07, 5.3, -1.56, 0)): caixa(w, h, .32, prata, x, 0, z, .02, E)
br = emi((.93, .92, .97), .85); pt = emi((.02, .02, .04), 1); rx = emi(COR, 1.3); caixa(2.72, .86, .05, br, 0, -.13, 2.02, .02, E); caixa(.8, .86, .06, rx, .96, -.13, 2.02, .02, E)
a = texto(nome, .3, -1.26, 2.17, pt, E); b = texto(col, .135, -1.26, 1.84, pt, E); texto(nota, .56, .96, 2.01, emi((1, 1, 1), 1.6), E, "CENTER", -.18)
bpy.context.view_layer.update()
for o, m in ((a, 1.75), (b, 1.75)): o.scale = (min(1, m / max(.01, o.dimensions.x)),) * 3
plano(2.9, 5, pri((.03, .015, .06), .5), 0, .05, 0, E); vb = texto(nota, 2.2, 0, -.1, rx, E, "CENTER", .12); vb.rotation_euler = (math.pi / 2, 0, math.pi)
# lua, névoa e poeira -----------------------------------------------
def lua(t):
    n = nd(t, "TexNoise", Scale=.55, Detail=9.0, Roughness=.5); co = nd(t, "TexCoord"); t.links.new(co.outputs["Object"], n.inputs["Vector"]); r = nd(t, "ValToRGB"); r.color_ramp.elements[0].position = .4; r.color_ramp.elements[1].position = .62; r.color_ramp.elements[0].color = (.5, .44, .68, 1); r.color_ramp.elements[1].color = (.98, .93, 1, 1); t.links.new(n.outputs[0], r.inputs[0]); e = nd(t, "Emission", Strength=.72); t.links.new(r.outputs[0], e.inputs[0]); return e
bpy.ops.mesh.primitive_circle_add(vertices=160, radius=3.5, fill_type="NGON", location=(.5, 8, 1.9), rotation=(math.pi / 2, 0, 0)); M = bpy.context.object; M.scale = (1.2,) * 3; M.data.materials.append(mat("lua", lua))
def halo(t):
    co = nd(t, "TexCoord"); g = nd(t, "VectorMath"); g.operation = "DISTANCE"; g.inputs[1].default_value = (.5, .5, 0); t.links.new(co.outputs["UV"], g.inputs[0]); r = nd(t, "MapRange", From_Min=.42, From_Max=.1, To_Max=1.0); r.interpolation_type = "SMOOTHERSTEP"; t.links.new(g.outputs["Value"], r.inputs["Value"]); e = nd(t, "Emission", Color=(*COR, 1), Strength=.3); tr = nd(t, "BsdfTransparent"); x = nd(t, "MixShader"); t.links.new(r.outputs[0], x.inputs[0]); t.links.new(tr.outputs[0], x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); return x
H = mat("halo", halo); H.surface_render_method = "BLENDED"; plano(24, 24, H, .5, 8.6, 1.9)
def nevoa(sem):
    def f(t):
        co = nd(t, "TexCoord"); mp = nd(t, "Mapping"); mp.inputs["Location"].default_value = (sem, sem, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=0); mp.inputs["Location"].default_value = (sem + .9 * N / 90, sem, .5 * N / 90); mp.inputs["Location"].keyframe_insert("default_value", frame=N); mp.inputs["Scale"].default_value = (1.4, 1, 2.6); t.links.new(co.outputs["UV"], mp.inputs["Vector"])
        n = nd(t, "TexNoise", Scale=2.0, Detail=3.0, Roughness=.6); t.links.new(mp.outputs[0], n.inputs["Vector"]); r = nd(t, "MapRange", From_Min=.45, From_Max=.8, To_Max=.55); t.links.new(n.outputs[0], r.inputs["Value"])
        sp = nd(t, "SeparateXYZ"); t.links.new(co.outputs["UV"], sp.inputs[0]); b = nd(t, "MapRange", From_Min=.75, From_Max=.1); t.links.new(sp.outputs[1], b.inputs["Value"]); k = nd(t, "Math"); k.operation = "MULTIPLY"; t.links.new(r.outputs[0], k.inputs[0]); t.links.new(b.outputs[0], k.inputs[1]); e = nd(t, "Emission", Color=(COR[0] * .8 + .1, COR[1] * .8 + .06, COR[2] * .8 + .1, 1), Strength=.9); tr = nd(t, "BsdfTransparent"); x = nd(t, "MixShader"); t.links.new(k.outputs[0], x.inputs[0]); t.links.new(tr.outputs[0], x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); return x
    m = mat("nevoa", f); m.surface_render_method = "BLENDED"; return m
plano(18, 14, nevoa(0), 0, 5, -5); plano(12, 9, nevoa(3.7), 0, -2.2, -6)
pm = emi((.8, .65, 1), 2.5)
for k in range(46):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=random.uniform(.008, .026), location=(random.uniform(-3, 3), random.uniform(-3, 4), random.uniform(-5, 4.5))); o = bpy.context.object; o.data.materials.append(pm); z = o.location.z; o.keyframe_insert("location", frame=0); o.location.z = z + random.uniform(.4, 1.3) * N / 90; o.location.x += random.uniform(-.4, .4); o.keyframe_insert("location", frame=N)
def luz(tipo, loc, e, cor, tam=2.0):
    d = bpy.data.lights.new("l", tipo); d.energy = e; d.color = cor
    if tipo == "AREA": d.size = tam
    o = bpy.data.objects.new("l", d); L.objects.link(o); o.location = loc; al = bpy.data.objects.new("alvo", None); L.objects.link(al); k = o.constraints.new("TRACK_TO"); k.target = al; k.track_axis = "TRACK_NEGATIVE_Z"; k.up_axis = "UP_Y"; return o
luz("AREA", (-3, -6, 4), 330, (1, .96, 1), 3); luz("AREA", (4.5, 1.5, 2), 420, COR, 2); luz("AREA", (-4.5, 2, -1), 300, (.35, .3, 1), 2); faixa = luz("AREA", (-7, -4, 1), 60, (1, 1, 1), .5); faixa.data.shape = "RECTANGLE"; faixa.data.size_y = 9; faixa.data.diffuse_factor = .5
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; next(n for n in W.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.006, .003, .016, 1)
# câmera e movimento -------------------------------------------------
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); L.objects.link(cam); S.camera = cam; cam.data.lens = 60; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.rotation_euler = (math.pi / 2, 0, 0)
sua = lambda u: u * u * (3 - 2 * u)
for f in range(N):
    u = f / max(1, N - 1); r = 0; bal = math.sin(f / 30 * 1.7)
    if modo == "giro": v = 1 - (1 - u) ** 3 if u > 0 else 0; r = -14 + 372 * v; cam.location = (0, -17.6 + 1.4 * u, -.12)
    elif modo == "olhos":
        v = sua(min(1, u / .7)); x, y = (sum(OLHOS[::2]) / len(OLHOS[::2]), sum(OLHOS[1::2]) / len(OLHOS[1::2])) if OLHOS else (.5, .3); r = 9 * (1 - v); ax, az = (x - .5) * CW, -.55 + (.5 - y) * CH; cam.location = (ax * v, -16.4 + 11.6 * v, -.12 + (az + .12) * v)
    else: r = -12 + 24 * sua(u); cam.location = (0, -17 + 1 * u, -.12)
    E.rotation_euler = (math.radians(2 * bal), 0, math.radians(r)); E.location.z = .07 * bal; E.keyframe_insert("rotation_euler", frame=f); E.keyframe_insert("location", frame=f); cam.keyframe_insert("location", frame=f); faixa.location.x = -8 + 16 * u; faixa.keyframe_insert("location", frame=f)
    for s in emo: s.default_value = 5 * sua(max(0, min(1, (u - .45) / .3))) * (.85 + .15 * math.sin(f * .9)) if modo == "olhos" else 0; s.keyframe_insert("default_value", frame=f)
CAM = op("--camada")  # "estojo": PNG transparente por ângulo (--angulos -22,0,22); "fundo": lua e névoa sem o estojo
if CAM:
    from pathlib import Path as _P
    dest = RAIZ / "public/camadas"; dest.mkdir(exist_ok=True); filhos = set(E.children_recursive); S.frame_set(N // 2); E.animation_data_clear(); cam.animation_data_clear(); faixa.animation_data_clear(); cam.location = (0, -17, 0); E.location.z = 0
    for o in S.objects:
        if o.type in ("MESH", "FONT") and (o in filhos) != (CAM == "estojo"): o.hide_render = True
    S.render.film_transparent = CAM == "estojo"; S.render.image_settings.file_format = "PNG" if CAM == "estojo" else "JPEG"; S.render.image_settings.color_mode = "RGBA" if CAM == "estojo" else "RGB"; S.eevee.taa_render_samples = 32
    if CAM == "fundo": cam.data.lens = 48
    for g in (op("--angulos", "0").split(",") if CAM == "estojo" else ["0"]):
        E.rotation_euler = (math.radians(2), 0, math.radians(float(g))); faixa.location = (-4 + float(g) * .1, -4, 1); S.render.filepath = str(dest / (f"{saida}_{CAM}{g}" + (".png" if CAM == "estojo" else ".jpg"))); bpy.ops.render.render(write_still=True)
elif PREV:
    S.render.resolution_percentage = int(op("--escala", 40))
    for q in PREV.split(","): S.frame_set(int(q)); S.render.filepath = str(RAIZ / f"out/previa_{saida}_{q}.png"); bpy.ops.render.render(write_still=True)
else:
    tmp = RAIZ / "out" / f"q3d_{saida}"; tmp.mkdir(parents=True, exist_ok=True); S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 95; S.render.filepath = str(tmp / "q"); bpy.ops.render.render(animation=True)
    out = RAIZ / "public/clipes" / f"{saida}.mp4"; out.parent.mkdir(exist_ok=True); subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "30", "-i", str(tmp / "q%04d.jpg"), "-c:v", "libx264", "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.4", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], check=True); print("CLIPE", out)
