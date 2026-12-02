# config.py - C'EST LE FICHIER A MODIFIER pour personnaliser la barrette.
from scenes import *
from scenes_fx import *
from led import leds            # leds(scene, effet...) : choisir l'effet de la LED pour une scene

# --- Materiel : ESP32-2424S012 (ESP32-C3 + ecran rond 1.28" GC9A01 240x240 + tactile CST816) -------
# Brochage de la carte (verifie par des projets tiers, a confirmer avec test_ecran.py / test_tactile.py).
PINS = dict(sck=6, mosi=7, cs=10, dc=2, rst=None, bl=3)   # rst=None : reset par logiciel
ROTATION = 0            # 0 / 1 / 2 / 3 = quart de tour ; si l'image est a l'envers, essayer 2
SPI_BAUD = 40_000_000   # essayer 80_000_000 si stable
INVERT = True           # mettre False si les couleurs sont en negatif
BGR = True              # mettre False si rouge et bleu sont inverses
DEBUG_MEM = True        # affiche la RAM libre dans la console (diagnostic memoire / Wi-Fi)
FB_SCALE = 0            # 0 = automatique (240x240 si la RAM le permet, sinon 120x120 agrandi x2) ; 1 = 240x240 force ; 2 = 120x120 force
ROUND = True            # ecran rond : les scenes evitent les coins, les ecrans de texte sont centres

# Tactile CST816 (I2C 0x15). TOUCH_SWAP / FLIP_X / FLIP_Y si les gestes sont inverses (voir test_tactile.py)
TOUCH = dict(sda=4, scl=5, rst=1, irq=0)
TOUCH_SWAP, TOUCH_FLIP_X, TOUCH_FLIP_Y = False, False, False
TOUCH_ENABLED = True
BUTTON_PIN = 9          # bouton BOOT (GPIO9) : appui court = scene suivante, long = Wi-Fi, tres long = veille

# Pas de LED WS2812 sur cette carte. (La carte a un interrupteur : il coupe l'alimentation.)
LED_ENABLED = False
LED_PIN = 8
LED_COUNT = 1
LED_BRIGHTNESS = 30
LED_ORDER = "GRB"

# --- Economie d'energie (batterie) ---------------------------------------------
CPU_MHZ = 160           # 80 / 160 / 240 : moins = moins de consommation (mais animations moins fluides)
FRAME_MS = 40           # 40 = 25 images/s max ; 60 = 16 images/s (plus econome)
WIFI_AUTO_OFF = 120     # le Wi-Fi s'eteint 120 s apres le dernier telephone connecte (0 = jamais)
                        # Appui LONG (1,5 s) sur BOOT : rallume / eteint le Wi-Fi
WIFI_TXPOWER = 8        # puissance d'emission Wi-Fi en dBm (8 suffit pour un telephone a 1-2 m ;
                        # moins = moins de chaleur et de consommation ; 0/None = reglage par defaut)

# --- Batterie et veille ------------------------------------------------------------
# Appui sur BOOT : court = scene suivante ; 1,5 s puis relache = Wi-Fi on/off ; maintenu 4 s = VEILLE PROFONDE (un appui sur BOOT reveille).
BATTERY_ICON = False    # petite icone sur toutes les scenes : "auto" (4 s apres un appui + si < 20 %), True (toujours) ou False (jamais)
                        # Le niveau s'affiche en grand avec la scene Battery() de la PLAYLIST.
BAT_CAL = 1.0           # compare avec un multimetre : BAT_CAL = tension_mesuree / tension_affichee (voir test_batterie.py)
BAT_PIN = None         # broche ADC de la tension batterie : aucune connue sur cette carte (GPIO0-5 sont deja utilisees) -> pas de niveau
BAT_CUTOFF = 0          # (avec BAT_PIN) sous cette tension : veille profonde automatique ; 0 = desactive

# --- Reglages par defaut (modifiables ensuite depuis le telephone) ---------
MESSAGE = "Bonjour !"
BRIGHTNESS = 60         # 0-100

# --- Wi-Fi : la barrette cree son propre reseau pour changer le message -----
WEB = True
AP_SSID = "Barrette"
AP_PASSWORD = "barrette123"     # 8 caracteres minimum. CHANGE-LE (dans config_local.py) : ce mot de passe est public !
WIFI_AT_BOOT = True             # True : Wi-Fi + QR au demarrage ; False : seulement apres un appui LONG sur BOOT
WIFI_QR_SECONDS = 25            # le QR reste affiche jusqu'a ce qu'un telephone se connecte (ou ce delai)
WIFI_MAX_CLIENTS = 1            # 1 seul telephone a la fois : economise de la RAM (ESP32-C3 sans PSRAM)
WIFI_RANDOM_PASSWORD = False    # True : nouveau mot de passe a CHAQUE activation du Wi-Fi (affiche seulement dans le QR)
SHOW_PASSWORD = False           # True : ecrit aussi le mot de passe en clair sur l'ecran

# --- La playlist : les scenes s'enchainent dans cet ordre ------------------
PLAYLIST = [
    Scroll(),                                   # defile le MESSAGE ci-dessus
    Synthwave(duration=12),                     # soleil retro + grille 80s
    Equalizer(duration=12),                     # egaliseur electro (bpm=128)
    Neon("Hello", color=(255, 40, 170), duration=8),
    Sparkles(duration=10),                      # paillettes
    Glitch(duration=8),                         # texte cyberpunk (utilise MESSAGE)
    Waves(duration=12),                         # vagues pastel
    Dancefloor(duration=12),                    # piste disco
    Fireworks(duration=12),
    Rings(duration=10),                         # ondes neon
    Spiro(duration=16),                         # spirographe
    leds(Hearts(duration=8), "beat", (255, 0, 100), 140),   # exemple : effet LED choisi (voir led.py)
    Neon("Love", color=(0, 220, 255), duration=8),
    Rainbow(duration=6),
    Gallery(seconds=6),                         # diaporama des images envoyees par la page web
    Plasma(duration=8),
    Stars(duration=8),
    Matrix(duration=8),
    # Battery(duration=6),                      # niveau de batterie en grand (il faut une broche BAT_PIN)
    # Anim("frames/mon_anim", fps=12, loops=3), # images converties avec tools/gif2raw.py
]


# --- Reglages personnels -------------------------------------------------------
# Cree un fichier config_local.py (copie de config_local.example.py) pour y mettre ton mot de passe Wi-Fi,
# ta LED, etc. Il est ignore par git : tes reglages ne partent jamais sur GitHub.
try:
    from config_local import *
except ImportError:
    pass
