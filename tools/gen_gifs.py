"""Pixel art animado do perfil: 'Peak Valley' ao entardecer (topo) e à noite (rodapé).
Desenhado em baixa resolução e ampliado sem suavizar. Original, sem assets de terceiros."""
import math, random
from PIL import Image, ImageDraw

W, H, S = 240, 68, 4  # 960x272 final
FRAMES = 32

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def ridge(seed, base, amp, rough):
    rnd = random.Random(seed)
    pts, y = [], base
    for x in range(W + 1):
        y += rnd.uniform(-rough, rough)
        y = max(base - amp, min(base + amp // 3, y))
        pts.append(int(y))
    # suaviza um pouco pra parecer serra
    return [int(sum(pts[max(0, i - 2):i + 3]) / len(pts[max(0, i - 2):i + 3])) for i in range(W + 1)]

def peaks(seed, base, n, hmin, hmax):
    rnd = random.Random(seed)
    xs = sorted(rnd.randint(0, W) for _ in range(n))
    hs = [rnd.randint(hmin, hmax) for _ in xs]
    out = []
    for x in range(W + 1):
        y = base
        for px, ph in zip(xs, hs):
            y = min(y, base - ph + abs(x - px) * 0.9)
        out.append(int(y))
    return out

def scene(night, f):
    t = f / FRAMES
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    if night:
        top, bot = (12, 14, 38), (44, 38, 92)
    else:
        top, bot = (38, 32, 86), (252, 150, 98)
    for y in range(H):  # céu em faixas (dithering de pixel art)
        k = min(1, y / 44)
        band = round(k * 8) / 8
        d.line([(0, y), (W, y)], fill=lerp(top, bot, band))
    rnd = random.Random(7)
    for i in range(45 if night else 18):  # estrelas piscando
        x, y = rnd.randint(0, W - 1), rnd.randint(0, 26)
        ph = rnd.random()
        if (math.sin((t + ph) * 2 * math.pi) > (0.2 if night else 0.6)):
            d.point((x, y), fill=(255, 244, 214))
    if night:  # lua
        d.ellipse([196, 6, 208, 18], fill=(250, 240, 200))
        d.ellipse([200, 4, 212, 16], fill=lerp(top, bot, round(min(1, 8 / 44) * 8) / 8))
    else:  # sol se pondo atrás do pico
        d.ellipse([150, 22, 172, 44], fill=(255, 214, 120))
    # nuvens andando
    for cy, spd, cw in ((12, 1, 26), (20, 2, 18)):
        cx = int((t * W * spd) % (W + cw)) - cw
        col = (120, 110, 170) if night else (255, 196, 160)
        d.rectangle([cx, cy, cx + cw, cy + 2], fill=col)
        d.rectangle([cx + 4, cy - 2, cx + cw - 6, cy], fill=col)
    far = peaks(3, 46, 6, 14, 26)
    mid = peaks(11, 54, 7, 8, 18)
    near = ridge(5, 58, 6, 1.2)
    cf = [(70, 62, 120), (46, 40, 88), (26, 24, 56)] if night else [(150, 92, 140), (96, 60, 110), (52, 36, 78)]
    for layer, col in zip((far, mid, near), cf):
        for x in range(W):
            d.line([(x, layer[x]), (x, H)], fill=col)
    # neve nos picos mais altos
    for x in range(W):
        if far[x] < 26:
            d.line([(x, far[x]), (x, far[x] + 2)], fill=(230, 226, 240) if not night else (170, 170, 210))
    # rio brilhando no vale
    for y in range(60, H):
        w = (y - 58) * 3
        cx = 120 + int(math.sin(y * 0.6) * 3)
        for x in range(cx - w // 2, cx + w // 2):
            sh = math.sin((x * 0.5 + y + t * 2 * math.pi * 3))
            col = (120, 170, 230) if sh > 0.7 else ((40, 70, 130) if night else (70, 110, 170))
            d.point((x, y), fill=col)
    # pinheiros
    for tx in (18, 30, 44, 186, 200, 214, 228):
        base = near[tx] + 1
        dark = (14, 30, 32) if night else (24, 52, 48)
        for i in range(7):
            d.line([(tx - i // 2, base - 7 + i), (tx + i // 2, base - 7 + i)], fill=dark)
    # dev com laptop na pedra + fogueira
    gx, gy = 66, near[66]
    d.rectangle([gx - 6, gy - 2, gx + 8, gy + 1], fill=(60, 56, 70))  # pedra
    d.rectangle([gx, gy - 8, gx + 2, gy - 3], fill=(40, 70, 120))     # corpo (moletom)
    d.rectangle([gx, gy - 11, gx + 2, gy - 9], fill=(232, 186, 150))   # cabeça
    d.rectangle([gx, gy - 12, gx + 2, gy - 12], fill=(40, 28, 24))     # cabelo
    glow = (120, 220, 255) if (f // 4) % 2 else (90, 190, 240)
    d.rectangle([gx + 3, gy - 6, gx + 6, gy - 4], fill=glow)           # tela
    d.line([(gx + 3, gy - 3), (gx + 7, gy - 3)], fill=(180, 180, 190))  # teclado
    if (f // 2) % 2:  # digitando
        d.point((gx + 3, gy - 4), fill=(232, 186, 150))
    # cachorrinho dormindo do lado
    d.rectangle([gx - 5, gy - 4, gx - 2, gy - 3], fill=(190, 140, 90))
    d.point((gx - 5, gy - 5), fill=(190, 140, 90))
    fx, fy = 84, near[84]
    flick = [(255, 220, 90), (255, 160, 60), (240, 90, 50)]
    for i in range(4):
        h = 2 + ((f + i * 3) % 4)
        d.line([(fx + i - 2, fy), (fx + i - 2, fy - h)], fill=flick[(f + i) % 3])
    d.line([(fx - 3, fy + 1), (fx + 2, fy + 1)], fill=(90, 60, 40))
    for k in range(3):  # fumaça/brasas subindo
        sy = fy - 6 - ((f * 1 + k * 10) % 22)
        sx = fx + int(math.sin((f + k * 7) * 0.4) * 2)
        d.point((sx, sy), fill=(255, 200, 120) if k == 0 else (150, 140, 160))
    if night:  # vaga-lumes
        r2 = random.Random(9)
        for i in range(10):
            bx, by = r2.randint(0, W), r2.randint(44, 64)
            x = int(bx + math.sin((t + i) * 2 * math.pi) * 4)
            y = int(by + math.cos((t * 2 + i) * 2 * math.pi) * 2)
            if (f + i * 3) % 8 < 5:
                d.point((x % W, y), fill=(220, 255, 140))
    return im.resize((W * S, H * S), Image.NEAREST)

for name, night in (("header.gif", False), ("footer.gif", True)):
    frames = [scene(night, f).convert("P", palette=Image.ADAPTIVE, colors=64) for f in range(FRAMES)]
    frames[0].save(name, save_all=True, append_images=frames[1:], duration=120, loop=0, optimize=True, disposal=1)
    print(name)
