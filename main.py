from machine import Pin, I2C, ADC, PWM, disable_irq, enable_irq
from ssd1306 import SSD1306_I2C
from ir_rx.nec import NEC_16
import network, ntptime, time, framebuf, gc
from effect_definitions import base_color_effects, special_effects

# 1. Inicialización de pines
i2c  = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
oled = SSD1306_I2C(128, 64, i2c)

mic = ADC(Pin(36))
mic.atten(ADC.ATTN_11DB)
mic.width(ADC.WIDTH_11BIT)

led_ir = PWM(Pin(19), freq=38000, duty=0)

def show_zona(page_ini, page_fin):
    oled.write_cmd(0x21)
    oled.write_cmd(0)
    oled.write_cmd(127)
    oled.write_cmd(0x22)
    oled.write_cmd(page_ini)
    oled.write_cmd(page_fin)
    oled.write_data(oled.buffer[page_ini*128 : (page_fin+1)*128])

# 2. Constantes control
BTN_1, BTN_2, BTN_3 = 0x92, 0x93, 0xcc
BTN_4, BTN_5, BTN_6 = 0x8e, 0x8f, 0xc8
ZONA_Y, ZONA_ALTO = 11, 53
UTC_OFFSET = -5 * 3600

# EDITA estos dos valores con los datos de tu propia red antes de flashear
SSID     = "TU_RED_WIFI"
PASSWORD = "TU_CONTRASENA"

# 3. Wifi y hora
def conectar_wifi(ssid, pwd):
    print(f"\n[WiFi] Iniciando conexion a la red: {ssid}")
    gc.collect()
    w = network.WLAN(network.STA_IF)
    w.active(False)
    time.sleep_ms(500)
    w.active(True)
    if not w.isconnected():
        w.connect(ssid, pwd)
        for i in range(30):
            if w.isconnected(): break
            time.sleep(1)
            print(f"  -> Intentando conexion... ({i+1}/30)")
    if w.isconnected():
        print("[WiFi] CONECTADO EXITOSAMENTE. IP:", w.ifconfig()[0])
        return True
    print("[WiFi] ERROR: No se pudo conectar.")
    return False

def sincronizar_ntp():
    try:
        ntptime.settime()
        print("[NTP] Hora global sincronizada correctamente.")
    except:
        print("[NTP] Fallo al sincronizar la hora global.")

def buf_hora(t):
    h = "{:02d}:{:02d}:{:02d}".format(t[3], t[4], t[5])
    oled.fill_rect(0, 0, 128, 10, 0)
    oled.hline(0, 9, 128, 1)
    oled.text(h, 32, 0, 1)

# 4. Modo 1: SCROLL
TEXTOS_MODO1 = [":DE ENTREGA TERCERA LA A BIENVENIDO PROFE DIAS BUENOS MUY", "ARBOLEDA LEON"]
scroll_activo = False
scroll_idx = 0
scroll_x = 0
t_scroll = 0

def iniciar_modo1():
    global scroll_activo, scroll_idx, scroll_x, t_scroll
    print("[MODO 1] Iniciando Scroll hacia la derecha")
    scroll_idx = 0
    scroll_x = -len(TEXTOS_MODO1[0]) * 8
    scroll_activo = True
    t_scroll = time.ticks_ms()
    oled.fill_rect(0, ZONA_Y, 128, ZONA_ALTO, 0)
    
    t = time.localtime(time.time() + UTC_OFFSET)
    fecha = "{:02d}/{:02d}/{}".format(t[2], t[1], t[0]) # DD/MM/YYYY
    oled.text(fecha, 24, 45, 1) 
    

def buf_scroll():
    global scroll_idx, scroll_x, t_scroll
    if not scroll_activo: return False
    ahora = time.ticks_ms()
    if time.ticks_diff(ahora, t_scroll) < 60: return False
    t_scroll = ahora
    
    # Solo limpiamos la franja central donde va el texto (y=24 a y=40)
    oled.fill_rect(0, 24, 128, 16, 0) 
    oled.text(TEXTOS_MODO1[scroll_idx], scroll_x, 28, 1)
    scroll_x += 2
    if scroll_x > 128:
        scroll_idx = (scroll_idx + 1) % len(TEXTOS_MODO1)
        scroll_x = -len(TEXTOS_MODO1[scroll_idx]) * 8
    return True

# 5. Modo 2: ícono binario matriz 0-1
MATRIZ_CALAVERA = [
    [0,0,0,0,1,1,1,1,1,1,1,0,0,0,0],
    [0,0,1,1,1,1,1,1,1,1,1,1,1,0,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,1,1,0,0,0,1,1,1,0,0,0,1,1,1],
    [1,1,0,0,0,0,0,1,0,0,0,0,0,1,1],
    [1,1,0,0,0,0,0,1,0,0,0,0,0,1,1],
    [1,1,1,0,0,0,1,1,1,0,0,0,1,1,1],
    [0,1,1,1,1,1,1,0,1,1,1,1,1,1,0],
    [0,0,1,1,1,1,0,0,0,1,1,1,1,0,0],
    [0,0,0,1,1,1,1,1,1,1,1,1,0,0,0],
    [0,0,0,0,1,0,1,0,1,0,1,0,0,0,0],
    [0,0,0,0,1,1,1,1,1,1,1,0,0,0,0],
    [0,0,0,0,0,1,0,1,0,1,0,0,0,0,0]
]

def mostrar_icono():
    global scroll_activo
    print("[MODO 2] Dibujando Icono Calavera (Matriz Binaria)")
    scroll_activo = False
    oled.fill_rect(0, ZONA_Y, 128, ZONA_ALTO, 0)
    sx, sy = 48, 20
    for y, fila in enumerate(MATRIZ_CALAVERA):
        for x, bit in enumerate(fila):
            if bit == 1:
                oled.fill_rect(sx + x*2, sy + y*2, 2, 2, 1)

# 6. Modo 3: imagen formato pbm (AHORA GESTIONA LA MEMORIA)
def mostrar_imagen_pbm():
    global scroll_activo
    print("[MODO 3] Cargando imagen PBM desde memoria flash")
    scroll_activo = False
    try:
        # with open se encarga de cerrar el archivo automáticamente
        with open("calavera-_2_.pbm", "rb") as f:
            f.readline()
            linea = f.readline()
            while linea.startswith(b'#'): linea = f.readline()
            partes = linea.split()
            w, h = int(partes[0]), int(partes[1])
            datos = bytearray(f.read())
            
        # Ahora dibujamos.
        x_off, y_off = (128 - w) // 2, ZONA_Y + (ZONA_ALTO - h) // 2
        fb = framebuf.FrameBuffer(datos, w, h, framebuf.MONO_HLSB)
        oled.fill_rect(0, ZONA_Y, 128, ZONA_ALTO, 0)
        oled.blit(fb, x_off, y_off)
        print("  -> Imagen cargada exitosamente")
        
        del fb       # Destruir el framebuffer
        del datos    # Destruir los bytes de la imagen
        gc.collect() # Limpiar la RAM 
        print("  -> Memoria de imagen liberada correctamente")

    except Exception as e:
        print("  -> ERROR leyendo PBM:", e)
        oled.text("ERR PBM", 30, 35, 1)

# 7. Modo 4: Diseño geométrico
def mostrar_geometrico():
    global scroll_activo
    print("[MODO 4] Dibujando patron geometrico")
    scroll_activo = False
    oled.fill_rect(0, ZONA_Y, 128, ZONA_ALTO, 0)

    for y in range(ZONA_Y + 10, ZONA_Y + ZONA_ALTO, 13):
        oled.hline(0, y, 128, 1)
    for x in range(0, 128, 16):
        oled.vline(x, ZONA_Y, ZONA_ALTO, 1)

    oled.line(0, ZONA_Y, 127, ZONA_Y + ZONA_ALTO - 1, 1)
    oled.line(127, ZONA_Y, 0, ZONA_Y + ZONA_ALTO - 1, 1)

# 8. Modo 5: vúmetro
VUMETRO_ACTIVO = False
N_BARRAS, BARRA_W, BARRA_SEP = 14, 5, 3
BARRA_MAX_H = 46
t_vumetro = 0
alturas = [0] * N_BARRAS

def iniciar_vumetro():
    global VUMETRO_ACTIVO, t_vumetro, scroll_activo
    print("[MODO 5] Iniciando Vumetro (Lectura de Microfono)")
    scroll_activo = False
    VUMETRO_ACTIVO = True
    t_vumetro = time.ticks_ms()
    oled.fill_rect(0, ZONA_Y, 128, ZONA_ALTO, 0)

def buf_vumetro():
    global alturas, t_vumetro
    if not VUMETRO_ACTIVO: return False
    ahora = time.ticks_ms()
    if time.ticks_diff(ahora, t_vumetro) < 150: return False
    t_vumetro = ahora
    
    pico = 0
    for _ in range(5):
        v = mic.read()
        if v > pico: pico = v
        
    # UMBRALES PARA MAX9814 
    pico_norm = max(0, pico - 850)
    h_nueva = min(int(pico_norm / 650 * BARRA_MAX_H), BARRA_MAX_H)
    
    alturas = alturas[1:] + [h_nueva]
    oled.fill_rect(0, ZONA_Y, 128, ZONA_ALTO, 0)
    margen_x = (128 - (N_BARRAS * (BARRA_W + BARRA_SEP))) // 2
    
    for i, h in enumerate(alturas):
        if h < 2: h = 2
        x = margen_x + i * (BARRA_W + BARRA_SEP)
        y = ZONA_Y + ZONA_ALTO - h
        oled.fill_rect(x, y, BARRA_W, h, 1)
    return True

# 9. Modo 6: encendido-pixmob
def convertir_ms(color):
    if not color: return []
    resultado = [] #Duraciones
    contador = 1 #Repeticiones-estado 0-1
    for i in range(1, len(color)):
        if color[i] == color[i-1]:
            contador += 1
        else: #Cambia estado del led
            resultado.append(contador * 700)
            contador = 1 #Reinicia*cambio de #
    resultado.append(contador * 700)
    return resultado # Devuelve la lista con puros tiempos y ser pasados al led

def enviar(color):
    if not color: return #Lista vacia?-> Se cancela
    estado_irq = disable_irq()
    try:
        for i, duracion in enumerate(color):
            if i % 2 == 0: led_ir.duty(512) #Par enciende
            else:          led_ir.duty(0) #Impar apaga
            time.sleep_us(duracion) #Lo que dure cada estado
    finally:
        led_ir.duty(0)
        enable_irq(estado_irq) #Vuelve a escuchar jajaj

print("\n[PIXMOB] Preparando y comprimiendo tramas de colores...")
color_orange   = convertir_ms(base_color_effects["ORANGE"])
color_dimred   = convertir_ms(base_color_effects["DIM_RED"])
color_especial = convertir_ms(special_effects["VERY_SLOW_PINK"])

PIXMOB_EFECTOS = [color_orange, color_dimred, color_especial]
PIXMOB_NOMBRES = ["ORANGE", "DIM_RED", "VERY_SLOW_PINK"]
pixmob_idx = 0

def disparar_pixmob():
    global pixmob_idx, scroll_activo
    scroll_activo = False
    nombre = PIXMOB_NOMBRES[pixmob_idx]
    efecto_comprimido = PIXMOB_EFECTOS[pixmob_idx]
    print(f"[MODO 6] Transmitiendo IR Pixmob: {nombre}")
    oled.fill_rect(0, ZONA_Y, 128, ZONA_ALTO, 0)
    oled.text("PIXMOB:", 28, 22, 1)
    oled.text(nombre[:16], (128 - len(nombre[:16])*8)//2, 34, 1)
    show_zona(1, 7)
    if len(efecto_comprimido) > 0: #Revisar que no este vacia
        time.sleep_ms(300)
        enviar(efecto_comprimido)
    else:
        print(f"  -> ALERTA: Color {nombre} vacio o no encontrado.")
    pixmob_idx = (pixmob_idx + 1) % len(PIXMOB_EFECTOS)

# 10. IR CALLBACK
accion_pendiente = None
t_ultimo_ir = 0
DEBOUNCE_IR_MS = 400  # el control manda mas de un pulso por boton presionado

def ir_callback(data, addr, ctrl):
    global accion_pendiente, t_ultimo_ir, VUMETRO_ACTIVO
    if data < 0 or data == 0xFF: return
    ahora = time.ticks_ms()
    if time.ticks_diff(ahora, t_ultimo_ir) < DEBOUNCE_IR_MS: return
    t_ultimo_ir = ahora
    print(f"\n---> [IR Rx] Boton Presionado HEX: {hex(data)}")
    if   data == BTN_1: VUMETRO_ACTIVO = False; accion_pendiente = "modo1"
    elif data == BTN_2: VUMETRO_ACTIVO = False; accion_pendiente = "modo2"
    elif data == BTN_3: VUMETRO_ACTIVO = False; accion_pendiente = "modo3"
    elif data == BTN_4: VUMETRO_ACTIVO = False; accion_pendiente = "modo4"
    elif data == BTN_5:                          accion_pendiente = "modo5"
    elif data == BTN_6: VUMETRO_ACTIVO = False; accion_pendiente = "modo6"
    else: print("  -> Boton no mapeado.")

# 11. Bucle principal
oled.fill(0)
oled.text("Iniciando red...", 0, 28)
oled.show()

conectar_wifi(SSID, PASSWORD)
sincronizar_ntp()

ir = NEC_16(Pin(34, Pin.IN), ir_callback)
print("\n=== SISTEMA LISTO. ESPERANDO COMANDOS IR ===")

oled.fill(0)
buf_hora(time.localtime(time.time() + UTC_OFFSET))
oled.show()

t_hora = time.ticks_ms()

while True:
    ahora = time.ticks_ms()

    if accion_pendiente is not None:
        accion = accion_pendiente
        accion_pendiente = None
        if   accion == "modo1": iniciar_modo1();      show_zona(1, 7)
        elif accion == "modo2": mostrar_icono();       show_zona(1, 7)
        elif accion == "modo3": mostrar_imagen_pbm();  show_zona(1, 7)
        elif accion == "modo4": mostrar_geometrico();  show_zona(1, 7)
        elif accion == "modo5": iniciar_vumetro();     show_zona(1, 7)
        elif accion == "modo6": disparar_pixmob()

    # Este bloque ejecuta el barrido de memoria preventiva 
    if time.ticks_diff(ahora, t_hora) >= 1000:
        t_hora = ahora
        buf_hora(time.localtime(time.time() + UTC_OFFSET))
        show_zona(0, 1)
        gc.collect() # BARRIDO CONSTANTE

    if scroll_activo and buf_scroll():
        show_zona(3, 4)

    if VUMETRO_ACTIVO and buf_vumetro():
        show_zona(1, 7)

    # --- TIEMPO AJUSTADO PARA QUE EL CONTROL REMOTO RESPONDA SIEMPRE ---
    time.sleep_ms(15)