# display.py - Pilote GC9A01 240x240 (ecran rond 1.28", ESP32-2424S012) en MicroPython pur.
# Meme API que la version ST7789 (branche main) : le reste du code ne change pas.
#
# RESOLUTION NATIVE 240x240 SANS PSRAM : un framebuffer RGB565 ferait 115 200 octets (impossible sur ESP32-C3).
# On dessine donc dans un framebuffer 4 bits par pixel (16 couleurs, 28 800 octets) a la VRAIE resolution 240x240,
# et on convertit en RGB565 ligne par ligne au moment d'envoyer a l'ecran (fastexp.py, code natif viper).
# Les scenes continuent d'utiliser des couleurs RGB565 normales (rgb(), wheel()...) : la palette de 16 couleurs
# est construite automatiquement pour chaque scene (d.reset_palette() au debut de la scene), puis chaque couleur
# demandee est remplacee par la plus proche de la palette. Tout est net : textes, traits, cercles en 240x240.
import framebuf
import gc
import time
from machine import Pin, SPI, PWM

try:
    from fastexp import expand as _expand
except Exception:                                # pas de viper : version Python (LENTE)
    print("fastexp indisponible : conversion lente")

    def _expand(src, dst, lut, n):
        j = 0
        for i in range(n):
            v = src[i]
            a = (v >> 4) * 2
            b = (v & 15) * 2
            dst[j] = lut[a]; dst[j + 1] = lut[a + 1]
            dst[j + 2] = lut[b]; dst[j + 3] = lut[b + 1]
            j += 4

_ROWS = 8                                        # lignes converties et envoyees d'un coup
_T = 3000                                        # distance (au carre) au-dela de laquelle une couleur ajoute une entree de palette


class Display(framebuf.FrameBuffer):
    def __init__(self, pins, rotation=0, baudrate=40_000_000,
                 brightness=60, invert=True, bgr=True, scale=0):
        # pins = dict(sck=, mosi=, cs=, dc=, rst=, bl=)   (rst=None si la broche n'est pas cablee)
        # scale : ignore (garde pour compatibilite avec config.py)
        self.spi = SPI(1, baudrate=baudrate, polarity=0, phase=0,
                       sck=Pin(pins["sck"]), mosi=Pin(pins["mosi"]))
        self.cs = Pin(pins["cs"], Pin.OUT, value=1)
        self.dc = Pin(pins["dc"], Pin.OUT, value=0)
        self.rst = Pin(pins["rst"], Pin.OUT, value=1) if pins.get("rst") is not None else None
        self.bl = PWM(Pin(pins["bl"]), freq=2000, duty_u16=0)

        self.round = True
        self.k = 1
        gc.collect()
        self.buf = bytearray(240 * 120)                          # 240 x 240 a 4 bits par pixel
        self._out = bytearray(240 * 2 * _ROWS)
        self._lut = bytearray(32)                                # palette : 16 couleurs RGB565 (ordre d'envoi)
        self._pal = [(0, 0, 0)]                                  # (r, g, b) de chaque entree utilisee
        self._pc = [0]                                           # couleur d'origine (RGB565 'swappee') de chaque entree
        self._c = {}                                             # cache couleur -> numero de palette
        self._base = bytes(32)
        self._n = 0
        super().__init__(self.buf, 240, 240, framebuf.GS4_HMSB)
        self.width = self.height = 240
        print("ecran : 240x240 natif, 16 couleurs (RAM libre %d)" % gc.mem_free())

        # MADCTL : MY 0x80, MX 0x40, MV 0x20, BGR 0x08  (rotations comme Adafruit_GC9A01A)
        madctl = (0x40, 0x20, 0x80, 0xE0)[rotation & 3]
        if bgr:
            madctl |= 0x08
        self._init(madctl, invert)
        super().fill(0)
        self.show()
        self.brightness(brightness)

    # --- palette automatique ----------------------------------------------
    def reset_palette(self):
        """A appeler au debut de chaque scene : repart d'une palette vide (seul le noir est garde)."""
        self._pal = [(0, 0, 0)]
        self._pc = [0]
        self._c.clear()
        self._lut[0] = self._lut[1] = 0

    def setpal(self, cols):
        """Palette EXACTE pour les scenes a cycle de palette : cols = jusqu'a 15 tuples (r, g, b) ; l'entree 0 reste le noir.
        Dessiner ensuite avec d.col(i) (i = 1..n) puis faire tourner les couleurs avec d.rotate(k) : l'image bouge sans etre redessinee."""
        self.reset_palette()
        for r, g, b in cols[:15]:
            v = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
            c = ((v & 0xFF) << 8) | (v >> 8)                     # 'swappee' comme gfx.rgb()
            n = len(self._pal)
            self._pal.append((r & 0xF8, g & 0xFC, b & 0xF8))
            self._pc.append(c)
            self._lut[n * 2] = c & 0xFF
            self._lut[n * 2 + 1] = c >> 8
        self._base = bytes(self._lut)
        self._n = len(self._pal) - 1

    def col(self, i):
        """Couleur de l'entree i de la palette (a passer a fill_rect, ellipse, line...)."""
        return self._pc[i]

    def rotate(self, k):
        """Fait tourner les couleurs 1..n de k crans (animation de palette : gratuite, aucun redessin)."""
        n, b, lut = self._n, self._base, self._lut
        for i in range(n):
            j = (i + k) % n
            lut[(i + 1) * 2] = b[(j + 1) * 2]
            lut[(i + 1) * 2 + 1] = b[(j + 1) * 2 + 1]

    def _ix(self, col):
        i = self._c.get(col)
        if i is not None:
            return i
        v = ((col & 0xFF) << 8) | (col >> 8)                     # RGB565 normal
        r, g, b = (v >> 8) & 0xF8, (v >> 3) & 0xFC, (v << 3) & 0xF8
        best, bd = 0, 1 << 30
        n = 0
        for p in self._pal:
            dr, dg, db = r - p[0], g - p[1], b - p[2]
            dd = dr * dr + dg * dg + db * db
            if dd < bd:
                best, bd = n, dd
            n += 1
        if bd > _T and len(self._pal) < 16:                      # couleur nouvelle : on l'ajoute a la palette
            best = len(self._pal)
            self._pal.append((r, g, b))
            self._pc.append(col)
            self._lut[best * 2] = col & 0xFF
            self._lut[best * 2 + 1] = col >> 8
        if len(self._c) > 220:
            self._c.clear()
        self._c[col] = best
        return best

    # --- dessin : memes methodes que framebuf, les couleurs sont converties en numeros de palette
    def fill(self, c):
        super().fill(self._ix(c))

    def fill_rect(self, x, y, w, h, c):
        super().fill_rect(x, y, w, h, self._ix(c))

    def pixel(self, x, y, c=None):
        if c is None:
            i = super().pixel(x, y)
            return self._pc[i] if i < len(self._pc) else 0
        super().pixel(x, y, self._ix(c))

    def hline(self, x, y, w, c):
        super().hline(x, y, w, self._ix(c))

    def vline(self, x, y, h, c):
        super().vline(x, y, h, self._ix(c))

    def line(self, x1, y1, x2, y2, c):
        super().line(x1, y1, x2, y2, self._ix(c))

    def rect(self, x, y, w, h, c, f=False):
        super().rect(x, y, w, h, self._ix(c), f)

    def ellipse(self, x, y, xr, yr, c, f=False, m=15):
        super().ellipse(x, y, xr, yr, self._ix(c), f, m)

    def text(self, s, x, y, c=0xFFFF):
        super().text(s, x, y, self._ix(c))

    # --- bas niveau -------------------------------------------------------
    def _cmd(self, c, data=None):
        self.cs(0)
        self.dc(0)
        self.spi.write(bytes((c,)))
        if data:
            self.dc(1)
            self.spi.write(data)
        self.cs(1)

    def _init(self, madctl, invert):
        if self.rst is not None:
            self.rst(1); time.sleep_ms(10)
            self.rst(0); time.sleep_ms(20)
            self.rst(1); time.sleep_ms(120)
        else:
            self._cmd(0x01); time.sleep_ms(150)  # reset logiciel
        c = self._cmd
        # sequence d'initialisation GC9A01 usuelle (Arduino_GFX / TFT_eSPI)
        c(0xEF)
        c(0xEB, b"\x14")
        c(0xFE)
        c(0xEF)
        c(0xEB, b"\x14")
        c(0x84, b"\x40"); c(0x85, b"\xFF"); c(0x86, b"\xFF"); c(0x87, b"\xFF")
        c(0x88, b"\x0A"); c(0x89, b"\x21"); c(0x8A, b"\x00"); c(0x8B, b"\x80")
        c(0x8C, b"\x01"); c(0x8D, b"\x01"); c(0x8E, b"\xFF"); c(0x8F, b"\xFF")
        c(0xB6, b"\x00\x00")
        c(0x36, bytes((madctl,)))
        c(0x3A, b"\x05")                        # RGB565
        c(0x90, b"\x08\x08\x08\x08")
        c(0xBD, b"\x06")
        c(0xBC, b"\x00")
        c(0xFF, b"\x60\x01\x04")
        c(0xC3, b"\x13")
        c(0xC4, b"\x13")
        c(0xC9, b"\x22")
        c(0xBE, b"\x11")
        c(0xE1, b"\x10\x0E")
        c(0xDF, b"\x21\x0c\x02")
        c(0xF0, b"\x45\x09\x08\x08\x26\x2A")
        c(0xF1, b"\x43\x70\x72\x36\x37\x6F")
        c(0xF2, b"\x45\x09\x08\x08\x26\x2A")
        c(0xF3, b"\x43\x70\x72\x36\x37\x6F")
        c(0xED, b"\x1B\x0B")
        c(0xAE, b"\x77")
        c(0xCD, b"\x63")
        c(0x70, b"\x07\x07\x04\x0E\x0F\x09\x07\x08\x03")
        c(0xE8, b"\x34")
        c(0x62, b"\x18\x0D\x71\xED\x70\x70\x18\x0F\x71\xEF\x70\x70")
        c(0x63, b"\x18\x11\x71\xF1\x70\x70\x18\x13\x71\xF3\x70\x70")
        c(0x64, b"\x28\x29\xF1\x01\xF1\x00\x07")
        c(0x66, b"\x3C\x00\xCD\x67\x45\x45\x10\x00\x00\x00")
        c(0x67, b"\x00\x3C\x00\x00\x00\x01\x54\x10\x32\x98")
        c(0x74, b"\x10\x85\x80\x00\x00\x4E\x00")
        c(0x98, b"\x3e\x07")
        c(0x35)                                 # TE on
        c(0x21 if invert else 0x20)             # inversion
        c(0x11); time.sleep_ms(120)             # sortie de veille
        c(0x29); time.sleep_ms(20)              # affichage ON

    def _window(self):
        self._cmd(0x2A, b"\x00\x00\x00\xEF")
        self._cmd(0x2B, b"\x00\x00\x00\xEF")

    # --- API --------------------------------------------------------------
    def show(self):
        """Convertit le framebuffer 4 bits en RGB565 et l'envoie a l'ecran."""
        self._window()
        self.cs(0)
        self.dc(0)
        self.spi.write(b"\x2c")
        self.dc(1)
        mv = memoryview(self.buf)
        out, lut, n = self._out, self._lut, 120 * _ROWS
        for y in range(0, 240, _ROWS):
            _expand(mv[y * 120:y * 120 + n], out, lut, n)
            self.spi.write(out)
        self.cs(1)

    def show_raw(self, data):
        """Envoie directement une image RGB565 (big-endian) 240x240 (115 200 octets) ou 120x120 (agrandie x2)."""
        self._window()
        self.cs(0)
        self.dc(0)
        self.spi.write(b"\x2c")
        self.dc(1)
        mv = memoryview(data)
        if len(mv) >= 240 * 240 * 2:
            self.spi.write(mv)
        else:                                    # image 120x120 : chaque pixel -> 2 x 2
            row = bytearray(480)
            for y in range(120):
                j = 0
                for i in range(0, 240, 2):
                    a, b = mv[y * 240 + i], mv[y * 240 + i + 1]
                    row[j] = row[j + 2] = a
                    row[j + 1] = row[j + 3] = b
                    j += 4
                self.spi.write(row)
                self.spi.write(row)
        self.cs(1)

    def brightness(self, pct):
        pct = max(0, min(100, int(pct)))
        self.bl.duty_u16(pct * 65535 // 100)
