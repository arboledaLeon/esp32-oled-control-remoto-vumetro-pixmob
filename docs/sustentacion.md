# Guía de sustentación

Notas de estudio para defender este proyecto — el *por qué* de cada decisión, no solo el qué.

## Mapa rápido del código

`main.py` tiene 4 bloques:

1. **Inicialización** (líneas 1-30): OLED (I2C), micrófono (ADC), emisor IR (PWM 38kHz), constantes de botones y zonas de pantalla.
2. **Funciones de cada modo** — reloj, scroll, ícono, imagen PBM, geométrico, vúmetro, Pixmob.
3. **Callback IR** (`ir_callback`) — recibe el botón presionado y deja una "bandera" para el ciclo principal.
4. **Ciclo principal** (`while True`) — atiende la bandera del control, refresca el reloj cada segundo, y avanza scroll/vúmetro si están activos.

---

## El principio de diseño: nada de `time.sleep()` en el ciclo principal

Me propuse esta regla desde el planteamiento del proyecto: si el reloj, el scroll y el receptor IR tienen que funcionar "al mismo tiempo", no puedo usar `time.sleep()` para nada que se repita, porque bloquearía todo lo demás mientras dura la pausa. Por eso el patrón que se repite en todo el código es comparar tiempos con `time.ticks_ms()` y `time.ticks_diff()`:

```python
if time.ticks_diff(ahora, t_scroll) < 60: return False
```

Esto se lee como "si no han pasado al menos 60ms desde la última actualización del scroll, no hagas nada todavía" — permitiendo que en la misma vuelta del `while True` también se revisen el reloj, el vúmetro y el control remoto, sin que ninguno tenga que esperar a que termine otro.

La única excepción real son unos pocos milisegundos de `sleep` puntuales (por ejemplo antes de transmitir al Pixmob) donde el hardware sí necesita una espera bloqueante corta y no hay nada más que deba pasar en simultáneo justo en ese instante.

## Por qué `show_zona()` en vez de `oled.show()` a secas

El driver estándar de SSD1306 manda **toda** la pantalla por I2C cada vez que se llama a `show()`. Como el reloj se actualiza cada segundo pero el scroll se mueve cada 60ms, refrescar la pantalla completa en cada uno sería lento e innecesario. `show_zona(page_ini, page_fin)` manda solo el rango de "páginas" (franjas de 8 píxeles de alto) donde realmente cambió algo — el reloj solo toca la franja superior, el contenido de cada modo solo la franja central. Esto hace que las animaciones se vean más fluidas porque cada refresco mueve menos datos por el bus I2C.

---

## Preguntas de sustentación difíciles

### ¿Por qué el receptor IR se confundía al transmitir al Pixmob?

El emisor y el receptor IR usan la misma banda de 38kHz. Al transmitir un color a la manilla, el LED emisor parpadea a esa frecuencia — y el receptor del control remoto, que está escuchando todo el tiempo, puede llegar a interpretar esa misma transmisión como si fuera una señal entrante. Envolví el envío completo en `disable_irq()` / `enable_irq()`, para que mientras dura la transmisión el sistema ignore por completo cualquier interrupción del receptor, y la reactive apenas termina.

### ¿Por qué `with open(...)` en vez de abrir y cerrar el archivo a mano?

Al mostrar la imagen PBM repetidamente, notaba que el sistema se quedaba sin memoria después de un rato. El ESP32 tiene muy poca RAM, y cada vez que cargaba la imagen se creaban objetos pesados (el `bytearray` de los datos y el `FrameBuffer`) que no se liberaban solos. `with open(...)` garantiza que el archivo se cierre apenas termino de leerlo, y agregué `del fb`, `del datos` y `gc.collect()` justo después de dibujar para forzar al recolector de basura de MicroPython a liberar esa memoria de inmediato, en vez de esperar a que lo haga por su cuenta.

### ¿Cómo se decidió la dirección del scroll?

La consigna pedía calcular `(cédula1 + cédula2) MOD 4` para definir la dirección: 0 abajo, 1 arriba, 2 derecha, 3 izquierda. El resultado de mi cálculo dio "derecha", así que el código no calcula el MOD en tiempo real — yo hice la cuenta una vez y programé directamente `scroll_x += 2` (que mueve el texto hacia la derecha en cada cuadro). No hacía falta que el ESP32 recalculara algo que ya sabíamos de antemano.

### ¿Por qué el mensaje de bienvenida tiene las palabras en orden invertido?

Fue intencional: la consigna pedía un mensaje "original", no un simple "Bienvenidos". Además, con el scroll hacia la derecha entrando desde la izquierda, invertir el orden de las palabras (en vez del texto letra por letra) ayuda a que el mensaje se termine de leer de forma más natural mientras entra en pantalla.

### ¿Por qué el vúmetro necesitó su propio script de calibración?

Cada micrófono (y cada preamplificador, en este caso el MAX9814) tiene un piso de ruido y una ganancia distintos. Usar un umbral "genérico" hacía que el vúmetro se moviera solo con silencio, o que casi no reaccionara con música. El script en `experiments/04_calibrador_microfono/` mide el valor en silencio total y el pico real con música, para calcular la amplitud verdadera de mi circuito específico y ajustar el umbral y el rango de escala con esos números reales, no con una suposición.

---

## Chuleta rápida (para repasar antes de sustentar)

| Pregunta | Respuesta en una frase |
|---|---|
| ¿Por qué no se usa `time.sleep()` en el loop? | Bloquearía el reloj, el scroll y el receptor IR mientras dura la pausa |
| ¿Cómo se logra que todo funcione "a la vez"? | Comparando tiempos con `ticks_ms()`/`ticks_diff()` en vez de dormir el procesador |
| ¿Por qué `show_zona()` en vez de `oled.show()`? | Solo refresca por I2C la franja de pantalla que cambió, no la pantalla completa |
| ¿Por qué el IR se confundía al transmitir al Pixmob? | Emisor y receptor comparten la banda de 38kHz; `disable_irq()` evita la auto-lectura |
| ¿Por qué `with open()` + `gc.collect()` en la imagen? | El ESP32 tiene poca RAM; sin liberar los buffers, se agotaba con el uso repetido |
| ¿Cómo se decidió la dirección del scroll? | Por el cálculo (cédula1+cédula2) MOD 4, hecho una vez y programado directo |
| ¿Por qué el vúmetro necesitó calibración aparte? | Cada micrófono tiene un piso de ruido y ganancia distintos; un umbral genérico no sirve |

---

## Cómo preparé esta sustentación

Fui función por función entendiendo el porqué de cada decisión — sobre todo las que tienen que ver con las limitaciones reales del ESP32 (poca RAM, un solo receptor IR compartido) y no solo con la sintaxis del código. Esta guía es la versión organizada de esas notas de estudio, hecha en julio de 2026 a partir del código y comentarios ya definitivos del proyecto.
