# Primera prueba de OLED: cargar una imagen PBM y centrarla en pantalla.
# El tamano (384 bytes / 64x48) esta fijo a mano -- en la version final
# (PruebaLunes3/main.py) esto se calcula leyendo el ancho/alto reales del
# archivo PBM, para que sirva con cualquier imagen sin tocar el codigo.
import framebuf
from machine import Pin, SoftI2C, PWM
from ssd1306 import SSD1306_I2C

#Infrarojo
ledIR = PWM(Pin(5), freq=38000)




# Tu pantalla completa sigue siendo de 128x64
i2c = SoftI2C(scl=Pin(22), sda=Pin(21))
oled = SSD1306_I2C(128, 64, i2c)

# Limpiar la pantalla
oled.fill(0)
oled.show()

# Pon el nombre exacto de tu archivo PBM de 384 bytes
archivo_imagen = "rickS-_2_.pbm"

try:
    with open(archivo_imagen, 'rb') as f:
        f.readline() # Saltar 'P4'
        
        # Saltar comentarios
        linea = f.readline()
        while linea.startswith(b'#'):
            linea = f.readline()
            
        # Leer los 384 bytes de la imagen
        data = bytearray(f.read())
        
    if len(data) != 384:
        print(f"ADVERTENCIA: Se leyeron {len(data)} bytes, pero una imagen de 64x48 necesita 384 bytes.")
        
    # CAMBIO CLAVE: Creamos el FrameBuffer con tamaño 64x48
    fbuf = framebuf.FrameBuffer(data, 64, 48, framebuf.MONO_HLSB)
    
    # CENTRADO EN PANTALLA:
    # La pantalla tiene 128 de ancho. La imagen 64. Sobran 64. La mitad es 32 (X).
    # La pantalla tiene 64 de alto. La imagen 48. Sobran 16. La mitad es 8 (Y).
    oled.blit(fbuf, 32, 8) 
    
    # Si quisieras la imagen pegada arriba a la izquierda, usarías: oled.blit(fbuf, 0, 0)
    
    oled.show()

except OSError:
    print(f"Error: No se pudo encontrar el archivo {archivo_imagen} en el ESP32.")
except ValueError as e:
    print(f"Error: Los datos no coinciden. {e}")