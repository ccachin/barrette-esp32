# scenes_round.py - animations pensees pour l'ecran rond 240x240 (16 couleurs).
# Plusieurs utilisent l'ANIMATION DE PALETTE : l'image est dessinee une fois, puis seules les couleurs tournent
# (d.rotate) : tres fluide, presque gratuit pour le processeur.
import math
import random
from scenes import Scene
from gfx import SIN

TAU = 6.2831853


def hsv(h, s=1.0, v=1.0):
    """h 0..1 -> (r, g, b) 0..255"""
    h = (h % 1.0) * 6
    i = int(h)
    f = h - i
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r, g, b = ((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))[i % 6]
    return int(r * 255), int(g * 255), int(b * 255)


def rainbow(n=15, v=1.0, s=1.0):
    return [hsv(i / n, s, v) for i in range(n)]


# ---------------------------------------------------------------------------
class Tunnel(Scene):
    """Tunnel hypnotique : anneaux concentriques dont les couleurs tournent (animation de palette)."""
    title = "Tunnel"

    def __init__(self, speed=20, duration=12):
        super().__init__(duration)
        self.speed = speed

    def start(self, d, S):
        # dégradé clair -> fonce repete : effet de profondeur
        d.setpal([hsv(i / 15, 1.0, 0.35 + 0.65 * (1 - abs((i % 15) - 7) / 7)) for i in range(15)])
        cx = cy = d.width // 2
        n = 26
        w = (cx + 4) // n
        for k in range(n, 0, -1):
            d.ellipse(cx, cy, k * w, k * w, d.col(1 + k % 15), True)
        d.ellipse(cx, cy, w, w, 0, True)

    def frame(self, d, S, t):
        d.rotate(t * self.speed // 1000)
        return False


# ---------------------------------------------------------------------------
class Spirale(Scene):
    """Spirale arc-en-ciel qui tourne (animation de palette)."""
    title = "Spirale"

    def __init__(self, arms=3, speed=16, duration=12):
        super().__init__(duration)
        self.arms, self.speed = arms, speed

    def start(self, d, S):
        d.setpal(rainbow(15))
        cx = cy = d.width // 2
        R = cx
        for r in range(1, R + 2, 2):
            n = max(8, int(TAU * r / 1.6))
            for k in range(n):
                a = TAU * k / n
                idx = int((a * self.arms / TAU * 15 + r * 0.22)) % 15 + 1
                d.fill_rect(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), 2, 2, d.col(idx))

    def frame(self, d, S, t):
        d.rotate(t * self.speed // 1000)
        return False


# ---------------------------------------------------------------------------
class Globe(Scene):
    """Globe de points colores qui tourne en 3D."""
    title = "Globe"

    def __init__(self, count=110, duration=14):
        super().__init__(duration)
        self.count = count

    def start(self, d, S):
        d.setpal(rainbow(15))
        n = self.count
        ga = 2.399963
        self.pts = []
        for i in range(n):
            y = 1 - 2 * (i + 0.5) / n
            r = math.sqrt(1 - y * y)
            self.pts.append((r * math.cos(ga * i), y, r * math.sin(ga * i), 1 + int((y + 1) * 7.4)))

    def frame(self, d, S, t):
        d.fill(0)
        cx = cy = d.width // 2
        R = cx - 22
        a = t / 1400
        b = 0.45 + 0.25 * math.sin(t / 2600)
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        front, back = [], []
        for x, y, z, c in self.pts:
            x2 = x * ca + z * sa
            z2 = -x * sa + z * ca
            y2 = y * cb - z2 * sb
            z3 = y * sb + z2 * cb
            (front if z3 > 0 else back).append((int(cx + x2 * R), int(cy + y2 * R), z3, c))
        col = d.col
        for x, y, z, c in back:
            d.fill_rect(x - 1, y - 1, 2, 2, col(c))
        for x, y, z, c in front:
            s = 2 + int(z * 4)
            d.fill_rect(x - s // 2, y - s // 2, s, s, col(c))
        d.ellipse(cx, cy, R + 8, R + 8, col(1 + (t // 90) % 15))
        return False


# ---------------------------------------------------------------------------
class Radar(Scene):
    """Radar vert avec balayage et cibles qui s'allument."""
    title = "Radar"

    def __init__(self, duration=14):
        super().__init__(duration)

    def start(self, d, S):
        d.setpal([(0, 40 + 12 * i, 0) for i in range(12)] + [(120, 255, 120), (255, 255, 255), (255, 80, 60)])
        self.tg = [[random.randrange(15, 108), random.random() * TAU, -9999] for _ in range(7)]

    def frame(self, d, S, t):
        d.fill(0)
        cx = cy = d.width // 2
        col = d.col
        for r in (30, 60, 90, 118):
            d.ellipse(cx, cy, r, r, col(3))
        d.hline(cx - 118, cy, 237, col(3))
        d.vline(cx, cy - 118, 237, col(3))
        a = (t / 900.0) % TAU
        for k in range(26):                         # traine du balayage : de plus en plus sombre
            ang = a - k * 0.045
            d.line(cx, cy, cx + int(118 * math.cos(ang)), cy + int(118 * math.sin(ang)), col(12 - k // 2))
        d.line(cx, cy, cx + int(118 * math.cos(a)), cy + int(118 * math.sin(a)), col(13))
        for g in self.tg:
            da = (a - g[1]) % TAU
            if da < 0.12:
                g[2] = t
            age = t - g[2]
            if age < 1400:
                x, y = cx + int(g[0] * math.cos(g[1])), cy + int(g[0] * math.sin(g[1]))
                c = 15 if age < 250 else 12 - age * 10 // 1400
                s = 6 if age < 250 else 4
                d.fill_rect(x - s // 2, y - s // 2, s, s, col(max(c, 4)) if c != 15 else col(15))
        return False


# ---------------------------------------------------------------------------
class Billes(Scene):
    """Billes lumineuses avec traînée qui rebondissent dans un cercle."""
    title = "Billes"
    N = 5
    TR = 9

    def __init__(self, duration=14):
        super().__init__(duration)

    def start(self, d, S):
        pal = []
        for i in range(self.N):
            h = i / self.N
            pal += [hsv(h, 0.4, 1.0), hsv(h, 1.0, 0.8), hsv(h, 1.0, 0.4)]
        d.setpal(pal)
        self.b = []
        for i in range(self.N):
            a = random.random() * TAU
            v = random.randrange(110, 190)
            self.b.append([100 + random.randrange(-30, 30), 100 + random.randrange(-30, 30),
                           v * math.cos(a), v * math.sin(a), 8 + i * 2, []])
        self.last = 0

    def frame(self, d, S, t):
        dt = min(0.06, (t - self.last) / 1000)
        self.last = t
        d.fill(0)
        c0 = d.width // 2
        R = c0 - 3
        col = d.col
        d.ellipse(c0, c0, R, R, col(2))
        for i, b in enumerate(self.b):
            b[0] += b[2] * dt
            b[1] += b[3] * dt
            dx, dy = b[0] - c0, b[1] - c0
            dist = math.sqrt(dx * dx + dy * dy)
            lim = R - b[4] - 2
            if dist > lim:                          # rebond sur le bord du cercle
                nx, ny = dx / dist, dy / dist
                dot = b[2] * nx + b[3] * ny
                if dot > 0:
                    b[2] -= 2 * dot * nx
                    b[3] -= 2 * dot * ny
                b[0] = c0 + nx * lim
                b[1] = c0 + ny * lim
            tr = b[5]
            tr.append((int(b[0]), int(b[1])))
            if len(tr) > self.TR:
                tr.pop(0)
            n = len(tr)
            for j, (x, y) in enumerate(tr):
                r = max(2, b[4] * (j + 1) // n)
                d.ellipse(x, y, r, r, col(1 + i * 3 + (2 if j < n // 2 else 1)), True)
            x, y = tr[-1]
            d.ellipse(x, y, b[4], b[4], col(1 + i * 3), True)
        return False


# ---------------------------------------------------------------------------
class Mandala(Scene):
    """Mandala qui se dessine tout seul (symetrie x12), les couleurs tournent."""
    title = "Mandala"

    def __init__(self, duration=16):
        super().__init__(duration)

    def start(self, d, S):
        d.setpal(rainbow(15))
        d.fill(0)
        self.rot = [(math.cos(TAU * k / 12), math.sin(TAU * k / 12)) for k in range(12)]

    def frame(self, d, S, t):
        cx = cy = d.width // 2
        col = d.col
        for s in range(3):
            u = t / 1000.0 + s * 0.011
            r = 12 + 100 * abs(math.sin(u * 0.9) * math.cos(u * 0.37))
            a = u * 1.7 + math.sin(u * 0.5) * 2
            x, y = r * math.cos(a), r * math.sin(a)
            c = col(1 + int(u * 3 + r / 20) % 15)
            for ca, sa in self.rot:
                px, py = x * ca - y * sa, x * sa + y * ca
                d.fill_rect(cx + int(px) - 1, cy + int(py) - 1, 3, 3, c)
                d.fill_rect(cx + int(px) - 1, cy - int(py) - 1, 3, 3, c)     # symetrie miroir
        d.rotate(t // 70)
        return False


# ---------------------------------------------------------------------------
class Sunset(Scene):
    """Soleil couchant retro : ciel degrade, soleil raye, grille qui defile (palette fixe : tres rapide)."""
    title = "Soleil couchant"

    def __init__(self, duration=12):
        super().__init__(duration)

    def start(self, d, S):
        d.setpal([(10, 0, 50), (60, 0, 100), (140, 10, 130), (230, 40, 130),      # 1-4 ciel
                  (255, 230, 60), (255, 140, 60), (255, 40, 140),                  # 5-7 soleil
                  (255, 255, 255), (230, 0, 220), (255, 140, 255), (18, 0, 36)])   # 8 blanc, 9 grille, 10 horizon, 11 sol
        W = H = d.width
        self.hz = hz = H * 58 // 100
        self.sk = [1 + min(3, y * 4 // hz) for y in range(hz)]
        self.stars = [(random.randrange(30, W - 30), random.randrange(10, hz * 2 // 3)) for _ in range(25)]
        self.r = 46
        self.sun = []
        for dy in range(-46, 46, 3):
            self.sun.append((dy, int(math.sqrt(46 * 46 - dy * dy)), 5 + (dy + 46) * 3 // 92))

    def frame(self, d, S, t):
        W = H = d.width
        hz, r = self.hz, self.r
        col = d.col
        cx, cy = W // 2, hz - 8
        # ciel : 4 bandes, avec un damier fin entre deux bandes (tramage)
        bh = hz // 4 + 1
        for i in range(4):
            d.fill_rect(0, i * bh, W, bh, col(1 + i))
            if i:
                for k in range(0, 10, 2):
                    d.fill_rect(0, i * bh - 10 + k, W, 1, col(1 + i))
        for i, (x, y) in enumerate(self.stars):
            if (t // 250 + i) % 4:
                d.fill_rect(x, y, 2, 2, col(8))
        for dy, hw, c in self.sun:
            d.fill_rect(cx - hw, cy + dy, 2 * hw, 3, col(c))
        off = (t // 110) % 9
        for k in range(6):                                      # bandes de ciel qui coupent le soleil
            sy = cy + 2 + k * 9 + off
            if sy < hz:
                d.fill_rect(cx - r, sy, 2 * r, 2 + k // 2, col(1 + min(3, sy * 4 // hz)))
        d.fill_rect(0, hz, W, H - hz, col(11))
        d.hline(0, hz, W, col(10))
        f = (t / 1000.0) % 1.0
        for i in range(8):
            u = (i + f) / 8
            y = hz + int(u * u * (H - hz))
            if y < H:
                d.hline(0, y, W, col(9))
        for j in range(-9, 10):
            d.line(cx + j * 4, hz, cx + j * 48, H - 1, col(9))
        return False


# ---------------------------------------------------------------------------
class Aquarium(Scene):
    """Petit aquarium : poissons, algues qui ondulent, bulles."""
    title = "Aquarium"
    N = 6

    def __init__(self, duration=20):
        super().__init__(duration)

    def start(self, d, S):
        d.setpal([(30, 110, 190), (18, 80, 160), (10, 50, 120), (5, 25, 80),       # 1-4 eau (clair -> profond)
                  (225, 200, 130), (190, 160, 100),                                 # 5-6 sable
                  (30, 170, 70), (15, 110, 50),                                     # 7-8 algues
                  (255, 255, 255), (150, 210, 255),                                 # 9 blanc, 10 bulles
                  (255, 130, 20), (255, 215, 40), (255, 70, 150), (60, 230, 230),   # 11-14 poissons
                  (110, 110, 120)])                                                 # 15 rochers
        self.fish = []
        for i in range(self.N):
            self.fish.append([random.randrange(0, 240), 40 + i * 24 + random.randrange(-6, 6),
                              random.choice((-1, 1)) * random.randrange(18, 48), 11 + i % 4,
                              8 + (i % 3) * 3, random.random() * 6])
        self.bub = [[random.randrange(40, 200), random.randrange(100, 240), random.randrange(18, 40),
                     random.randrange(2, 5), random.random() * 6] for _ in range(7)]
        self.last = 0

    def frame(self, d, S, t):
        dt = min(0.06, (t - self.last) / 1000)
        self.last = t
        W = H = d.width
        col = d.col
        # eau : bandes + tramage
        for i in range(4):
            d.fill_rect(0, i * 60, W, 60, col(1 + i))
            if i:
                for k in range(0, 12, 2):
                    d.fill_rect(0, i * 60 - 12 + k, W, 1, col(1 + i))
        # rayons de lumiere
        for k in range(3):
            x = 40 + k * 70 + int(10 * math.sin(t / 1700 + k))
            d.line(x, 0, x + 40, 150, col(1))
            d.line(x + 8, 0, x + 52, 150, col(1))
        # sable et rochers
        d.ellipse(120, 252, 150, 40, col(6), True)
        d.ellipse(100, 238, 140, 30, col(5), True)
        d.ellipse(190, 214, 22, 14, col(15), True)
        d.ellipse(176, 220, 14, 9, col(15), True)
        # algues
        for i, bx in enumerate((38, 64, 170, 204)):
            for k in range(9):
                off = int((3 + k) * math.sin(t / 600.0 + i * 1.7 + k * 0.45) * k / 9)
                d.fill_rect(bx + off, 218 - k * 11, 6, 12, col(7 + (k & 1)))
        # poissons
        for f in self.fish:
            f[0] += f[2] * dt
            f[5] += dt * 5
            if f[2] > 0 and f[0] > W + 40:
                f[0] = -40
            elif f[2] < 0 and f[0] < -40:
                f[0] = W + 40
            x = int(f[0])
            y = int(f[1] + 5 * math.sin(f[5] * 0.4))
            dr = 1 if f[2] > 0 else -1
            rx, c = f[4], col(f[3])
            ry = rx * 2 // 3
            w = int(3 * math.sin(f[5] * 2))                       # coup de queue
            tx = x - dr * (rx - 2)
            for k in range(-ry, ry + 1, 2):                       # queue
                d.line(tx, y, x - dr * (rx + rx // 2 + 2), y + k * 3 // 2 + w, c)
            d.ellipse(x, y, rx, ry, c, True)                      # corps
            d.vline(x - dr * (rx // 3), y - ry + 2, 2 * ry - 3, col(9) if f[3] == 12 else col(15))
            d.fill_rect(x + dr * (rx - 5) - 1, y - 2, 3, 3, col(9))       # oeil
            d.fill_rect(x + dr * (rx - 5), y - 1, 1, 1, 0)
        # bulles
        for b in self.bub:
            b[1] -= b[2] * dt
            if b[1] < -6:
                b[0], b[1] = random.randrange(40, 200), 232
            d.ellipse(b[0] + int(4 * math.sin(t / 400.0 + b[4])), int(b[1]), b[3], b[3], col(10))
        return False
