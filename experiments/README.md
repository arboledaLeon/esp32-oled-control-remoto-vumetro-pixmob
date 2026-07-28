# Experimentos

Estas son las pruebas de componentes por separado que hice antes de integrar todo en el proyecto final (`../main.py`). Las dejo aquí porque muestran el proceso real de aprendizaje — cada una resolvió (o expuso) un problema puntual antes de llegar a la versión completa.

## 01 — Mapeo de botones IR

Dos pruebas en un mismo archivo: leer el micrófono crudo (comentado) y, principalmente, imprimir el código hexadecimal de cada botón del control remoto al presionarlo. Así saqué los valores de `BTN_1` a `BTN_6` que uso en el proyecto final.

## 02 — Primera prueba de OLED con imagen PBM

Cargar y centrar una imagen PBM en la pantalla, con el ancho y alto de la imagen (`64x48`, `384` bytes) puestos a mano en el código. La imagen real (`rickS-_2_.pbm`) en realidad mide `48×64` — al revés de lo que el código asume — así que el `FrameBuffer` queda con las dimensiones cambiadas y la imagen no se ve bien. **No corregí ese detalle a propósito**: fue justamente este problema el que me hizo cambiar de estrategia en el proyecto final, donde ahora el código lee el ancho y alto reales desde el propio encabezado del archivo PBM en vez de asumirlos, para que funcione con cualquier imagen sin tener que ajustar números a mano.

## 03 — Primera prueba de transmisión Pixmob

Envía 3 colores (`ORANGE`, `DIM_RED`, un efecto especial) a la manilla Pixmob en loop, para confirmar que el emisor IR y la librería de efectos funcionaban. Esta versión **todavía no tiene** el `disable_irq()`/`enable_irq()` que se agregó después en el proyecto final — aquí el receptor IR puede llegar a confundirse leyendo la propia transmisión mientras el LED emisor está encendido.

## 04 — Calibrador de micrófono

Herramienta aparte para calibrar el MAX9814 antes de fijar los umbrales del vúmetro: mide el valor en silencio y el pico con música, para calcular la amplitud real y así definir `UMBRAL_RUIDO_VUMETRO` y el rango de escala en el proyecto final.
