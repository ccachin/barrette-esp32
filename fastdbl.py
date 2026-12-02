# fastdbl.py - double chaque pixel RGB565 d'une ligne (viper = code natif rapide). Importe dans un try/except par display.py.
import micropython


@micropython.viper
def dbl(src: ptr8, dst: ptr8, n: int):
    j = 0
    i = 0
    m = n * 2
    while i < m:
        a = src[i]
        b = src[i + 1]
        dst[j] = a
        dst[j + 1] = b
        dst[j + 2] = a
        dst[j + 3] = b
        i += 2
        j += 4
