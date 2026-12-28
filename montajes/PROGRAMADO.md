# Vídeos programados en Metricool (9/12/2026)

Manda sobre las fechas, horas y rutas de los `TEXTOS.md` de cada semana. Los textos de cada vídeo son los de esos archivos; la única diferencia es C12, que empieza con «¡Feliz 2027!».

- **Redes:** TikTok y YouTube Short en un solo post, que sale solo (no queda en borrador).
- **Instagram:** no se usa, para no gastar cupo.
- **Variante:** la A de cada vídeo, con el comentario fijado como primer comentario.
- **Horas:** se publica a las 18:00 entre semana y a las 12:00 los fines de semana. En Metricool está programado 10 minutos antes.

| Día | Vídeo | Archivo |
|---|---|---|
| Mar 15/12 · 17:50 | C1 «¿Pasa o no pasa?» | semana_1/juego/c1_pasa_A.mp4 |
| Jue 17/12 · 17:50 | C2 «¡Al ladrón!» | semana_1/juego/c2_cuervo_A.mp4 |
| Sáb 19/12 · 11:50 | C4 «Sin / Con Escudo» | semana_1/juego/c4_escudo_A.mp4 |
| Lun 21/12 · 17:50 | C9 «Antes y después del dragón» | semana_2/juego/c9_despues_A.mp4 |
| Mié 23/12 · 17:50 | C10 «Ni en Navidad para» | semana_2/juego/c10_tio_A.mp4 |
| Sáb 26/12 · 11:50 | C11 «¿Quién llega muy pronto?» (Floquet de Neu, avance) | semana_2/juego/c11_floquet_A.mp4 |
| Lun 28/12 · 17:50 | C6 «3 formas de caer» | semana_3/juego/c6_caer_A.mp4 |
| Mié 30/12 · 17:50 | C5 «¿Por dónde irías? #1» | semana_3/juego/c5_por_donde_1_A.mp4 |
| Vie 1/1 · 17:50 | C12 «¿Hasta cuál llegas en 2027?» | semana_3/juego/c12_2027_A.mp4 |
| Lun 4/1 · 17:50 | C5 «¿Por dónde irías? #2» | semana_4/juego/c5_por_donde_2_A.mp4 |
| Mar 5/1 · 17:50 | C16 «Para el vídeo» (Reyes) | semana_4/juego/c16_reyes_A.mp4 |
| Jue 7/1 · 17:50 | «Un swipe y no paras» | semana_4/juego/c4_swipe_A.mp4 |
| Sáb 9/1 · 11:50 | C17 «¿Pasa o no pasa? #2» (remezcla de C1, cap. 18) | semana_4/juego/c17_pasa_2_A.mp4 |
| Mar 12/1 · 17:50 | C7 «El primer día / al mes» | semana_3/juego/c7_primer_dia_A.mp4 |
| Jue 14/1 · 17:50 | C3 «Sube el volumen» | semana_1/juego/c3_sonido_A.mp4 |
| Sáb 16/1 · 11:50 | C8 «¿Con cuál juegas?» | semana_2/juego/c8_cual_A.mp4 |

## Cupo
Cada red cuenta aparte, solo cuentan las publicaciones que salen de verdad y el contador vuelve a cero el día 1 de cada mes.

- **Diciembre:** 4 ya publicadas (2/12 y 5/12) más 16 programadas = 20 de 20. No queda sitio para nada más.
- **Enero:** 16 programadas. Quedan 4, para 2 vídeos nuevos entre el 17 y el 31 de enero.
- La remezcla del 9/1 se montó sin datos, porque los primeros vídeos salen el 15/12. Es la serie de C1, el formato que aprobó el dueño. Si los datos señalan otro ganador, se puede cambiar con `updateScheduledPost`.

## Pendiente
- Los 2 huecos que quedan en enero (17–31/1) no se rellenan aún, por decisión propia: deben salir de los datos de los vídeos del 15/12 al 9/1. Sin preguntar al dueño, se montan en el estilo aprobado y se programan dentro del cupo.
- C11, de Floquet de Neu, se publica el 26/12 como avance aunque la 1.3.0 no está en Play (decisión del dueño, 9/12/2026). El rótulo y los textos dicen «muy pronto», nunca «disponible» ni «por Navidad». Cuando salga la 1.3.0, se puede anunciar como disponible.
- Para cambiar un post: `updateScheduledPost`, que cambia el `id` y conserva el `uuid`. Metricool no deja borrar desde la API.
