# AYK+ hareket animasyonu: ortak yardımcılar (sahne, malzeme, kas bölgeleri, poz)
import bpy, math
from mathutils import Vector, Matrix

# Uygulamadaki MUSCLES sırası (src/app/09-kas-plaka-koc-takviye.js); no = sıra + 1, 0 = kas değil
MUSCLES = ["Göğüs", "Sırt", "Omuz", "Ön Bacak", "Arka Bacak & Kalça", "Kalf", "Biceps", "Triceps",
           "Karın", "Ön Kol", "Boyun", "İç Bacak", "Kaval"]
KAS_NO = {m: i + 1 for i, m in enumerate(MUSCLES)}
HARITA_RENK = {  # yalnız kontrol görüntüsü için ayırt edici renkler
    0: (0.08, 0.08, 0.09), 1: (0.9, 0.2, 0.2), 2: (0.2, 0.4, 0.95), 3: (0.95, 0.6, 0.1),
    4: (0.2, 0.85, 0.3), 5: (0.6, 0.25, 0.85), 6: (0.95, 0.95, 0.2), 7: (0.1, 0.85, 0.85),
    8: (0.95, 0.4, 0.7), 9: (0.95, 0.95, 0.95), 10: (0.55, 0.35, 0.2), 11: (0.4, 0.6, 0.2),
    12: (0.2, 0.25, 0.5), 13: (0.85, 0.55, 0.55),
}


def hex_lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


# ---------------------------------------------------------------- kas bölgeleri
def kas_bolgeleri_olustur(body, rig):
    """Her köşeye uygulamadaki kas grubunun numarasını yazar (nokta özniteliği 'kas_no')."""
    me = body.data
    kemikler = {b.name for b in rig.data.bones}
    grup_adi = {g.index: g.name for g in body.vertex_groups if g.name in kemikler}
    H = max(v.co.z for v in me.vertices)
    bh = {b.name: rig.matrix_world @ b.head_local for b in rig.data.bones}

    def kol_kesimi(name_side, co):
        s = name_side
        omuz = bh["upperarm01." + s]; dirsek = bh["lowerarm01." + s]
        a = dirsek - omuz
        return (co - omuz).dot(a) / a.length_squared, a.normalized()

    YUZ = ("jaw", "special", "oris", "tongue", "levator", "orbicularis", "temporalis", "oculi",
           "risorius", "eye", "head")
    sonuc = [0] * len(me.vertices)
    for v in me.vertices:
        enb, ad = 0.0, None
        for g in v.groups:
            if g.group in grup_adi and g.weight > enb:
                enb, ad = g.weight, grup_adi[g.group]
        if ad is None:
            continue
        co, n = v.co, v.normal
        side = "L" if co.x >= 0 else "R"
        sx = 1 if co.x >= 0 else -1
        z = co.z / H
        k = 0
        if ad.startswith(YUZ):
            k = 0
        elif ad.startswith("neck"):
            k = KAS_NO["Boyun"] if z < 0.93 else 0
        elif ad.startswith("shoulder01"):
            k = KAS_NO["Omuz"]
        elif ad.startswith("clavicle"):
            k = KAS_NO["Sırt"] if n.y > 0.05 else (KAS_NO["Göğüs"] if n.y < -0.35 else KAS_NO["Omuz"])
        elif ad.startswith(("upperarm01", "upperarm02")):
            t, a = kol_kesimi(side, co)
            if t < 0.32:
                k = KAS_NO["Omuz"]
            else:
                f = Vector((0, -1, 0)); f = (f - a * f.dot(a)).normalized()
                k = KAS_NO["Biceps"] if n.dot(f) >= 0 else KAS_NO["Triceps"]
        elif ad.startswith(("lowerarm01", "lowerarm02")):
            k = KAS_NO["Ön Kol"]
        elif ad.startswith(("wrist", "finger", "metacarpal", "foot", "toe")):
            k = 0
        elif ad.startswith(("spine", "breast")):
            on = n.y < -0.25
            yan = abs(n.x) > 0.75
            if on and not yan:
                if z > 0.705:
                    k = KAS_NO["Göğüs"]
                elif z > 0.545:
                    k = KAS_NO["Karın"]
                else:
                    k = 0
            elif yan and n.y < 0.2:
                k = KAS_NO["Sırt"] if z > 0.66 else (KAS_NO["Karın"] if z > 0.545 else 0)
            else:
                k = KAS_NO["Sırt"] if z > 0.545 else KAS_NO["Arka Bacak & Kalça"]
        elif ad.startswith("pelvis"):
            k = KAS_NO["Arka Bacak & Kalça"] if n.y > -0.1 else 0
        elif ad.startswith(("upperleg01", "upperleg02")):
            if n.x * sx < -0.5 and n.y > -0.75:
                k = KAS_NO["İç Bacak"]
            elif n.y < 0.05:
                k = KAS_NO["Ön Bacak"]
            else:
                k = KAS_NO["Arka Bacak & Kalça"]
        elif ad.startswith(("lowerleg01", "lowerleg02")):
            if n.y > -0.15:
                k = KAS_NO["Kalf"]
            elif n.x * sx > -0.35:
                k = KAS_NO["Kaval"]
            else:
                k = 0
        sonuc[v.index] = k

    at = me.attributes.get("kas_no") or me.attributes.new("kas_no", "INT", "POINT")
    at.data.foreach_set("value", sonuc)
    renk = me.attributes.get("kas_renk") or me.attributes.new("kas_renk", "FLOAT_COLOR", "POINT")
    for i, k in enumerate(sonuc):
        renk.data[i].color = HARITA_RENK[k] + (1.0,)
    if not me.attributes.get("vurgu"):
        me.attributes.new("vurgu", "FLOAT", "POINT")
    return sonuc


def vurgu_ayarla(body, agirliklar, yumusatma=4):
    """agirliklar: {"Ön Bacak": 1.0, "Karın": 0.4, ...} -> 'vurgu' özniteliği (kenarlar yumuşak)."""
    me = body.data
    no = [0] * len(me.vertices)
    me.attributes["kas_no"].data.foreach_get("value", no)
    deger = [0.0] * len(me.vertices)
    for i, k in enumerate(no):
        if k:
            deger[i] = float(agirliklar.get(MUSCLES[k - 1], 0.0))
    komsu = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        komsu[a].append(b); komsu[b].append(a)
    for _ in range(yumusatma):
        deger = [(deger[i] * 2 + sum(deger[j] for j in komsu[i])) / (2 + len(komsu[i])) if komsu[i] else deger[i]
                 for i in range(len(deger))]
    me.attributes["vurgu"].data.foreach_set("value", deger)
    me.update()


# ---------------------------------------------------------------- malzeme
def malzeme_kur(body):
    mat = bpy.data.materials.new("AYK_Govde")
    mat.use_nodes = True
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    bsdf = N["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.45
    for nm, val in (("Coat Weight", 0.12), ("Coat Roughness", 0.4), ("Sheen Weight", 0.15)):
        if nm in bsdf.inputs:
            bsdf.inputs[nm].default_value = val

    vurgu = N.new("ShaderNodeAttribute"); vurgu.attribute_name = "vurgu"; vurgu.attribute_type = "GEOMETRY"
    harita = N.new("ShaderNodeAttribute"); harita.attribute_name = "kas_renk"; harita.attribute_type = "GEOMETRY"
    oran = N.new("ShaderNodeMath"); oran.operation = "MULTIPLY"; oran.inputs[1].default_value = 0.78
    L.new(vurgu.outputs["Fac"], oran.inputs[0])
    renk = N.new("ShaderNodeMix"); renk.data_type = "RGBA"
    renk.inputs["A"].default_value = hex_lin("#353C41")
    renk.inputs["B"].default_value = hex_lin("#1FD1C1")
    L.new(oran.outputs[0], renk.inputs["Factor"])
    harita_ac = N.new("ShaderNodeValue"); harita_ac.name = "HaritaAc"; harita_ac.outputs[0].default_value = 0.0
    son = N.new("ShaderNodeMix"); son.data_type = "RGBA"
    L.new(harita_ac.outputs[0], son.inputs["Factor"])
    L.new(renk.outputs["Result"], son.inputs["A"])
    son.inputs["B"].default_value = (0, 0, 0, 1)   # haritada yüzey siyah, renk ışımadan
    L.new(son.outputs["Result"], bsdf.inputs["Base Color"])
    # çalışan kasa hafif ışıma; harita modunda bölge rengi düz ışıma
    isi = N.new("ShaderNodeMath"); isi.operation = "MULTIPLY"; isi.inputs[1].default_value = 0.3
    L.new(vurgu.outputs["Fac"], isi.inputs[0])
    guc = N.new("ShaderNodeMix"); guc.data_type = "FLOAT"
    L.new(harita_ac.outputs[0], guc.inputs["Factor"])
    L.new(isi.outputs[0], guc.inputs["A"]); guc.inputs["B"].default_value = 1.0
    L.new(guc.outputs["Result"], bsdf.inputs["Emission Strength"])
    ecol = N.new("ShaderNodeMix"); ecol.data_type = "RGBA"
    L.new(harita_ac.outputs[0], ecol.inputs["Factor"])
    ecol.inputs["A"].default_value = hex_lin("#1FD1C1")
    L.new(harita.outputs["Color"], ecol.inputs["B"])
    L.new(ecol.outputs["Result"], bsdf.inputs["Emission Color"])
    body.data.materials.clear(); body.data.materials.append(mat)
    return mat


def bolge_haritasi_goster(body, acik):
    body.data.materials[0].node_tree.nodes["HaritaAc"].outputs[0].default_value = 1.0 if acik else 0.0


# ---------------------------------------------------------------- sahne
def _isik(ad, tip, guc, renk, konum, hedef=(0, 0, 1.0), boy=1.5):
    d = bpy.data.lights.new(ad, tip); d.energy = guc; d.color = renk[:3]
    if tip == "AREA":
        d.size = boy
    o = bpy.data.objects.new(ad, d); bpy.context.scene.collection.objects.link(o)
    o.location = konum
    o.rotation_euler = (Vector(hedef) - Vector(konum)).to_track_quat("-Z", "Y").to_euler()
    return o


def sahne_kur(cozunurluk=720):
    sc = bpy.context.scene
    world = bpy.data.worlds.new("Siyah"); sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    _isik("Ana", "AREA", 330, (1, 1, 1), (2.2, -2.6, 2.9), boy=2.2)
    _isik("Dolgu", "AREA", 70, (0.85, 0.9, 1.0), (-2.8, -1.6, 1.4), boy=2.5)
    _isik("KenarSag", "AREA", 420, hex_lin("#7DEDE1"), (1.7, 2.3, 2.1), boy=0.8)
    _isik("KenarSol", "AREA", 320, hex_lin("#7DEDE1"), (-1.9, 2.1, 1.7), boy=0.8)
    cam_d = bpy.data.cameras.new("Kamera"); cam_d.lens = 50
    cam = bpy.data.objects.new("Kamera", cam_d); sc.collection.objects.link(cam)
    sc.camera = cam
    eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in eng else "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = sc.render.resolution_y = cozunurluk
    sc.view_settings.view_transform = "AgX"
    try:
        sc.eevee.taa_render_samples = 128
        sc.eevee.shadow_ray_count = 4
        sc.eevee.shadow_step_count = 16
        sc.eevee.use_raytracing = False   # göğüste kumlanma yapıyordu
    except Exception:
        pass


def kamera(aci_derece, mesafe=3.4, yukseklik=1.0, hedef_z=0.9):
    cam = bpy.context.scene.camera
    a = math.radians(aci_derece)
    cam.location = (math.sin(a) * mesafe, -math.cos(a) * mesafe, yukseklik)
    cam.rotation_euler = (Vector((0, 0, hedef_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- poz yardımcıları
def _guncelle():
    bpy.context.view_layer.update()


def eklem(rig, kemik, uc="head"):
    pb = rig.pose.bones[kemik]
    return rig.matrix_world @ (pb.head if uc == "head" else pb.tail)


def nisan(rig, kemik, bas, son, hedef_yon):
    """'kemik'i döndürerek bas->son doğrultusunu hedef_yon'a çevirir (dünya ekseninde)."""
    _guncelle()
    pb = rig.pose.bones[kemik]
    simdiki = (son - bas).normalized()
    q = simdiki.rotation_difference(Vector(hedef_yon).normalized())
    inv = rig.matrix_world.inverted()
    h = inv @ bas
    M = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h)
    pb.matrix = M @ pb.matrix
    _guncelle()


def dondur(rig, kemik, eksen, derece, merkez=None):
    """kemiği (ve altını) dünya ekseni etrafında döndürür; merkez verilmezse kemiğin başı."""
    _guncelle()
    pb = rig.pose.bones[kemik]
    inv = rig.matrix_world.inverted()
    h = inv @ (merkez if merkez is not None else eklem(rig, kemik))
    R = Matrix.Rotation(math.radians(derece), 4, Vector(eksen).normalized())
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    _guncelle()


def poz_sifirla(rig):
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    _guncelle()


def kollar_yanda(rig, acilma=0.16, one=0.04):
    for s, sx in (("L", 1), ("R", -1)):
        b = eklem(rig, "upperarm01." + s); d = eklem(rig, "lowerarm01." + s)
        nisan(rig, "upperarm01." + s, b, d, (acilma * sx, one, -1))
        d = eklem(rig, "lowerarm01." + s); w = eklem(rig, "wrist." + s)
        nisan(rig, "lowerarm01." + s, d, w, (acilma * 0.6 * sx, -0.12, -1))


def parmaklar_rahat(rig, buk=18):
    """Parmakları hafifçe büker, açılmış (A-pozu) parmak görüntüsünü giderir."""
    for pb in rig.pose.bones:
        n = pb.name
        if n.startswith("finger") and not n.startswith("finger1"):
            derece = buk if n[7:].startswith("-1") else buk * 1.2
            eski = pb.rotation_mode
            pb.rotation_mode = "XYZ"
            pb.rotation_euler.x += math.radians(derece)
            pb.rotation_mode = eski
        elif n.startswith("finger1"):
            eski = pb.rotation_mode
            pb.rotation_mode = "XYZ"
            pb.rotation_euler.x += math.radians(buk * 0.5)
            pb.rotation_mode = eski
    _guncelle()


def dinlenme_pozu(rig):
    poz_sifirla(rig)
    kollar_yanda(rig)
    parmaklar_rahat(rig, buk=10)
