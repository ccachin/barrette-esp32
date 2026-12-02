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
d.fill(0)
d.text("Touche l'ecran", 64, 110, WHITE)
d.show()
print("Balayage gauche/droite/haut/bas, appui bref, appui long. Ctrl+C pour arreter.")
while True:
    g = t.poll()
    if t.down:
        d.fill(0)
        d.fill_rect(max(0, t.x - 6), max(0, t.y - 6), 12, 12, GREEN)
        d.text("x=%d y=%d" % (t.x, t.y), 80, 200, WHITE)
        d.text("geste : " + last, 70, 30, WHITE)
        d.show()
    if g:
        last = g
        print("geste :", g, "(x=%d, y=%d)" % (t.x, t.y))
        d.fill(0)
        d.text("geste : " + g, 70, 110, WHITE)
        d.show()
    time.sleep_ms(30)
