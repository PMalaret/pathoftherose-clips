#!/usr/bin/env python3
"""Escribe semana_N/TEXTOS.md (títulos, descripciones, comentarios fijados y
días) con el recuento de caracteres calculado, no a ojo."""
import os, subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
TAGS = "#pathoftherose #juegosmoviles #laberinto #santjordi"
CTA = "📲 Busca «Path of the Rose» en Google Play · Disponible en Android"
MUSICA = {
    "dragon": 'Música: "Heroic Moment", Stefan Grossmann (OpenGameArt), CC BY 4.0',
    "laberinto": 'Música: "For the King", Alexandr Zhelanov (OpenGameArt), CC BY 4.0',
    "mapa": 'Música: "Royal Mischief Waltz", aroldv (OpenGameArt), CC BY 4.0',
    None: None,
}

def dur(semana, nombre, v):
    f = os.path.join(AQUI, f"semana_{semana}", "juego", f"{nombre}_{v}.mp4")
    if not os.path.exists(f):
        return "?"
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                       capture_output=True, text=True)
    return f"{float(r.stdout):.1f}".replace(".", ",")

def bloque(semana, v):
    desc = v["texto"] + "\n\n" + CTA + "\n\n" + TAGS + " " + v["tag"]
    if MUSICA[v["musica"]]:
        desc += "\n\n" + MUSICA[v["musica"]]
    out = [f"## {v['dia']} · {v['id']} «{v['titulo']}» — {v['via']}",
           f"- **Archivo:** `juego/{v['archivo']}_A.mp4` ({dur(semana, v['archivo'], 'A')} s). "
           f"La B (`juego/{v['archivo']}_B.mp4`, {dur(semana, v['archivo'], 'B')} s: {v['b']}) va a Instagram como Reel de prueba.",
           f"- **Qué se ve:** {v['ve']}",
           f"- **Título TikTok:** {v['tt']} ({len(v['tt'])} car.)",
           f"- **Título YouTube:** {v['yt']} ({len(v['yt'])} car.)",
           f"- **Descripción** ({len(desc)} car.):", "", "```", desc, "```",
           f"- **Comentario fijado:** «{v['fijado']}»"]
    if not MUSICA[v["musica"]]:
        out.append("- Sin cita de música: solo efectos del juego (propios, CC0 o Pixabay; no piden atribución).")
    if v.get("nota"):
        out.append(f"- **Ojo:** {v['nota']}")
    return "\n".join(out)

CABECERA = """Para validar: **nada está programado**. Cada vídeo tiene dos variantes:
- **A** se publica en TikTok y YouTube (y en Instagram como Reel normal);
- **B** va como **Reel de prueba** de Instagram el mismo día (solo lo ven quienes no siguen la cuenta).

A las 48 h, compara en Metricool cuánta gente se va en 3 s en el Reel de A y en el de prueba de B.

Estilo «dentro del juego» (aprobado el 8/12/2026): rótulos con la cinta de la tienda, la inscripción de «¡Jugar!», el sello de lacre y los sonidos del juego; juego a velocidad real; cierre de 1,45 s con icono, logo, «¡YA DISPONIBLE!» e insignia de Google Play. Nunca «gratis» ni mención a compras.

Montaje: `../../biblioteca/herramientas/montar_juego.py juego/<vídeo>.json` (los JSON salen de `../generar_specs.py`). Hojas de 12 fotogramas: `juego/*_hoja.jpg`; primer fotograma: `juego/*_f0.jpg`.

Al subir a TikTok a mano: «Contenido generado por IA» desactivado y «Tu marca» activado. Horario: 20:40, programado a las 20:30 en Metricool.
"""

SEMANAS = {
1: ("Semana 1 · 14–20 de diciembre de 2026 · «arreglar el primer segundo»",
    "Cupo de Metricool en diciembre: 4 de 20 gastadas (2/12 y 5/12). Esta semana C1 y C3 por Metricool (TikTok + YouTube): 8 de 20. C2, C4 e Instagram, a mano.",
[
 dict(dia="Mar 15/12 · 20:40", id="C1", titulo="¿Pasa o no pasa?", via="Metricool", archivo="c1_pasa",
      b="sin texto en el primer segundo",
      ve="capítulo 50. El dragón quema el jardín y el fuego llega a una casilla del caballero: «¿PASA?», «¿SÍ O NO?» en la cinta de la tienda y, cuando escapa, «¡POR UN PELO!» con el sello de lacre.",
      tt="¿Pasa o no pasa? 🐉", yt="¿Pasa o no pasa? El fuego del dragón a una casilla 🐉 Path of the Rose",
      texto="🐉 El dragón quema el jardín a su paso y el fuego llega a una casilla del caballero. ¿Lo habrías pasado tú? Dímelo en los comentarios. 🌹",
      tag="#dragon", musica="dragon", fijado="Capítulo 50. Un swipe y no paras hasta el muro: ¿hacia dónde habrías ido? 🔥"),
 dict(dia="Jue 17/12 · 20:40", id="C2", titulo="¡Al ladrón!", via="a mano", archivo="c2_cuervo",
      b="empieza en el robo, con «¡AL LADRÓN!» en el fotograma 0",
      ve="capítulo 38. El cuervo ladrón se lanza a por el caballero, le roba una rosa y se la lleva a su nido; el caballero lo persigue y la recupera («¡RECUPERADA!» con el sello).",
      tt="¡Al ladrón! 🐦‍⬛🌹", yt="El cuervo ladrón se lleva la rosa… y voy a por ella 🐦‍⬛ Path of the Rose",
      texto="🐦‍⬛ El cuervo ladrón te roba una rosa y se la lleva a su nido. ¿Lo persigues o lo dejas ir? Te leo en los comentarios. 🌹",
      tag="#cuervo", musica="laberinto", fijado="Capítulo 38. Si llegas a su nido, la rosa vuelve a ser tuya 😏"),
 dict(dia="Sáb 19/12 · 20:40", id="C3", titulo="Sube el volumen", via="Metricool", archivo="c3_sonido",
      b="sin ningún texto",
      ve="capítulo 30 (Jardín). Monedas y rosas en cadena hasta el pergamino, solo con los sonidos del juego y la fanfarria de la victoria perfecta.",
      tt="Sube el volumen 🔊", yt="Sube el volumen: monedas, rosas y pergamino 🔊 Path of the Rose",
      texto="🔊 Solo los sonidos del juego: monedas, rosas y el pergamino de la victoria perfecta. ¿Cuántas veces lo has visto ya? 🌹",
      tag="#satisfying", musica=None, fijado="Capítulo 30, con las 3 rosas. 🌹🌹🌹"),
 dict(dia="Dom 20/12 · 20:40", id="C4", titulo="Sin Escudo / Con Escudo", via="a mano", archivo="c4_escudo",
      b="«¿QUÉ CAMBIA?» primero y las etiquetas después",
      ve="pantalla partida con la misma avispa del capítulo 37. Arriba, sin Escudo: pierde una Vida. Abajo, con Escudo: el Escudo estalla y sigue intacto.",
      tt="¿Con o sin Escudo? 🛡️", yt="La misma avispa, con y sin Escudo 🛡️ Path of the Rose",
      texto="🛡️ La misma avispa, el mismo pasillo. Sin Escudo pierdes una Vida; con Escudo, sigues como si nada. ¿Tú lo guardas o lo gastas? 🌹",
      tag="#avispa", musica="dragon", fijado="Ningún potenciador es obligatorio: todos los capítulos se pasan sin ellos."),
]),
2: ("Semana 2 · 21–27 de diciembre de 2026 · Navidad",
    "Cupo de Metricool en diciembre: 8 de 20 al empezar. C9 y C8 por Metricool: 12 de 20. C10, la remezcla del sábado e Instagram, a mano. **C11 no se publica** hasta confirmar que el Especial de Navidad (1.3.0) está en producción; mientras, el 24 va C8.",
[
 dict(dia="Lun 21/12 · 20:40", id="C9", titulo="Antes y después del dragón", via="Metricool", archivo="c9_despues",
      b="«EL DRAGÓN NO PERDONA» en el segundo 1, sin texto en el fotograma 0",
      ve="capítulo 25 en plano amplio y a x3: el dragón entra rugiendo y quema el jardín entero mientras el caballero escapa por delante.",
      tt="Antes y después del dragón 🔥", yt="Así queda el jardín cuando pasa el dragón 🔥 Path of the Rose",
      texto="🔥 Un jardín entero antes del dragón… y después. El caballero corre por delante del fuego, casilla a casilla. ¿Habrías llegado? 🌹",
      tag="#dragon", musica="dragon", fijado="Capítulo 25, visto desde arriba y a velocidad x3."),
 dict(dia="Mié 23/12 · 20:40", id="C10", titulo="Ni en Navidad para", via="a mano", archivo="c10_tio",
      b="sin texto en el primer segundo",
      ve="el Cagatió huye del dragón en el capítulo 40 y llega a salvo: «¡BON NADAL!» con el sello de lacre.",
      tt="Ni en Navidad para 🎄🐉", yt="El Cagatió tampoco para en Navidad 🎄🐉 Path of the Rose",
      texto="🎄 Ni en Navidad se libra del dragón: el Cagatió corre por el jardín con el fuego detrás. ¡Bon Nadal! 🌹",
      tag="#navidad", musica="dragon", fijado="El Cagatió está en la tienda de skins del juego. 🎄",
      nota="la felicitación es para publicar el 23 o el 24; más tarde, quita «¡Bon Nadal!» de la descripción."),
 dict(dia="Jue 24/12 · 20:40", id="C8", titulo="¿Con cuál juegas?", via="Metricool", archivo="c8_cual",
      b="solo los números al principio; la pregunta llega en el segundo 1",
      ve="mosaico 2×2 del capítulo 48: Caballero, Saci Pererê, Gárgola y Cagatió recorren el mismo pasillo con las avispas; cada uno con su número.",
      tt="¿Con cuál juegas? 1, 2, 3 o 4", yt="¿Con cuál juegas: 1, 2, 3 o 4? Path of the Rose",
      texto="🌹 El mismo pasillo, cuatro personajes: Caballero, Saci Pererê, Gárgola y Cagatió. ¿Con cuál juegas? Comenta 1, 2, 3 o 4.",
      tag="#skins", musica="dragon", fijado="Todas se consiguen con rosas en la tienda de skins del juego."),
 dict(dia="(retenido) · C11", id="C11", titulo="¿Quién llega por Navidad?", via="NO PUBLICAR", archivo="c11_navidad_RETENIDO",
      b="no hay B",
      ve="Floquet de Neu huyendo del dragón en el capítulo 24 (Jardín floral).",
      tt="¿Quién llega por Navidad? ❄️", yt="¿Quién llega por Navidad? ❄️ Path of the Rose",
      texto="❄️ Alguien nuevo corre por el jardín estas fiestas. ¿Lo reconoces? 🌹",
      tag="#navidad", musica="dragon", fijado="Pronto en la tienda de skins. ❄️",
      nota="Floquet de Neu llega con la 1.3.0. Solo se publica cuando el dueño confirme que está en producción; entonces se revisan textos y precio con la ficha."),
]),
3: ("Semana 3 · 28 de diciembre – 3 de enero · fallos y retos",
    "Cupo de Metricool: diciembre 12 de 20 al empezar; C6 y C5 #1 por Metricool, 16 de 20. Enero empieza en 0: C7 va a mano o por Metricool (2 de 20). C12, a mano.",
[
 dict(dia="Lun 28/12 · 20:40", id="C6", titulo="3 formas de caer", via="Metricool", archivo="c6_caer",
      b="en orden inverso: el dragón primero",
      ve="tres caídas de verdad, cortadas en el golpe: una avispa, unas espinas que salen justo al pasar y el fuego del dragón. Sin la pantalla de derrota.",
      tt="3 formas de caer 🐝🌿🐉", yt="3 formas de caer en Path of the Rose 🐝🌿🐉",
      texto="🐝 Una avispa, unas espinas que salen justo al pasar y el fuego del dragón. ¿Cuál te ha pasado a ti? 🌹",
      tag="#fail", musica=None, fijado="Comenta 1, 2 o 3: ¿cuál te ha tirado más veces?"),
 dict(dia="Mié 30/12 · 20:40", id="C5", titulo="¿Por dónde irías? #1", via="Metricool", archivo="c5_por_donde_1",
      b="«PAUSA Y PIÉNSALO» en lugar de la cuenta atrás",
      ve="el capítulo 1 entero con las 3 rosas a la vista, cuenta atrás 3-2-1, la solución a x2,5 y la ruta trazada en oro sobre el laberinto: «¿LO VISTE?».",
      tt="¿Por dónde irías? #1 🌹", yt="¿Por dónde irías para coger las 3 rosas? #1 Path of the Rose",
      texto="🌹 Tres rosas, un laberinto y un swipe que no se para hasta el muro. ¿Por dónde irías? Escribe tu ruta con flechas ↑→↓←.",
      tag="#reto", musica="laberinto", fijado="Capítulo 1. Si aciertas la ruta, el #2 es más difícil 😏"),
 dict(dia="Jue 31/12 · 20:40", id="C12", titulo="¿Hasta cuál llegas en 2027?", via="a mano", archivo="c12_2027",
      b="«¿HASTA CUÁL LLEGAS?» en el segundo 1, sin texto en el fotograma 0",
      ve="el mapa de capítulos sube por el tallo del rosal del 1 al 50.",
      tt="¿Hasta qué capítulo llegas en 2027?", yt="50 capítulos: ¿hasta cuál llegas en 2027? Path of the Rose",
      texto="🌹 50 capítulos en el tallo del rosal. ¿Hasta cuál llegas en 2027? Comenta tu capítulo.",
      tag="#2027", musica="mapa", fijado="¿En qué capítulo vas ahora mismo?"),
 dict(dia="Sáb 2/1 · 20:40", id="C7", titulo="El primer día / al mes", via="Metricool", archivo="c7_primer_dia",
      b="las mitades al revés: «AL MES» arriba",
      ve="pantalla partida del capítulo 25. Arriba, el primer día: duda, se mete donde no debe y el fuego le alcanza. Abajo, al mes: swipes seguros por delante del dragón.",
      tt="El primer día vs. al mes 🐉", yt="El primer día vs. al mes en Path of the Rose 🐉",
      texto="🐉 El mismo capítulo, el mismo dragón. El primer día dudas; al mes ya sabes dónde está cada muro. ¿En cuál estás tú? 🌹",
      tag="#dragon", musica="dragon", fijado="Capítulo 25. Arriba o abajo: ¿en cuál estás?"),
]),
4: ("Semana 4 · 4–10 de enero de 2027 · serie y comunidad",
    "Cupo de Metricool en enero: 2 de 20 al empezar. C5 #2 y C4b por Metricool: 6 de 20. C16, el ganador del sábado e Instagram, a mano. C5 #2 solo si el #1 superó la mediana; si no, se adelanta C4b.",
[
 dict(dia="Lun 4/1 · 20:40", id="C5", titulo="¿Por dónde irías? #2", via="Metricool", archivo="c5_por_donde_2",
      b="«PAUSA Y PIÉNSALO» en lugar de la cuenta atrás",
      ve="el capítulo 3 entero con las 3 rosas, cuenta atrás, la solución a x2,5 y la ruta trazada.",
      tt="¿Por dónde irías? #2 🌹", yt="¿Por dónde irías para coger las 3 rosas? #2 Path of the Rose",
      texto="🌹 Segundo reto: otro laberinto, las mismas tres rosas. ¿Por dónde irías? Escribe tu ruta con flechas ↑→↓←.",
      tag="#reto", musica="laberinto", fijado="Capítulo 3. ¿Lo sacaste a la primera?"),
 dict(dia="Mar 5/1 · 20:40", id="C16", titulo="Para el vídeo", via="a mano", archivo="c16_reyes",
      b="«¿CUÁL TE TOCA?» en lugar de la frase de Reyes",
      ve="las cartas de la tienda de skins pasan rápido (sin las de «Próximamente»).",
      tt="Para el vídeo: esa te traen los Reyes 👑", yt="Para el vídeo: esa skin te traen los Reyes 👑 Path of the Rose",
      texto="👑 Para el vídeo cuando quieras: la que salga es la que te traen los Reyes. Comenta cuál te ha tocado. 🌹",
      tag="#reyes", musica="dragon", fijado="¿Cuál te ha salido? 👑",
      nota="la referencia a Reyes es para el 5 de enero; después, cambia la frase de la descripción."),
 dict(dia="Jue 7/1 · 20:40", id="C4b", titulo="Un swipe y no paras", via="Metricool", archivo="c4_swipe",
      b="sin texto en el primer segundo",
      ve="capítulo 2 (Jardín floral) con la mano del propio juego: cada swipe y el caballero que no se para hasta el muro.",
      tt="Un swipe y no paras 👆", yt="Un swipe y no paras hasta el muro 👆 Path of the Rose",
      texto="👆 Así se juega: un swipe y el caballero sale disparado hasta el muro. Monedas, rosas y un laberinto por capítulo. ¿Te atreves? 🌹",
      tag="#arcade", musica="dragon", fijado="Capítulo 2. Los primeros capítulos enseñan; luego llega el dragón 🐉",
      nota="sustituye a C14/C13, que dependen de comentarios y del dato de Firebase. El sábado 9 va el formato ganador del mes (remontado con lo que digan los datos)."),
]),
}

for n, (titulo, cupo, videos) in SEMANAS.items():
    md = [f"# {titulo}", "", CABECERA, cupo, "", "---", ""]
    for v in videos:
        md += [bloque(n, v), ""]
    md += ["---", "", "## Revisión de veracidad",
           "- Todo lo que se ve está en la versión publicada (1.2.0), salvo C11, que está retenido.",
           "- Ningún vídeo ni texto dice «gratis» ni menciona compras; no se menciona iOS ni público infantil; ningún texto sugiere pagar para avanzar.",
           "- Los clips de derrota se cortan antes del pergamino de derrota (lleva «Continuar GRATIS» y «Comprar Vida»).",
           "- Nombres del glosario: Escudo, Vida, Cagatió, Saci Pererê, Gárgola, Floquet de Neu, avispas, espinas, dragón, cuervo ladrón."]
    with open(os.path.join(AQUI, f"semana_{n}", "TEXTOS.md"), "w") as f:
        f.write("\n".join(md) + "\n")
print("ok")
