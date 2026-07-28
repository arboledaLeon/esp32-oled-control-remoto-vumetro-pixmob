# Primera prueba de transmision IR para la manilla Pixmob: manda 3 colores
# en loop para verificar que el emisor y la libreria de efectos funcionan.
# OJO: esta version todavia NO tiene el fix de disable_irq()/enable_irq()
# que se agrego despues en el proyecto final -- aqui el receptor IR puede
# llegar a captar su propia transmision mientras el LED esta prendido.
from machine import Pin, PWM
from time import sleep, sleep_us
from effect_definitions import base_color_effects, special_effects

# -------------------------
# CONTROL IR PIXMOB (Emisor en Pin 19)
# -------------------------
ledIR = PWM(Pin(19), freq=38000, duty=0)

def convertir_ms(color):
    if not color:
        return []

    resultado = []
    contador = 1

    for i in range(1, len(color)):
        if color[i] == color[i-1]:
            contador += 1
        else:
            resultado.append(contador * 700)
            contador = 1

    # agregar el último tramo
    resultado.append(contador * 700)

    return resultado

def enviar(color):
    if not color:
        return
        
    for i, duracion in enumerate(color):
        if i % 2 == 0:  # High signal
            ledIR.duty(512)  # 50% duty cycle
        else:  # Low signal
            ledIR.duty(0)  # Turn off the LED
        sleep_us(duracion)  # Wait for the specified duration 

    ledIR.duty(0)  # Ensure the LED is off antes de empezar

# -------------------------
# VARIABLES INICIALES
# -------------------------
print("Convirtiendo tramas de colores...")

# Colores Base
color_orange = convertir_ms(base_color_effects["ORANGE"])
color_dimred = convertir_ms(base_color_effects["DIM_RED"])

# Efecto Especial 
color_especial = convertir_ms(special_effects["WEIRD_115"])

print("=== INICIANDO TRANSMISIÓN AUTOMÁTICA PIXMOB ===")

while True:
    # -------------------------
    # MODO 1: ORANGE
    # -------------------------
    print("Transmitiendo: ORANGE")
    enviar(color_orange)
    sleep(3)

    # -------------------------
    # MODO 2: DIM_RED
    # -------------------------
    print("Transmitiendo: DIM_RED")
    enviar(color_dimred)
    sleep(3)

    # -------------------------
    # MODO 3: ESPECIAL
    # -------------------------
    print("Transmitiendo: ESPECIAL WEIRD_115")
    enviar(color_especial)
    sleep(3)