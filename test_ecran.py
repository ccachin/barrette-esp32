# test_ecran.py - verifie l'ecran rond : couleurs, orientation, centrage. Lancer dans Thonny (F5).
import config
from display import Display
from gfx import *

d = Display(config.PINS, rotation=config.ROTATION, baudrate=config.SPI_BAUD,
            brightness=80, invert=config.INVERT, bgr=config.BGR)
w, h = d.width, d.height
d.fill(0)
# 4 secteurs de couleur : haut = rouge, droite = vert, bas = bleu, gauche = blanc
d.fill_rect(w // 2 - 30, 0, 60, 50, RED)
d.fill_rect(w - 50, h // 2 - 30, 50, 60, GREEN)
d.fill_rect(w // 2 - 30, h - 50, 60, 50, BLUE)
d.fill_rect(0, h // 2 - 30, 50, 60, WHITE)
d.ellipse(w // 2, h // 2, w // 2 - 1, h // 2 - 1, WHITE)          # cercle : doit toucher le bord de l'ecran sur 4 cotes
d.text("HAUT", w // 2 - 16, 56, WHITE)
d.text("ROUGE en haut", w // 2 - 52, 100, RED)
d.text("VERT a droite", w // 2 - 48, 116, GREEN)
d.text("BLEU en bas", w // 2 - 44, 132, BLUE)
d.text("%dx%d" % (w, h), w // 2 - 28, 150, WHITE)
d.show()
print("HAUT doit etre en haut. Si l'image est tournee : ROTATION = 1, 2 ou 3 dans config_local.py.")
print("Si ROUGE n'est pas rouge : BGR = False. Si negatif : INVERT = False.")
