# Montajes semanales

## Estilo vigente: «dentro del juego» (desde el 8/12/2026)

El dueño rechazó los rótulos genéricos (Cinzel con borde, zooms, congelados, estelas: «se ve IA»). Ahora todo se monta con `../biblioteca/herramientas/montar_juego.py`, que solo usa piezas, animaciones y sonidos del juego (ver su `LEEME.md`).

- Los guiones de las semanas 1-4 están en **`generar_specs.py`** (un solo sitio con tiempos, textos y variantes A/B). Al ejecutarlo escribe `semana_N/juego/*.json`.
- **`generar_textos.py`** escribe `semana_N/TEXTOS.md` (días, vía de publicación, títulos, descripciones, comentario fijado y cita de música) con los caracteres contados por el script y la duración real de cada vídeo.
- Para montar un vídeo: `cd semana_N/juego && python3 ../../../biblioteca/herramientas/montar_juego.py <vídeo>.json [--solo A]`.
- El cierre aprobado sale solo con `"cierre": {"desde": t}`.
- Los clips de derrota se cortan en el golpe: el pergamino de derrota del juego muestra «Continuar GRATIS» y «Comprar Vida», y ningún vídeo puede decir «gratis» ni mencionar compras.
- `semana_1/c*.json` (sin `juego/`) y `montar.py` son del estilo antiguo: solo como referencia.

---

## Estilo antiguo (`montar.py`)

Una carpeta por semana (`semana_1/`, `semana_2/`…). Cada vídeo es un JSON y se monta con:

```bash
cd ../biblioteca/herramientas
python3 montar.py ../../montajes/semana_1/c1_pasa.json        # A y B
python3 montar.py ../../montajes/semana_1/c1_pasa.json --solo B
```

Cada variante deja `<vídeo>_<V>.mp4`, una hoja de 12 fotogramas (`_hoja.jpg`) y el primer fotograma (`_f0.jpg`). `TEXTOS.md` reúne títulos, descripciones, comentarios fijados y días de cada semana.

## Campos del JSON
- `planos`: trozos de clips de la biblioteca, en orden.
  - `clip`, `desde` y `hasta` (en segundos).
  - `vel` (por ejemplo 1.35 para acelerar o 0.5 para cámara lenta) y `estela`.
  - `zoom` (≤ 1.25, para no ampliar de más el dibujo) y `foco` [x, y] de 0 a 1.
  - `congela`: segundos de imagen quieta al final del plano.
  - `pila`: pantalla partida; lista de dos sub-planos con su `clip` y su `banda`, que es el centro vertical que se queda.
- `textos`: `t0`, `t1`, `texto` (`\n` para cambiar de línea), `size`, `y`, `pop` (entrada con rebote, por defecto) o `pulso` (latido, en segundos).
- `cta`: texto pequeño fijo; por defecto «Path of the Rose · Android» desde el segundo 1, abajo a la izquierda y por encima de la zona de TikTok.
- `audio`:
  - `musica` {archivo, desde, vol}, `silencios` [[t0, t1]] y `sfx_vol`;
  - `latidos` [[t0, t1]], `golpes` [t] y `extras` [{archivo, en, vol}].
- `bucle`: segundos finales que funden con el primer fotograma (0 para quitarlo).
- `variantes`: {"A": {}, "B": {campos que cambian}}.
