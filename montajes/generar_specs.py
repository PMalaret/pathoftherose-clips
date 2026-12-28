#!/usr/bin/env python3
"""Genera los JSON de montar_juego.py de las semanas 1-4 (estilo «dentro del
juego», aprobado el 8/12/2026). Un sitio para todos los guiones: tiempos,
textos y variantes. Uso: python3 generar_specs.py  →  escribe semana_N/juego/*.json
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
CIERRE = 1.45          # el cierre aprobado dura ~1,45 s

def guardar(semana, nombre, spec):
    d = os.path.join(AQUI, f"semana_{semana}", "juego")
    os.makedirs(d, exist_ok=True)
    spec = dict(salida=nombre, **spec)
    with open(os.path.join(d, nombre + ".json"), "w") as f:
        json.dump(spec, f, ensure_ascii=False, indent=1)

def cinta(desde, hasta, pasos, y=330, fs=88, **kw):
    return dict(desde=desde, hasta=hasta, y=y, fs=fs, pasos=pasos, **kw)

def paso(en, texto, **kw):
    return dict(en=en, texto=texto, **kw)

def jugar(en, texto, fs=104, **kw):
    """Desenlace con la inscripción dorada de «¡Jugar!», entrando de golpe."""
    return dict(en=en, texto=texto, estilo="jugar", fs=fs, entrada="golpe", **kw)

def sello(en, **kw):
    base = dict(en=en, dx="auto", dy=105, ancho=150, rot=-14, sonido="perfecta", vol=0.85)
    base.update(kw)
    return base

def video(cuerpo, cintas, musica=None, sonidos=(), variantes=None, sfx_vol=1.0, notas=""):
    dur = round(cuerpo + CIERRE, 2)
    return dict(notas=notas, duracion=dur, sfx_vol=sfx_vol, musica=musica, sonidos=list(sonidos),
                cintas=cintas, cierre={"desde": cuerpo}, variantes=variantes or {"A": {}})

DRAGON = lambda vol=0.4: {"archivo": "musica/dragon_60s.ogg", "desde": 3.65, "vol": vol, "fundido": 0.5}
LABERINTO = lambda vol=0.35: {"archivo": "musica/laberinto.ogg", "desde": 0.0, "vol": vol, "fundido": 0.5}
MAPA = lambda vol=0.4: {"archivo": "musica/menu_mapa.ogg", "desde": 31.0, "vol": vol, "fundido": 0.5}

# ------------------------------------------------------------------ semana 1
# C1 es el v4 aprobado (semana_1/v2/c1_pasa_v4.json): se copia tal cual.

# C2 · POV: aparece el cuervo (cap. 38). Robo en 1,2-1,4 s; recupera ~4,65 s.
c2_planos = [{"clip": "jardin/momento_cuervo_recupera_caballero_cap38_sfx.mp4", "desde": 0.0, "hasta": 5.3}]
guardar(1, "c2_cuervo", dict(planos=c2_planos, **video(
    5.3,
    [cinta(0.0, 5.3, [
        paso(0.0, "¿Y ESE CUERVO?", entrada="pop"),
        paso(1.25, "¡AL LADRÓN!", sonido="pestana"),
        paso(2.3, "¿LO PERSIGUES?", sonido="pestana"),
        jugar(4.6, "¡RECUPERADA!")],
        sellos=[sello(4.6)])],
    musica=LABERINTO(0.32),
    notas="Cuervo ladrón, capítulo 38: roba una rosa y el caballero la recupera en su nido.",
    variantes={"A": {}, "B": {"planos": [dict(c2_planos[0], desde=1.15)], "duracion": round(5.3 - 1.15 + CIERRE, 2),
                              "cierre": {"desde": 5.3 - 1.15},
                              "cintas": [cinta(0.0, 4.15, [
                                  paso(0.0, "¡AL LADRÓN!", entrada="pop"),
                                  paso(1.15, "¿LO PERSIGUES?", sonido="pestana"),
                                  jugar(3.45, "¡RECUPERADA!")], sellos=[sello(3.45)])]}})))

# C3 · Sube el volumen (cap. 30): solo sonidos del juego, sin música.
c3_planos = [{"clip": "jardin/jardin_recorrido_sin_dragon_sfx.mp4", "desde": a, "hasta": b}
             for a, b in ((26.2, 27.3), (6.6, 7.4), (8.4, 9.05), (11.0, 11.75), (28.7, 29.95))]
c3_cuerpo = round(sum(p["hasta"] - p["desde"] for p in c3_planos), 2)
guardar(1, "c3_sonido", dict(planos=c3_planos, **video(
    c3_cuerpo,
    [cinta(0.0, 1.6, [paso(0.0, "SUBE EL VOLUMEN", entrada="pop")])],
    sfx_vol=1.35,
    sonidos=[{"en": c3_cuerpo - 0.9, "archivo": "musica/victoria_perfecta.ogg", "vol": 0.6}],
    notas="Monedas y rosas en cadena del capítulo 30; solo efectos del juego.",
    variantes={"A": {}, "B": {"cintas": []}})))

# C4b · Un swipe y no paras (cap. 2 con la mano del juego), para el 7/1. Primer swipe 0,53 s.
c4_planos = [{"clip": "floral/mecanica_swipe_mano_sfx.mp4", "desde": 0.0, "hasta": 5.8}]
guardar(4, "c4_swipe", dict(planos=c4_planos, **video(
    5.8,
    [cinta(0.0, 5.8, [
        paso(0.0, "UN SWIPE…", entrada="pop"),
        paso(1.2, "…Y NO PARAS HASTA EL MURO", fs=66, sonido="pestana"),
        jugar(3.6, "¿TE ATREVES?")])],
    musica=DRAGON(0.35),
    notas="La mano del juego hace cada swipe en el capítulo 2.",
    variantes={"A": {}, "B": {"cintas": [cinta(1.2, 5.8, [
        paso(1.2, "NO PARAS HASTA EL MURO", fs=70, sonido="modal_abrir"),
        jugar(3.6, "¿TE ATREVES?")])]}})))

# C4 · Sin Escudo / Con Escudo (cap. 37, pantalla partida). Picotazo a 2,0 s.
def c4(etiquetas_al_inicio):
    planos = [{"tipo": "pila", "dur": 2.7, "audio": "ambos",
               "arriba": {"clip": "jardin/momento_avispa_sin_escudo_cap37_sfx.mp4", "desde": 0.6, "banda": 0.47},
               "abajo": {"clip": "jardin/momento_avispa_con_escudo_cap37_sfx.mp4", "desde": 0.6, "banda": 0.47}}]
    t0 = 0.0 if etiquetas_al_inicio else 1.4
    cintas = [cinta(t0, 2.7, [paso(t0, "SIN ESCUDO", fs=64, entrada="pop")], y=110),
              cinta(t0, 2.7, [paso(t0, "CON ESCUDO", fs=64, entrada="pop")], y=1070),
              cinta(1.45, 2.7, [jugar(1.45, "UNA VIDA MENOS", fs=84)], y=800),
              cinta(1.45, 2.7, [jugar(1.45, "¡INTACTO!", fs=92)], y=1290)]
    if not etiquetas_al_inicio:
        cintas.append(cinta(0.0, 1.4, [paso(0.0, "¿QUÉ CAMBIA?", entrada="pop")], y=960, fs=80))
    return dict(planos=planos, cintas=cintas)
guardar(1, "c4_escudo", dict(**c4(True), **{k: v for k, v in video(
    2.7, [], musica=DRAGON(0.35),
    notas="La misma avispa del capítulo 37, con y sin Escudo.",
    variantes={"A": {}, "B": c4(False)}).items() if k != "cintas"}))

# ------------------------------------------------------------------ semana 2
# C9 · El jardín después del dragón (cap. 25, plano amplio, x3).
c9_planos = [{"clip": "jardin/fuego_plano_amplio_cap25_sfx.mp4", "desde": 0.0, "hasta": 13.8, "vel": 3.0}]
guardar(2, "c9_despues", dict(planos=c9_planos, **video(
    4.6,
    [cinta(0.0, 4.6, [
        paso(0.0, "ANTES DEL DRAGÓN…", entrada="pop"),
        jugar(3.2, "…Y DESPUÉS", fs=110)], sellos=[])],
    musica=DRAGON(0.38),
    sonidos=[{"en": 0.35, "nombre": "dragon_rugido", "vol": 0.9}],
    notas="Capítulo 25: el dragón quema el jardín entero mientras el caballero escapa (x3).",
    variantes={"A": {}, "B": {"cintas": [cinta(1.0, 4.6, [
        paso(1.0, "EL DRAGÓN NO PERDONA", sonido="modal_abrir"),
        jugar(3.2, "…Y DESPUÉS", fs=110)])]}})))

# C10 · El Tió también corre (Cagatió, cap. 40), para el 23/12.
c10_planos = [{"clip": "jardin/momento_dragon_persecucion_cagatio_cap40_sfx.mp4", "desde": 0.0, "hasta": 4.9}]
guardar(2, "c10_tio", dict(planos=c10_planos, **video(
    4.9,
    [cinta(0.0, 4.9, [
        paso(0.0, "NI EN NAVIDAD PARA", entrada="pop"),
        jugar(3.4, "¡BON NADAL!")], sellos=[sello(3.4)])],
    musica=DRAGON(0.4),
    notas="Cagatió (skin de la tienda, 45 rosas) huyendo del dragón en el capítulo 40.",
    variantes={"A": {}, "B": {"cintas": [cinta(1.0, 4.9, [
        paso(1.0, "NI EN NAVIDAD PARA", sonido="modal_abrir"),
        jugar(3.4, "¡BON NADAL!")], sellos=[sello(3.4)])]}})))

# C8 · ¿Con cuál juegas? (mosaico 2×2, cap. 48), para el 24/12 (en lugar de C11).
c8_planos = [{"tipo": "mosaico", "dur": 5.8, "desde": 0.0, "clips": [
    "jardin/mosaico_caballero_cap48_sfx.mp4", "jardin/mosaico_saci_cap48_sfx.mp4",
    "jardin/mosaico_gargola_cap48_sfx.mp4", "jardin/mosaico_cagatio_cap48_sfx.mp4"]}]
numeros = [cinta(0.0, 5.8, [paso(0.0, str(i + 1), estilo="jugar", fs=96, entrada="pop")], x=x, y=y)
           for i, (x, y) in enumerate(((90, 175), (630, 175), (90, 1135), (630, 1135)))]
guardar(2, "c8_cual", dict(planos=c8_planos, **video(
    5.8,
    numeros + [cinta(0.0, 5.8, [
        paso(0.0, "¿CON CUÁL JUEGAS?", entrada="pop"),
        paso(3.0, "COMENTA 1, 2, 3 O 4", sonido="pestana")], y=960, fs=78)],
    musica=DRAGON(0.38),
    notas="Caballero, Saci Pererê, Gárgola y Cagatió: mismo pasillo, misma ruta.",
    variantes={"A": {}, "B": {"cintas": numeros + [cinta(1.0, 5.8, [
        paso(1.0, "COMENTA 1, 2, 3 O 4", sonido="modal_abrir")], y=960, fs=78)]}})))

# C11 · ¿Quién llega por Navidad? (RETENIDO hasta que la 1.3.0 esté en producción).
c11_planos = [{"clip": "floral/momento_dragon_persecucion_floquet_de_neu_cap24_sfx.mp4", "desde": 0.0, "hasta": 4.9}]
guardar(2, "c11_navidad_RETENIDO", dict(planos=c11_planos, **video(
    4.9,
    [cinta(0.0, 4.9, [
        paso(0.0, "¿QUIÉN LLEGA POR NAVIDAD?", fs=70, entrada="pop"),
        jugar(2.8, "FLOQUET DE NEU", fs=100)], sellos=[sello(2.8, dx=0, dy=150)])],
    musica=DRAGON(0.4),
    notas="NO PUBLICAR hasta confirmar que el Especial de Navidad (1.3.0) está en producción.",
    variantes={"A": {}})))

# ------------------------------------------------------------------ semana 3
# C6 · Tres formas de caer (avispas, espinas, dragón). Se corta en el golpe,
# ANTES del pergamino de derrota (lleva «GRATIS» y «Comprar Vida»).
def derrota(nombre):
    return {"clip": f"jardin/momento_derrota_{nombre}_sfx.mp4", "desde": 1.0, "hasta": 2.45}
orden_a = [("avispa", "1/3 · AVISPAS"), ("espinas", "2/3 · ESPINAS"), ("dragon", "3/3 · DRAGÓN")]
orden_b = [("dragon", "1/3 · DRAGÓN"), ("espinas", "2/3 · ESPINAS"), ("avispa", "3/3 · AVISPAS")]
def c6(orden):
    pasos = [paso(i * 1.45, t, entrada="pop" if i == 0 else None, sonido=None if i == 0 else "pestana")
             for i, (_, t) in enumerate(orden)]
    for p in pasos:
        if p.get("entrada") is None: p.pop("entrada")
        if p.get("sonido") is None: p.pop("sonido")
    return dict(planos=[derrota(n) for n, _ in orden],
                cintas=[cinta(0.0, 4.35, [paso(0.0, "3 FORMAS DE CAER", entrada="pop")], y=300),
                        cinta(0.0, 4.35, pasos, y=450, fs=66)])
guardar(3, "c6_caer", dict(**c6(orden_a), **{k: v for k, v in video(
    4.35, [], musica=None,
    notas="Tres derrotas cortadas en el golpe; sin el pergamino de derrota.",
    variantes={"A": {}, "B": c6(orden_b)}).items() if k not in ("cintas",)}))

# C5 · ¿Por dónde irías? #1 y #2 (puzle de los capítulos 1 y 3).
def c5(clip, fin_partida, traza):
    planos = [{"clip": clip, "desde": 0.0, "hasta": 3.4},
              {"clip": clip, "desde": 4.6, "hasta": fin_partida, "vel": 2.5},
              {"clip": clip, "desde": traza[0], "hasta": traza[1]}]
    cuerpo = round(3.4 + (fin_partida - 4.6) / 2.5 + traza[1] - traza[0], 2)
    t_traza = round(3.4 + (fin_partida - 4.6) / 2.5, 2)
    a = [cinta(0.0, 3.4, [paso(0.0, "3 ROSAS. ¿POR DÓNDE?", fs=76, entrada="pop"),
                          paso(1.0, "3", fs=110, sonido="toque"), paso(1.8, "2", fs=110, sonido="toque"),
                          paso(2.6, "1", fs=110, sonido="toque")], y=300),
         cinta(t_traza, cuerpo, [jugar(t_traza, "¿LO VISTE?")], y=300)]
    b = [cinta(0.0, 3.4, [paso(0.0, "PAUSA Y PIÉNSALO", entrada="pop")], y=300),
         cinta(t_traza, cuerpo, [jugar(t_traza, "¿LO VISTE?")], y=300)]
    return planos, cuerpo, a, b
for semana, nombre, clip, fin, traza in ((3, "c5_por_donde_1", "floral/puzle_cap1_sfx.mp4", 14.6, (14.8, 16.45)),
                                          (4, "c5_por_donde_2", "floral/puzle_cap3_sfx.mp4", 14.2, (14.4, 16.0))):
    planos, cuerpo, a, b = c5(clip, fin, traza)
    guardar(semana, nombre, dict(planos=planos, **video(
        cuerpo, a, musica=LABERINTO(0.35),
        notas="Reto: el laberinto entero, cuenta atrás, la solución a x2,5 y la ruta trazada.",
        variantes={"A": {}, "B": {"cintas": b}})))

# C12 · ¿Hasta qué capítulo llegas en 2027? (mapa del 1 al 50), para el 31/12.
c12_planos = [{"clip": "general/mapa_tallo_1_50_sfx.mp4", "desde": 0.0, "hasta": 6.4}]
guardar(3, "c12_2027", dict(planos=c12_planos, **video(
    6.4,
    [cinta(0.0, 6.4, [paso(0.0, "50 CAPÍTULOS", entrada="pop"),
                      paso(3.2, "¿HASTA CUÁL LLEGAS?", fs=76, sonido="pestana")], y=1000),
     cinta(4.0, 6.4, [jugar(4.0, "EN 2027", fs=100)], y=1150)],
    musica=MAPA(0.45),
    notas="El mapa de capítulos sube por el tallo del 1 al 50.",
    variantes={"A": {}, "B": {"cintas": [
        cinta(1.0, 6.4, [paso(1.0, "¿HASTA CUÁL LLEGAS?", fs=76, sonido="modal_abrir")], y=1000),
        cinta(4.0, 6.4, [jugar(4.0, "EN 2027", fs=100)], y=1150)]}})))

# C7 · El primer día vs. al mes (cap. 25, pantalla partida).
def c7(arriba, abajo, t_arriba, t_abajo):
    return dict(planos=[{"tipo": "pila", "dur": 8.9, "audio": "abajo",
                         "arriba": {"clip": f"jardin/pantalla_partida_{arriba}_cap25_sfx.mp4", "desde": 1.0, "banda": 0.5},
                         "abajo": {"clip": f"jardin/pantalla_partida_{abajo}_cap25_sfx.mp4", "desde": 1.0, "banda": 0.5}}],
                cintas=[cinta(0.0, 8.9, [paso(0.0, t_arriba, fs=64, entrada="pop")], y=110),
                        cinta(0.0, 8.9, [paso(0.0, t_abajo, fs=64, entrada="pop")], y=1070),
                        cinta(6.4, 8.9, [jugar(6.4, "¿EN CUÁL ESTÁS?", fs=92)], y=780)])
guardar(3, "c7_primer_dia", dict(**c7("torpe", "pro", "EL PRIMER DÍA", "AL MES"), **{k: v for k, v in video(
    8.9, [], musica=DRAGON(0.35),
    notas="Capítulo 25: arriba se duda y le alcanza el fuego; abajo, swipes de quien ya sabe.",
    variantes={"A": {}, "B": c7("pro", "torpe", "AL MES", "EL PRIMER DÍA")}).items() if k != "cintas"}))

# ------------------------------------------------------------------ semana 4
# C16 · Para el vídeo y elige (Reyes, 5/1): las cartas de la tienda pasan (x2).
c16_planos = [{"clip": "general/tienda_skins_sfx.mp4", "desde": 0.0, "hasta": 6.3, "vel": 2.0}]
guardar(4, "c16_reyes", dict(planos=c16_planos, **video(
    3.15,
    [cinta(0.0, 3.15, [paso(0.0, "PARA EL VÍDEO", entrada="pop"),
                       paso(1.4, "ESA TE TRAEN LOS REYES", fs=70, sonido="pestana")], y=1500 - 160)],
    musica=DRAGON(0.38),
    notas="Las cartas de la tienda de skins pasan rápido; sin cartas «Próximamente».",
    variantes={"A": {}, "B": {"cintas": [cinta(0.0, 3.15, [paso(0.0, "¿CUÁL TE TOCA?", entrada="pop")], y=1340)]}})))

print("ok")
