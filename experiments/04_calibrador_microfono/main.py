# Herramienta de calibracion del microfono MAX9814 para el modo vumetro.
# Se corre aparte del proyecto principal: primero en silencio, luego con
# musica, para leer los valores reales de UMBRAL_RUIDO_VUMETRO y el rango
# de escala que van al codigo final (PruebaLunes3/main.py).
from machine import Pin, ADC
import time

# Configuración idéntica a tu código principal para que los valores coincidan
mic = ADC(Pin(36))
mic.atten(ADC.ATTN_11DB)
mic.width(ADC.WIDTH_11BIT) # Rango de 0 a 2047

print("=== CALIBRADOR DE MICRÓFONO MAX9814 ===")
print("1. Quédate en silencio unos segundos para ver tu valor 'BASE'.")
print("2. Pon la música que usarás en la sustentación para ver tu 'PICO'.")
print("-" * 60)

while True:
    pico = 0
    base = 2048 # Valor máximo posible a 11-bits
    
    # Tomamos una ráfaga de 100 muestras rápidas para capturar bien la onda de sonido
    for _ in range(100):
        valor = mic.read()
        if valor > pico: pico = valor
        if valor < base: base = valor
        time.sleep_us(500) # Micro-pausa para tomar muestras separadas
        
    # Calculamos el tamaño real del movimiento de las barras
    amplitud = pico - base
    
    print(f"SILENCIO (Base): {base:4d}  |  RUIDO (Pico): {pico:4d}  |  AMPLITUD REAL: {amplitud:4d}")
    
    time.sleep_ms(200) # Pausa para que alcances a leer la terminal tranquilamente