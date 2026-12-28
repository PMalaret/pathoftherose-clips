#!/usr/bin/env python3
"""Montador «dentro del juego»: rótulos con las PIEZAS y ANIMACIONES del juego.

Diferencia con montar.py: aquí no hay rótulos genéricos de vídeo (letra con
contorno tipo editor, zooms, congelados ni estelas). Todo lo que se pinta
encima del juego sale de sus propios assets y reglas:

* Cinta de tela de la tienda (assets/ui/shop/art/ribbon_*.png) como NinePatch
  (extremos 22 %, franja de tela 21,5-77 %), con el texto en «Rosa Title»
  crema #faf3e6 y contorno vino, igual que `ShopRibbon`.
* Sello de lacre (assets/ui/controls/seal_close.png) que cae como el sello ✓
  de la Recompensa diaria: escala 2,4 → 1 en 0,3 s (TRANS_BACK), alfa en
  0,12 s, anillo de luz dorada y pétalos.
* Cierre: velo del juego, icono de la tienda y logo del menú
  (assets/ui/screens/title.png) que entran con el rebote de los modales
  (escala → 1 en 0,2-0,3 s, TRANS_BACK) y una cinta.
* Sonidos de SfxPlayer (assets/audio/sfx/*.wav) en cada entrada.

Uso:  montar_juego.py spec.json [--solo A]
El JSON describe base, cintas, sellos, cierre, sonidos y variantes (ver
montajes/LEEME.md). El juego (repo path-of-the-rose) se busca en
$POTR_JUEGO o en ../path-of-the-rose junto a este repositorio.
"""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
BIB = os.path.dirname(AQUI)
JUEGO = os.environ.get("POTR_JUEGO") or os.path.join(os.path.dirname(os.path.dirname(BIB)), "path-of-the-rose")
W, H, FPS = 1080, 1920, 60

def A(rel):
    return os.path.join(JUEGO, rel)

FUENTE_TITULO = A("assets/fonts/RosaTitle-Bold.ttf")
FUENTE_CUERPO = A("assets/fonts/IMFellEnglish-Regular.ttf")
CINTAS = {c: A(f"assets/ui/shop/art/ribbon_{c}.png") for c in ("crimson", "green", "pumpkin")}
SELLO = A("assets/ui/controls/seal_close.png")
LOGO = A("assets/ui/screens/title.png")
ICONO = A("assets/icon/icon.png")
SFX = A("assets/audio/sfx")

ANCHO_MAX = 940                           # ancho máximo de un rótulo (px)
CREMA = (0xFA, 0xF3, 0xE6, 255)          # ShopRibbon.TEXT_COLOR
VINO = (46, 10, 10, 230)                  # ShopRibbon outline (0.18,0.04,0.04,0.9)
SOMBRA = (31, 8, 10, 140)                 # ROSE_COUNTER_SHADOW_COLOR

# ---------------------------------------------------------------- curvas
def back_out(t, s=1.70158):
    """Tween.TRANS_BACK + EASE_OUT de Godot."""
    t = min(max(t, 0.0), 1.0) - 1.0
    return t * t * ((s + 1) * t + s) + 1

def quad_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) * (1 - t)

def lerp(a, b, k):
    return a + (b - a) * k

# ---------------------------------------------------------------- piezas
_cache = {}

def fuente(ruta, size):
    k = (ruta, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(ruta, size)
    return _cache[k]

def texto_cinta(texto, fs):
    """Texto de ShopRibbon: Rosa Title crema, contorno vino fino y sombra."""
    f = fuente(FUENTE_TITULO, fs)
    borde = max(2, round(fs * 0.075))
    l, t, r, b = f.getbbox(texto, stroke_width=borde)
    pad = borde * 3
    w, h = r - l + pad * 2, b - t + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - l, pad - t + round(fs * 0.06)), texto, font=f, fill=SOMBRA,
                            stroke_width=borde + 2, stroke_fill=SOMBRA)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(fs * 0.03)))
    ImageDraw.Draw(im).text((pad - l, pad - t), texto, font=f, fill=CREMA, stroke_width=borde, stroke_fill=VINO)
    return im, (pad - l, pad - t)

ORO_JUGAR = (0xE8, 0xA8, 0x3C, 255)       # UITheme.ACCENT_GOLD («¡Jugar!»)
TALLO = (0x1E, 0x3F, 0x1C, 255)           # UITheme.STEM_GREEN_DARK
SOMBRA_JUGAR = (15, 31, 13, 115)          # PLAY_SHADOW_COLOR
HALO_PERGAMINO = (250, 242, 224, 235)     # CAPTION_HALO_COLOR (rótulos del mapa)
TEXTO_OSCURO = (0x3A, 0x2A, 0x1C, 255)    # UITheme.TEXT_DARK

def inscripcion(texto, fs, estilo="jugar"):
    """«¡Jugar!» del mapa (oro + contorno verde de tallo + sombra verde) o
    «Capítulo N» (texto oscuro con halo de pergamino)."""
    key = ("insc", texto, fs, estilo)
    if key in _cache:
        return _cache[key]
    jugar = estilo == "jugar"
    f = fuente(FUENTE_TITULO if estilo != "cuerpo" else FUENTE_CUERPO, fs)
    borde = max(2, round(fs * (0.095 if jugar else 0.11)))
    fill, linea, sombra = (ORO_JUGAR, TALLO, SOMBRA_JUGAR) if jugar else (TEXTO_OSCURO, HALO_PERGAMINO, (41, 26, 13, 90))
    l, t, r, b = f.getbbox(texto, stroke_width=borde)
    pad = borde * 4
    w, h = r - l + pad * 2, b - t + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - l, pad - t + round(fs * 0.09)), texto, font=f, fill=sombra, stroke_width=borde + 2, stroke_fill=sombra)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(1, fs * 0.03))))
    ImageDraw.Draw(im).text((pad - l, pad - t), texto, font=f, fill=fill, stroke_width=borde, stroke_fill=linea)
    if jugar:
        # brillo de inscripción: degradado claro arriba en el relleno
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((pad - l, pad - t), texto, font=f, fill=255)
        g = Image.new("RGBA", (w, h), (255, 244, 210, 0)); px = g.load()
        top, bot = pad - t + f.getbbox(texto)[1], pad - t + f.getbbox(texto)[3]
        for y in range(h):
            k = (y - top) / max(1, bot - top)
            a = int(150 * max(0.0, 1 - k * 2.2))
            for x in range(w):
                px[x, y] = (255, 244, 210, a)
        g.putalpha(Image.composite(g.split()[3], Image.new("L", (w, h), 0), m))
        im.alpha_composite(g)
    _cache[key] = im
    return im

def halo_pergamino(im, radio):
    """Contorno crema alrededor de una silueta (halo de pergamino del mapa)."""
    a = im.split()[3].point(lambda v: 255 if v > 40 else 0)
    pad = radio * 2
    big = Image.new("L", (im.width + pad * 2, im.height + pad * 2), 0); big.paste(a, (pad, pad))
    dil = big.filter(ImageFilter.MaxFilter(radio * 2 + 1)).filter(ImageFilter.GaussianBlur(radio * 0.35))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sombra = Image.new("RGBA", big.size, (26, 11, 8, 255)); sombra.putalpha(dil.point(lambda v: v * 0.5))
    capa = Image.new("RGBA", big.size, (0, 0, 0, 0)); capa.alpha_composite(sombra, (0, round(radio * 0.8)))
    out.alpha_composite(capa.filter(ImageFilter.GaussianBlur(radio)))
    crema = Image.new("RGBA", big.size, HALO_PERGAMINO); crema.putalpha(dil.point(lambda v: round(v * 0.94)))
    out.alpha_composite(crema)
    out.alpha_composite(im, (pad, pad))
    return out

def cinta(texto, color, fs):
    """Cinta ilustrada de la tienda (NinePatch horizontal) con su texto."""
    key = ("cinta", texto, color, fs)
    if key in _cache:
        return _cache[key]
    tex = Image.open(CINTAS[color]).convert("RGBA")
    tw, th = tex.size
    band_top, band_bot = 0.215, 0.77
    sl = sr = round(0.22 * tw)
    inset = 0.12 * tw
    f = fuente(FUENTE_TITULO, fs)
    asc, desc = f.getmetrics()
    borde = max(2, round(fs * 0.075))
    line_h = asc + desc + borde
    band_h = line_h * 0.86
    k = band_h / ((band_bot - band_top) * th)
    txt, _ = texto_cinta(texto, fs)
    tl, tt, tr, tb = f.getbbox(texto, stroke_width=borde)
    text_w = tr - tl
    width = max((sl + sr) * k, inset * 2 * k + text_w + fs * 0.9)
    # NinePatch a escala de textura y después escala uniforme k.
    cw = max(1, round(width / k) - sl - sr)
    np_ = Image.new("RGBA", (sl + cw + sr, th), (0, 0, 0, 0))
    np_.paste(tex.crop((0, 0, sl, th)), (0, 0))
    np_.paste(tex.crop((sl, 0, tw - sr, th)).resize((cw, th), Image.LANCZOS), (sl, 0))
    np_.paste(tex.crop((tw - sr, 0, tw, th)), (sl + cw, 0))
    out_w, out_h = round(np_.width * k), round(th * k)
    base = np_.resize((out_w, out_h), Image.LANCZOS)
    # sombra suave de la cinta sobre el juego (profundidad)
    margen = round(fs * 0.5)
    im = Image.new("RGBA", (out_w + margen * 2, out_h + margen * 2), (0, 0, 0, 0))
    a = base.split()[3].point(lambda v: v * 0.45)
    sombra = Image.new("RGBA", base.size, (20, 6, 4, 255)); sombra.putalpha(a)
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); capa.alpha_composite(sombra, (margen, margen + round(fs * 0.12)))
    im.alpha_composite(capa.filter(ImageFilter.GaussianBlur(fs * 0.12)))
    im.alpha_composite(base, (margen, margen))
    # texto centrado en la franja de tela (ajuste óptico +1 como el juego)
    cy = margen + (band_top * th + (band_bot - band_top) * th * 0.5) * k
    im.alpha_composite(txt, (round(margen + (out_w - txt.width) / 2), round(cy - txt.height / 2 + fs * 0.04)))
    _cache[key] = im
    return im

def sprite(ruta, ancho):
    key = ("sprite", ruta, ancho)
    if key not in _cache:
        im = Image.open(ruta).convert("RGBA")
        _cache[key] = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    return _cache[key]

def halo(r):
    """_halo_texture() de la Recompensa diaria: radial dorado 0.95→0.45→0."""
    key = ("halo", r)
    if key in _cache:
        return _cache[key]
    im = Image.new("RGBA", (r * 2, r * 2), (0, 0, 0, 0))
    px = im.load()
    for y in range(r * 2):
        for x in range(r * 2):
            d = math.hypot(x - r + 0.5, y - r + 0.5) / r
            if d >= 1:
                continue
            if d < 0.45:
                k = d / 0.45; c = (255, lerp(237, 204, k), lerp(168, 115, k), lerp(0.95, 0.45, k))
            else:
                k = (d - 0.45) / 0.55; c = (255, lerp(204, 191, k), lerp(115, 102, k), lerp(0.45, 0.0, k))
            px[x, y] = (int(c[0]), int(c[1]), int(c[2]), int(c[3] * 255))
    _cache[key] = im
    return im

def pegar(lienzo, im, cx, cy, escala=1.0, alfa=1.0, rot=0.0):
    if escala <= 0.01 or alfa <= 0.003:
        return
    if abs(escala - 1) > 0.002:
        im = im.resize((max(1, round(im.width * escala)), max(1, round(im.height * escala))), Image.BICUBIC)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alfa < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: round(v * alfa)))
    lienzo.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))

def petalo(size, color, rot):
    im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((size * 0.5, size * 0.2, size * 1.5, size * 1.8), fill=color)
    d.ellipse((size * 0.75, size * 0.45, size * 1.15, size * 1.1), fill=tuple(min(255, c + 40) for c in color[:3]) + (color[3],))
    return im.rotate(rot, resample=Image.BICUBIC)

# ---------------------------------------------------------------- cierre
# Plantilla de cierre por defecto, APROBADA por el dueño el 08/12/2026 (v4 de
# «¿Pasa o no pasa?»): velo, icono pequeño, logo del menú protagonista con halo
# de pergamino, cinta «¡YA DISPONIBLE!» e insignia oficial de Google Play del
# idioma sobre luz dorada, sin caja. Nunca «gratis» ni compras. Un vídeo solo
# necesita `"cierre": {"desde": t}` (y `"idioma"` si no es es).
CIERRE_POR_DEFECTO = {
    "idioma": "es", "velo": 0.6, "icono": 230, "logo": 860, "ys": [560, 790, 960, 0],
    "color": "crimson", "fs": 58, "insignia_ancho": 430, "y_insignia": 1120, "insignia_en": 0.5,
    "sonidos": [["modal_abrir", 0.08, 1.0], ["toque", 0.36, 1.0], ["rosa_llega", 0.5, 0.8]],
}
# Solo «es» está aprobado; el resto, revisar con el glosario antes de publicar.
CIERRE_TEXTO = {"es": "¡YA DISPONIBLE!", "ca": "JA DISPONIBLE!", "en": "OUT NOW!",
                "pt-BR": "JÁ DISPONÍVEL!", "id": "SUDAH TERSEDIA!"}
CIERRE_INSIGNIA = {"es": "Spanish", "ca": "Catalan", "en": "English",
                   "pt-BR": "Portuguese-Brazil", "id": "Indonesian"}

def cierre_completo(cz):
    out = dict(CIERRE_POR_DEFECTO); out.update(cz)
    idioma = out["idioma"]
    out.setdefault("texto", CIERRE_TEXTO[idioma])
    out.setdefault("insignia", f"marca/google_play_{CIERRE_INSIGNIA[idioma]}.png")
    return out

# ---------------------------------------------------------------- escena
class Escena:
    def __init__(self, spec):
        if spec.get("cierre"):
            spec = dict(spec); spec["cierre"] = cierre_completo(spec["cierre"])
        self.spec = spec
        self.sonidos = []          # (t, archivo, vol)

    def sonar(self, t, nombre, vol=1.0):
        if nombre:
            self.sonidos.append((t, os.path.join(SFX, nombre + ".wav"), vol))

    # Cintas: [{desde, hasta, y, fs, pasos:[{en, texto, color, sonido}]}]
    def cinta_en(self, lienzo, c, t):
        if t < c["desde"] or t >= c["hasta"]:
            return
        paso = None
        for p in c["pasos"]:
            if t >= p["en"]:
                paso = p
        if paso is None:
            return
        fs = paso.get("fs", c.get("fs", 88))
        if paso.get("estilo", "cinta") == "cinta":
            # cabe siempre: la tela (sin su sombra) no pasa de ANCHO_MAX
            while True:
                im = cinta(paso["texto"], paso.get("color", "crimson"), fs)
                if im.width - 2 * round(fs * 0.5) <= ANCHO_MAX or fs <= 40:
                    break
                fs -= 4
        else:
            while True:
                im = inscripcion(paso["texto"], fs, paso["estilo"])
                if im.width <= ANCHO_MAX + 40 or fs <= 40:
                    break
                fs -= 4
        dt = t - paso["en"]
        primero = paso is c["pasos"][0]
        if paso.get("entrada") == "pop" or (primero and c.get("entrada") == "pop"):
            # visible y legible desde su primer fotograma: solo el rebote 1,1 → 1
            k = back_out(dt / 0.22)
            y = c["y"] + paso.get("dy", 0); esc = lerp(1.1, 1.0, k); alfa = 1.0
        elif paso.get("entrada") == "golpe":
            # entra grande y se asienta (como el sello / el «¡Jugar!» que late)
            k = back_out(dt / 0.26)
            y = c["y"] + paso.get("dy", 0); esc = lerp(1.6, 1.0, k); alfa = min(1.0, dt / 0.08)
        elif primero and c.get("entrada", "cae") == "cae":
            # el pendón baja y rebota (modal: TRANS_BACK 0,26 s)
            k = back_out(dt / 0.26)
            y = lerp(c["y"] - 70, c["y"], k)
            esc = lerp(1.12, 1.0, k)
            alfa = min(1.0, 0.55 + dt / 0.08)
        else:
            # cambio de texto: «pop» del botón de compra (1.08 → 1, 0,22 s)
            k = back_out(dt / 0.22)
            y = c["y"]; esc = lerp(1.1, 1.0, k); alfa = 1.0
        sal = c["hasta"] - t
        if sal < 0.18:
            alfa *= sal / 0.18
        temblor = 0
        for s in c.get("sellos", []):
            ds = t - s["en"] - 0.14
            if 0.2 <= ds < 0.32:      # el golpe del sello sacude la cinta
                temblor = round(6 * math.sin((ds - 0.2) / 0.12 * math.pi * 3) * (1 - (ds - 0.2) / 0.12))
        pegar(lienzo, im, c.get("x", W / 2) + temblor, y, esc, alfa)
        self.ancho_paso = im.width

    def sello_en(self, lienzo, c, s, t):
        """Sello de lacre que cae como el ✓ de la Recompensa diaria."""
        if t < s["en"] or t >= c["hasta"]:
            return
        dt = t - s["en"]
        dx = s.get("dx", 0)
        if dx == "auto":
            dx = getattr(self, "ancho_paso", 600) / 2 + s.get("ancho", 170) * 0.18
        cx = min(c.get("x", W / 2) + dx, W - s.get("ancho", 170) * 0.62); cy = c["y"] + s.get("dy", 0)
        # anillo de luz dorada (0,4 → 1,6 en 0,5 s; se apaga desde 0,08 s)
        if dt < 0.6:
            k = quad_out(dt / 0.5)
            pegar(lienzo, halo(150), cx, cy, lerp(0.4, s.get("anillo", 1.9), k), max(0.0, 1 - max(0.0, dt - 0.08) / 0.55))
        # pétalos que estallan y caen
        rnd = random.Random(s.get("semilla", 7))
        for i in range(s.get("petalos", 16)):
            ang = rnd.uniform(0, math.tau); vel = rnd.uniform(260, 620)
            vida = rnd.uniform(0.7, 1.1)
            if dt > vida:
                continue
            x = cx + math.cos(ang) * vel * dt
            y = cy + math.sin(ang) * vel * dt + 520 * dt * dt
            col = rnd.choice([(176, 24, 40, 255), (204, 46, 58, 255), (140, 18, 32, 255)])
            p = petalo(rnd.randint(10, 17), col, rnd.uniform(0, 360) + dt * rnd.uniform(-400, 400))
            pegar(lienzo, p, x, y, 1.0, 1 - (dt / vida) ** 2)
        # el sello: escala 2,4 → 1 en 0,3 s (TRANS_BACK), alfa en 0,12 s, retraso 0,14 s
        ds = dt - 0.14
        if ds < 0:
            return
        esc = lerp(2.4, 1.0, back_out(ds / 0.3))
        alfa = min(1.0, ds / 0.12)
        sal = c["hasta"] - t
        if sal < 0.18:
            alfa *= sal / 0.18
        pegar(lienzo, sprite(SELLO, s.get("ancho", 170)), cx, cy, esc, alfa, s.get("rot", -12))

    def cierre_en(self, lienzo, cz, t):
        """Velo + icono de la tienda + logo del menú + cinta."""
        t0 = cz["desde"]
        if t < t0:
            return
        dt = t - t0
        velo = min(1.0, dt / 0.25) * cz.get("velo", 0.72)
        if velo > 0:
            v = Image.new("RGBA", (W, H), (26, 11, 8, round(255 * velo)))
            lienzo.alpha_composite(v)
        ys = list(cz.get("ys", (640, 950, 1135, 1235)))
        y_icono, y_logo, y_cinta, y_linea = ys[:4]
        # halo cálido detrás del icono (profundidad) y anillo de entrada
        ti = dt - 0.08
        if ti >= 0 and cz.get("icono", 330):
            pegar(lienzo, halo(260), W / 2, y_icono, lerp(0.6, 1.25, quad_out(ti / 0.4)), 0.55 * min(1, ti / 0.2))
            if ti < 0.6:
                pegar(lienzo, halo(150), W / 2, y_icono, lerp(0.4, 2.4, quad_out(ti / 0.5)), max(0.0, 1 - max(0.0, ti - 0.08) / 0.5))
            k = back_out(ti / 0.3)
            pegar(lienzo, sprite(ICONO, cz.get("icono", 330)), W / 2, y_icono, lerp(0.55, 1.0, k), min(1.0, ti / 0.1))
        tl = dt - 0.2
        if tl >= 0:
            k = back_out(tl / 0.26)
            key = ("logo_halo", cz.get("logo", 900))
            if key not in _cache:
                _cache[key] = halo_pergamino(sprite(LOGO, cz.get("logo", 900)), 9)
            pegar(lienzo, _cache[key], W / 2, y_logo, lerp(0.7, 1.0, k), min(1.0, tl / 0.1))
        tc = dt - 0.36
        if tc >= 0:
            k = back_out(tc / 0.26)
            im = cinta(cz["texto"], cz.get("color", "crimson"), cz.get("fs", 60))
            pegar(lienzo, im, W / 2, lerp(y_cinta - 60, y_cinta, k), lerp(1.12, 1.0, k), min(1.0, 0.5 + tc / 0.08))
        # Insignia OFICIAL de Google Play, tal cual (sin recolorear ni deformar):
        # se integra con la luz del juego, no con una caja: charco de luz dorada
        # detrás (el halo de la Recompensa diaria) y sombra suave que la asienta.
        tb = dt - cz.get("insignia_en", 0.5)
        if tb >= 0 and cz.get("insignia"):
            y_ins = cz.get("y_insignia", 1260)
            ins = sprite(os.path.join(BIB, cz["insignia"]), cz.get("insignia_ancho", 440))
            luz = min(1.0, tb / 0.25)
            pegar(lienzo, halo(300), W / 2, y_ins, lerp(0.8, 1.3, quad_out(tb / 0.4)), 0.62 * luz)
            key = ("ins_sombra", cz["insignia"], ins.width)
            if key not in _cache:
                m = 40
                sh = Image.new("RGBA", (ins.width + m * 2, ins.height + m * 2), (0, 0, 0, 0))
                a = ins.split()[3].point(lambda v: v * 0.55)
                blk = Image.new("RGBA", ins.size, (20, 8, 4, 255)); blk.putalpha(a)
                sh.alpha_composite(blk, (m, m + 8))
                sh = sh.filter(ImageFilter.GaussianBlur(12))
                sh.alpha_composite(ins, (m, m))
                _cache[key] = sh
            k = back_out(tb / 0.26)
            pegar(lienzo, _cache[key], W / 2, lerp(y_ins + 40, y_ins, k), lerp(0.85, 1.0, k), min(1.0, tb / 0.1))
        tn = dt - 0.5
        if tn >= 0 and cz.get("linea"):
            im = inscripcion(cz["linea"], cz.get("linea_fs", 34), "mapa")
            pegar(lienzo, im, W / 2, y_linea, 1.0, min(1.0, tn / 0.2))

    def fotograma(self, t):
        lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for c in self.spec.get("cintas", []):
            self.cinta_en(lienzo, c, t)
            for s in c.get("sellos", []):
                self.sello_en(lienzo, c, s, t)
        if self.spec.get("cierre"):
            self.cierre_en(lienzo, self.spec["cierre"], t)
        return lienzo

    def programar_sonidos(self):
        for c in self.spec.get("cintas", []):
            for p in c["pasos"]:
                self.sonar(p["en"], p.get("sonido"), p.get("vol", 0.9))
            for s in c.get("sellos", []):
                self.sonar(s["en"] + 0.14 + s.get("retraso_sonido", 0.0), s.get("sonido", "perfecta"), s.get("vol", 0.9))
        cz = self.spec.get("cierre")
        if cz:
            for nombre, dt, vol in cz.get("sonidos", [("modal_abrir", 0.08, 1.0), ("toque", 0.36, 1.0)]):
                self.sonar(cz["desde"] + dt, nombre, vol)
        for s in self.spec.get("sonidos", []):
            if "archivo" in s:   # pista de biblioteca/ (p. ej. musica/victoria_perfecta.ogg)
                self.sonidos.append((s["en"], os.path.join(BIB, s["archivo"]), s.get("vol", 1.0)))
            else:
                self.sonar(s["en"], s["nombre"], s.get("vol", 1.0))

# ---------------------------------------------------------------- montaje
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:]); raise SystemExit(r.returncode)
    return r

def plano_a_mkv(p, out, tmp, i):
    """Un plano del juego, sin efectos: tramo a velocidad real ("vel" solo si
    hace falta), pantalla partida ("pila") o mosaico 2×2 ("mosaico")."""
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
    tipo = p.get("tipo", "tramo")
    if tipo == "tramo":
        dur = (p["hasta"] - p["desde"]) / p.get("vel", 1.0)
        vel = p.get("vel", 1.0)
        af = f"aresample=48000,atempo={vel}" if abs(vel - 1) > 1e-3 else "aresample=48000"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(p["desde"]), "-t", str(p["hasta"] - p["desde"]), "-i", os.path.join(BIB, p["clip"]),
             "-vf", f"setpts=(PTS-STARTPTS)/{vel},fps={FPS},setsar=1", "-af", af + f",apad,atrim=duration={dur}", *enc, out])
        return dur
    dur = p["dur"]
    if tipo == "pila":
        partes = [p["arriba"], p["abajo"]]
        ins = []
        for q in partes:
            ins += ["-ss", str(q.get("desde", 0)), "-t", str(dur), "-i", os.path.join(BIB, q["clip"])]
        fc = []
        for j, q in enumerate(partes):
            y0 = min(max(0, round(q.get("banda", 0.5) * H - H / 4)), H // 2)
            fc.append(f"[{j}:v]fps={FPS},setsar=1,crop={W}:{H // 2}:0:{y0}[v{j}]")
        # filo dorado del juego entre las dos mitades
        fc.append(f"[v0][v1]vstack,drawbox=x=0:y={H // 2 - 4}:w={W}:h=8:color=0xe8b75a@1:t=fill,"
                  f"drawbox=x=0:y={H // 2 - 6}:w={W}:h=2:color=0x2a1408@0.8:t=fill,drawbox=x=0:y={H // 2 + 4}:w={W}:h=2:color=0x2a1408@0.8:t=fill[v]")
        mezcla = p.get("audio", "ambos")
        if mezcla == "ambos":
            fc.append(f"[0:a][1:a]amix=inputs=2:normalize=0,aresample=48000,apad,atrim=duration={dur}[a]")
        else:
            fc.append(f"[{0 if mezcla == 'arriba' else 1}:a]aresample=48000,apad,atrim=duration={dur}[a]")
        run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", str(dur), *enc, out])
        return dur
    if tipo == "mosaico":
        ins = []
        for c in p["clips"]:
            ins += ["-ss", str(p.get("desde", 0)), "-t", str(dur), "-i", os.path.join(BIB, c)]
        fc = [f"[{j}:v]fps={FPS},setsar=1,scale={W // 2}:{H // 2}:flags=lanczos[v{j}]" for j in range(4)]
        fc.append(f"[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0,"
                  f"drawbox=x={W // 2 - 4}:y=0:w=8:h={H}:color=0xe8b75a@1:t=fill,drawbox=x=0:y={H // 2 - 4}:w={W}:h=8:color=0xe8b75a@1:t=fill[v]")
        fc.append(f"[0:a]aresample=48000,apad,atrim=duration={dur}[a]")
        run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", str(dur), *enc, out])
        return dur
    raise SystemExit("tipo de plano desconocido: " + tipo)

def montar(spec, salida, tmp):
    dur = spec["duracion"]
    planos = spec.get("planos") or [dict(spec["base"], tipo="tramo")]
    # 1) planos del juego con cortes secos; si acaban antes que el vídeo, se
    #    sostiene el último fotograma (queda bajo el velo del cierre).
    trozos, total = [], 0.0
    for i, p in enumerate(planos):
        out = os.path.join(tmp, f"plano{i}.mkv")
        total += plano_a_mkv(p, out, tmp, i)
        trozos.append(out)
    ins = []
    for t in trozos:
        ins += ["-i", t]
    n = len(trozos)
    concat = "".join(f"[{j}:v][{j}:a]" for j in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca]"
    fondo = os.path.join(tmp, "fondo.mkv")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex",
         concat + f";[cv]tpad=stop_mode=clone:stop_duration={max(0.0, dur - total) + 0.1},trim=duration={dur},setpts=PTS-STARTPTS[v];"
         f"[ca]apad,atrim=duration={dur}[a]", "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-c:a", "pcm_s16le", fondo])
    # 2) capas del juego, fotograma a fotograma (RGBA crudo → qtrle)
    esc = Escena(spec)
    capa = os.path.join(tmp, "capa.mov")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "qtrle", capa], stdin=subprocess.PIPE)
    n = round(dur * FPS)
    vacio = Image.new("RGBA", (W, H), (0, 0, 0, 0)).tobytes()
    for i in range(n):
        im = esc.fotograma(i / FPS)
        p.stdin.write(im.tobytes() if im.getbbox() else vacio)
    p.stdin.close(); p.wait()
    # 3) audio: efectos del clip + música + sonidos del juego
    esc.programar_sonidos()
    entradas = ["-i", fondo, "-i", capa]
    filtros = [f"[0:a]volume={spec.get('sfx_vol', 1.0)}[a0]"]
    mezcla = ["[a0]"]
    idx = 2
    mus = spec.get("musica")
    if mus:
        entradas += ["-ss", str(mus.get("desde", 0)), "-i", os.path.join(BIB, mus["archivo"])]
        fo = mus.get("fundido", 0.45)
        filtros.append(f"[{idx}:a]atrim=duration={dur},asetpts=PTS-STARTPTS,volume={mus.get('vol', 0.45)},"
                       f"afade=t=out:st={dur - fo}:d={fo}[am]")
        mezcla.append("[am]"); idx += 1
    for j, (t, archivo, vol) in enumerate(esc.sonidos):
        entradas += ["-i", archivo]
        ms = round(t * 1000)
        filtros.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{j}]")
        mezcla.append(f"[s{j}]"); idx += 1
    filtros.append("".join(mezcla) + f"amix=inputs={len(mezcla)}:normalize=0:duration=first,"
                   f"atrim=duration={dur},alimiter=limit=0.92[aout]")
    filtros.append("[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[vout]")
    run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros),
         "-map", "[vout]", "-map", "[aout]", "-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "17",
         "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", "-t", str(dur), salida])
    # 4) hoja de fotogramas y primer fotograma para revisar
    raiz = salida[:-4]
    run(["ffmpeg", "-v", "error", "-y", "-i", salida, "-vf", f"fps=12/{dur},scale=270:-1,tile=6x2", "-frames:v", "1", raiz + "_hoja.jpg"])
    run(["ffmpeg", "-v", "error", "-y", "-i", salida, "-frames:v", "1", "-q:v", "2", raiz + "_f0.jpg"])

def fusionar(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = fusionar(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return out

def main():
    args = sys.argv[1:]
    ruta = args[0]
    solo = args[args.index("--solo") + 1] if "--solo" in args else None
    spec = json.load(open(ruta))
    carpeta = os.path.dirname(os.path.abspath(ruta))
    nombre = spec.get("salida") or os.path.splitext(os.path.basename(ruta))[0]
    variantes = spec.pop("variantes", {"A": {}})
    tmp = os.path.join(carpeta, ".tmp_" + nombre)
    os.makedirs(tmp, exist_ok=True)
    for v, over in variantes.items():
        if solo and v != solo:
            continue
        s = fusionar(spec, over)
        salida = os.path.join(carpeta, f"{nombre}_{v}.mp4")
        montar(s, salida, tmp)
        print(salida)
    subprocess.run(["rm", "-rf", tmp])

if __name__ == "__main__":
    main()
