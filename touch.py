# touch.py - tactile capacitif CST816 (ESP32-2424S012 : I2C 0x15, SDA=4, SCL=5, INT=0, RST=1).
# Lit la position du doigt et deduit le geste a la levee du doigt :
#   "tap" (appui bref), "long" (appui maintenu), "left" / "right" / "up" / "down" (balayage).
import time
from machine import Pin, SoftI2C


class Touch:
    ADDR = 0x15

    def __init__(self, sda=4, scl=5, rst=1, irq=0, freq=400_000, swap=False, flip_x=False, flip_y=False, size=240):
        self.i2c = SoftI2C(sda=Pin(sda), scl=Pin(scl), freq=freq)
        self.irq = Pin(irq, Pin.IN) if irq is not None else None
        if rst is not None:
            r = Pin(rst, Pin.OUT, value=1)
            r(0); time.sleep_ms(10); r(1); time.sleep_ms(60)
        try:
            self.i2c.writeto_mem(self.ADDR, 0xFE, b"\x01")   # pas de mise en veille automatique de la puce
        except OSError:
            pass
        self.swap, self.fx, self.fy, self.size = swap, flip_x, flip_y, size
        self.down = False
        self.x = self.y = 0
        self._x0 = self._y0 = self._t0 = 0

    def present(self):
        """True si le controleur tactile repond sur le bus I2C."""
        try:
            return self.ADDR in self.i2c.scan()
        except OSError:
            return False

    def read(self):
        """(doigts, x, y) ou None si pas de reponse."""
        try:
            b = self.i2c.readfrom_mem(self.ADDR, 0x01, 6)
        except OSError:
            return None
        n = b[1] & 0x0F
        x = ((b[2] & 0x0F) << 8) | b[3]
        y = ((b[4] & 0x0F) << 8) | b[5]
        if self.swap:
            x, y = y, x
        if self.fx:
            x = self.size - 1 - x
        if self.fy:
            y = self.size - 1 - y
        return n, x, y

    def poll(self, long_ms=1000, move_px=40):
        """A appeler regulierement (~30 ms). Retourne un geste a la levee du doigt, sinon None."""
        r = self.read()
        if r is None:
            return None
        n, x, y = r
        now = time.ticks_ms()
        if n and not self.down:                       # doigt pose
            self.down = True
            self._x0, self._y0, self._t0 = x, y, now
            self.x, self.y = x, y
            return None
        if n and self.down:                           # doigt qui bouge
            self.x, self.y = x, y
            return None
        if not n and self.down:                       # doigt leve : on classe le geste
            self.down = False
            dx, dy = self.x - self._x0, self.y - self._y0
            if abs(dx) < move_px and abs(dy) < move_px:
                return "long" if time.ticks_diff(now, self._t0) > long_ms else "tap"
            if abs(dx) > abs(dy):
                return "right" if dx > 0 else "left"
            return "down" if dy > 0 else "up"
        return None
