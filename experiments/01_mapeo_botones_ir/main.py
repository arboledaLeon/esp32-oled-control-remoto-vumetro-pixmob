# Dos pruebas independientes en un mismo archivo.
# Descomenta el primer bloque para ver los valores crudos del microfono
# (sirve para calibrar UMBRAL_RUIDO_VUMETRO); tal cual esta, el archivo
# corre la segunda prueba: imprimir el codigo hexadecimal de cada boton
# del control remoto, para mapear BTN_1..BTN_6 en el proyecto final.

"""#Prueba micro
from machine import ADC, Pin
import time

mic = ADC(Pin(36))
mic.atten(ADC.ATTN_11DB)
mic.width(ADC.WIDTH_11BIT)

while True:
    print(mic.read())
    time.sleep_ms(100)"""

#Prueba control
from machine import Pin
from ir_rx.nec import NEC_16
import time

def ir_callback(data, addr, ctrl):
    print("data: 0x{:02x} | addr: 0x{:04x}".format(data, addr))

ir = NEC_16(Pin(34, Pin.IN), ir_callback)
print("Esperando IR...")

while True:
    time.sleep(1)
    print("vivo...")