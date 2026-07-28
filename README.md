# Panel OLED multimodo con control remoto IR

Pantalla OLED controlada por control remoto infrarrojo con 6 modos: reloj con fecha, bienvenida con scroll, ícono binario, imagen PBM, patrón geométrico, vúmetro de audio — más control de una manilla Pixmob por IR.

## 🔧 Hardware

- **Board:** ESP32 D1 R32 (MicroPython)
- **Componentes:**
  - Pantalla OLED 128×64 (SSD1306, I2C)
  - Micrófono MAX9814 (para el vúmetro)
  - Emisor IR (LED infrarrojo) para controlar la manilla Pixmob
  - Receptor IR + control remoto (protocolo NEC)

**Conexiones:**

| Componente | Pin | Notas |
|---|---|---|
| OLED — SCL | GPIO22 | I2C |
| OLED — SDA | GPIO21 | I2C |
| Micrófono — señal | GPIO36 | ADC, atenuación 11dB, 11 bits |
| Emisor IR (Pixmob) | GPIO19 | PWM a 38kHz, portadora del protocolo NEC/Pixmob |
| Receptor IR (control remoto) | GPIO34 | Entrada digital con interrupción |

## ⚙️ Qué hace

El reloj (hora sincronizada por NTP) queda siempre visible en la franja superior de la pantalla, sin importar qué modo esté activo abajo. Con el control remoto se cambia entre 6 modos: **Modo 1** hace scroll de un mensaje de bienvenida y el nombre del autor (con la fecha estática debajo); **Modo 2** dibuja un ícono de calavera pixel por pixel desde una matriz binaria; **Modo 3** carga y centra una imagen PBM guardada en la memoria flash; **Modo 4** dibuja un patrón geométrico (líneas horizontales, verticales y diagonales); **Modo 5** es un vúmetro que reacciona al micrófono en tiempo real; y **Modo 6** transmite un color distinto a una manilla Pixmob por infrarrojo cada vez que se presiona el botón.

## 🐛 Problemas que encontré y cómo los resolví

- **El receptor IR captaba su propia transmisión al enviar señales a la manilla Pixmob:** mientras el LED emisor parpadeaba a 38kHz, el receptor del control remoto a veces lo interpretaba como una señal entrante y se armaba un lío. Lo resolví envolviendo el envío en `disable_irq()`/`enable_irq()`, para "sordear" al receptor justo durante la transmisión. Ver `experiments/03_pixmob_primera_prueba/` para la versión que todavía no tenía este fix.
- **Fuga de memoria al mostrar la imagen PBM repetidamente:** el ESP32 tiene poca RAM, y cargar la imagen una y otra vez sin liberar los buffers terminaba agotándola. Cambié a `with open(...)` para que el archivo se cierre solo, y agregué `del fb`, `del datos` y `gc.collect()` justo después de dibujar, para forzar la liberación de esa memoria.
- **El vúmetro estaba mal calibrado para mi micrófono (MAX9814):** usé un script aparte (`experiments/04_calibrador_microfono/`) para medir el piso de ruido real en silencio y la amplitud real con música, y ajusté el umbral y el rango de escala con esos valores.
- **El control remoto perdía pulsaciones:** el ciclo principal corría demasiado rápido (pausas de 5ms) y a veces no le daba tiempo a la interrupción IR de registrarse bien. Subí la pausa a 15ms y dejó de fallar.
- **La imagen PBM no calzaba en pantalla:** en la primera prueba (`experiments/02_oled_primera_prueba/`) el ancho y alto de la imagen estaban puestos a mano en el código, y no coincidían con las dimensiones reales del archivo. En el proyecto final, el código lee el ancho y alto directamente del encabezado del archivo PBM, así que funciona con cualquier imagen sin tener que ajustar números.

## 📚 Librerías y datos de terceros

- [`ir_rx`](https://github.com/peterhinch/micropython_ir) — decodificador NEC para MicroPython, de Peter Hinch (MIT License).
- `ssd1306.py` — driver oficial de MicroPython para pantallas SSD1306 ([micropython-lib](https://github.com/micropython/micropython-lib)).
- `effect_definitions.py` — no es código propio: es una tabla de códigos IR de la manilla Pixmob "descubiertos" (ingeniería inversa) por la comunidad, usada aquí solo para poder controlar la manilla desde el control remoto.

## 🖼️ Cómo convertir una imagen a PBM

Para el Modo 3 (imagen PBM), la imagen tiene que ser blanco y negro y estar en formato PBM. Así la generé:

1. Busca una imagen en blanco y negro (o conviértela) en formato PNG/JPG.
2. Redimensiónala a un tamaño que quepa en la zona de dibujo de la pantalla (128×53 px o menos).
3. Convierte el archivo a `.pbm` — con [ImageMagick](https://imagemagick.org/) instalado:
   ```bash
   magick tu_imagen.png -resize 96x96 -monochrome -compress none salida.pbm
   ```
   También hay conversores online que reciben PNG/JPG y entregan PBM directamente.
4. Copia el `.pbm` resultante a la raíz del proyecto en el ESP32, y pon ese nombre exacto en `mostrar_imagen_pbm()` (`open("tu_archivo.pbm", "rb")`).

## 🚀 Cómo compilarlo / flashearlo

1. Instala MicroPython en el ESP32 (con `esptool` o Thonny: Tools → Install/Update firmware).
2. Sube toda la carpeta (`main.py`, `ir_rx/`, `ssd1306.py`, `effect_definitions.py`, `calavera-_2_.pbm`, `pymakr.conf`) — con [Pymakr](https://marketplace.visualstudio.com/items?itemName=pycom.Pymakr), Thonny o `ampy`.
3. **Antes de flashear**, edita `SSID` y `PASSWORD` al inicio de `main.py` con los datos de tu propia red WiFi.
4. Arma el circuito según la tabla de conexiones de arriba.
5. Reinicia la placa y prueba cada modo con el control remoto.

## 🧪 Experimentos

En `experiments/` quedan las 4 pruebas de componentes por separado (mapeo de botones, primera prueba de OLED, primera prueba de Pixmob, calibrador de micrófono) que hice antes de integrar todo — ver el README de esa carpeta para el detalle de cada una.

## 📸 Demo

<img src="media/montaje-oled-pixmob.jpeg" alt="OLED mostrando el efecto VERY_SLOW_PINK mientras la manilla Pixmob se enciende" width="450">

Modo Pixmob en acción: la OLED muestra el efecto que se está transmitiendo (`VERY_SLOW_PINK`) con la hora fija arriba, mientras la manilla responde al comando infrarrojo.

## 🧠 Contexto de construcción

Proyecto desarrollado para la asignatura de Electrónica Digital 2, semestre 2026-1, Ingeniería Biomédica — ITM (Instituto Tecnológico Metropolitano). Código, comentarios y esta documentación revisados y pulidos en julio de 2026 para reflejar con precisión cómo funciona el sistema.
