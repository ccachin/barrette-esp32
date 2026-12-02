# display.py - Pilote GC9A01 240x240 (ecran rond 1.28", ESP32-2424S012) en MicroPython pur.
# Meme API que la version ST7789 (branche main) : le reste du code ne change pas.
# L'ecran est un "framebuffer" RGB565 en RAM : d.fill(), d.text(), d.fill_rect()... puis d.show().
# ATTENTION : 240 x 240 x 2 = 115 200 octets. L'ESP32-C3 n'a pas de PSRAM : si cette memoire n'est pas disponible,
# l'ecran passe tout seul en DEMI-RESOLUTION (120 x 120 dessines, chaque pixel est affiche en 2 x 2) : 28 800 octets.
# scale : 0 = automatique, 1 = 240x240 force, 2 = 120x120 force.
import framebuf
import gc
import time
from machine import Pin, SPI, PWM

try:
    from fastdbl import dbl as _dbl
except Exception:                                # pas de viper : version Python (plus lente)
    def _dbl(src, dst, n):
        j = 0
        for i in range(0, n * 2, 2):
            a, b = src[i], src[i + 1]
            dst[j] = dst[j + 2] = a
            dst[j + 1] = dst[j + 3] = b
            j += 4


class Display(framebuf.FrameBuffer):
    def __init__(self, pins, rotation=0, baudrate=40_000_000,
                 brightness=60, invert=True, bgr=True, scale=0):
        # pins = dict(sck=, mosi=, cs=, dc=, rst=, bl=)   (rst=None si la broche n'est pas cablee)
        self.spi = SPI(1, baudrate=baudrate, polarity=0, phase=0,
                       sck=Pin(pins["sck"]), mosi=Pin(pins["mosi"]))
        self.cs = Pin(pins["cs"], Pin.OUT, value=1)
        self.dc = Pin(pins["dc"], Pin.OUT, value=0)
        self.rst = Pin(pins["rst"], Pin.OUT, value=1) if pins.get("rst") is not None else None
        self.bl = PWM(Pin(pins["bl"]), freq=2000, duty_u16=0)

        self.round = True
        gc.collect()
        k = scale
        if k != 2:
            try:
                self.buf = bytearray(240 * 240 * 2)
                k = 1
            except MemoryError:
                if k == 1:
                    raise
                k = 2
        if k == 2:
            gc.collect()
            self.buf = bytearray(120 * 120 * 2)
            self._row = bytearray(240 * 2)
        self.k = k
        self.width = self.height = 240 // k
        super().__init__(self.buf, self.width, self.height, framebuf.RGB565)
        print("ecran : %dx%d logique, agrandi x%d (RAM libre %d)" % (self.width, self.height, k, gc.mem_free()))

        # MADCTL : MY 0x80, MX 0x40, MV 0x20, BGR 0x08  (rotations comme Adafruit_GC9A01A)
        madctl = (0x40, 0x20, 0x80, 0xE0)[rotation & 3]
        if bgr:
            madctl |= 0x08
        self._init(madctl, invert)
        self.fill(0)
        self.show()
        self.brightness(brightness)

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
        """Envoie le framebuffer a l'ecran."""
        self.show_raw(self.buf)

    def show_raw(self, data):
        """Envoie directement un buffer RGB565 (big-endian) a l'ecran."""
        self._window()
        self.cs(0)
        self.dc(0)
        self.spi.write(b"\x2c")
        self.dc(1)
        if self.k == 1:
            self.spi.write(data)
        else:                                    # demi-resolution : chaque pixel -> 2 x 2
            w = self.width
            mv = memoryview(data)
            row = self._row
            for y in range(self.height):
                _dbl(mv[y * w * 2:(y + 1) * w * 2], row, w)
                self.spi.write(row)
                self.spi.write(row)
        self.cs(1)

    def brightness(self, pct):
        pct = max(0, min(100, int(pct)))
        self.bl.duty_u16(pct * 65535 // 100)
