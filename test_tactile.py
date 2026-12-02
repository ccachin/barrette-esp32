# test_tactile.py - verifie le tactile CST816 : touche l'ecran et regarde la console + l'affichage.
import time
import config
from display import Display
from touch import Touch
from gfx import *

d = Display(config.PINS, rotation=config.ROTATION, baudrate=config.SPI_BAUD,
            brightness=80, invert=config.INVERT, bgr=config.BGR)
t = Touch(flip_x=config.TOUCH_FLIP_X, flip_y=config.TOUCH_FLIP_Y, swap=config.TOUCH_SWAP, **config.TOUCH)
print("Peripheriques I2C :", [hex(a) for a in t.i2c.scan()], "(attendu : 0x15)")
last = "-"
k = 240 // d.width                           # le tactile repond en 240x240, l'ecran logique peut etre 120x120
W, H = d.width, d.height
d.fill(0)
d.text("Touche l'ecran", (W - 120) // 2, H // 2, WHITE)
d.show()
print("Balayage gauche/droite/haut/bas, appui bref, appui long. Ctrl+C pour arreter.")
while True:
    g = t.poll()
    if t.down:
        d.fill(0)
        d.fill_rect(max(0, t.x // k - 4), max(0, t.y // k - 4), 8, 8, GREEN)
        d.text("x=%d y=%d" % (t.x, t.y), (W - 8 * 11) // 2, H - 22, WHITE)
        d.show()
    if g:
        last = g
        print("geste :", g, "(x=%d, y=%d)" % (t.x, t.y))
        d.fill(0)
        d.text(g, (W - 8 * len(g)) // 2, H // 2, WHITE)
        d.show()
    time.sleep_ms(30)
