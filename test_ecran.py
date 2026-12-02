# test_ecran.py - verifie l'ecran rond : couleurs, orientation, centrage. Lancer dans Thonny (F5).
import config
from display import Display
from gfx import *

d = Display(config.PINS, rotation=config.ROTATION, baudrate=config.SPI_BAUD,
            brightness=80, invert=config.INVERT, bgr=config.BGR)
w, h = d.width, d.height
u = w / 240                                   # tout est dessine pour 240 px puis ramene a la taille logique
def S(v):
    return max(1, int(v * u))
d.fill(0)
# 4 secteurs de couleur : haut = rouge, droite = vert, bas = bleu, gauche = blanc
d.fill_rect(w // 2 - S(30), 0, S(60), S(50), RED)
d.fill_rect(w - S(50), h // 2 - S(30), S(50), S(60), GREEN)
d.fill_rect(w // 2 - S(30), h - S(50), S(60), S(50), BLUE)
d.fill_rect(0, h // 2 - S(30), S(50), S(60), WHITE)
d.ellipse(w // 2, h // 2, w // 2 - 1, h // 2 - 1, WHITE)          # cercle : doit toucher le bord de l'ecran sur 4 cotes
def T(txt, y, col):
    d.text(txt, (w - 8 * len(txt)) // 2, y, col)
T("HAUT", S(60), WHITE)
T("ROUGE", S(88), RED)
T("VERT", S(104), GREEN)
T("BLEU", S(120), BLUE)
T("%dx%d" % (w, h), S(140), WHITE)
d.show()
print("HAUT doit etre en haut. Si l'image est tournee : ROTATION = 1, 2 ou 3 dans config_local.py.")
print("Si ROUGE n'est pas rouge : BGR = False. Si negatif : INVERT = False.")
