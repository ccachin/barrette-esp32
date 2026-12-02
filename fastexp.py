# fastexp.py - convertit des pixels 4 bits (2 par octet) en RGB565 grace a une palette de 16 couleurs.
# viper = code natif rapide. Importe dans un try/except par display.py.
import micropython


@micropython.viper
def expand(src: ptr8, dst: ptr8, lut: ptr8, n: int):
    j = 0
    for i in range(n):
        v = int(src[i])
        a = (v >> 4) * 2
        b = (v & 15) * 2
        dst[j] = lut[a]
        dst[j + 1] = lut[a + 1]
        dst[j + 2] = lut[b]
        dst[j + 3] = lut[b + 1]
        j += 4
