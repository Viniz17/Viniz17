"""Pixel art animado do perfil: vale com cachoeira, cores de natureza (topo = dia com névoa, rodapé = noite).
Desenhado em baixa resolução e ampliado sem suavizar. Original, sem assets de terceiros.
Roda da raiz do repo: python tools/gen_gifs.py -> assets/header.gif, assets/footer.gif"""
import math, random
from PIL import Image, ImageDraw

W, H, S = 240, 68, 4  # 960x272 final
FRAMES = 24

DAY = dict(sky=[(178, 204, 190), (214, 226, 204), (236, 238, 214)], far=(150, 170, 168), mid=(108, 132, 130),
           rock=(74, 88, 98), rock2=(56, 68, 80), moss=(70, 104, 70), forest=(38, 70, 52), forest2=(28, 54, 42),
           leaf=(62, 104, 66), ground=(34, 60, 40), dark=(18, 36, 28), water=(112, 146, 152), water2=(150, 182, 184),
           foam=(236, 242, 234), star=None)
NIGHT = dict(sky=[(10, 20, 28), (18, 34, 44), (30, 52, 60)], far=(40, 62, 70), mid=(30, 50, 58),
             rock=(34, 46, 56), rock2=(26, 36, 46), moss=(30, 52, 40), forest=(18, 36, 30), forest2=(12, 26, 22),
             leaf=(28, 54, 40), ground=(16, 32, 24), dark=(8, 18, 14), water=(44, 70, 84), water2=(78, 110, 122),
             foam=(170, 196, 200), star=(236, 236, 214))

def peaks(seed, base, n, hmin, hmax, slope):
    rnd = random.Random(seed)
    xs = [rnd.randint(-20, W + 20) for _ in range(n)]
    hs = [rnd.randint(hmin, hmax) for _ in xs]
    return [int(min([base] + [base - h + abs(x - px) * slope for px, h in zip(xs, hs)])) for x in range(W + 1)]

def tree_round(d, x, y, r, c1, c2):
    d.ellipse([x - r, y - r * 2, x + r, y], fill=c1)
    d.ellipse([x - r + 1, y - r * 2, x + r - 2, y - r], fill=c2)
    d.line([(x, y), (x, y + 2)], fill=(40, 30, 22))

def pine(d, x, y, h, c):
    for i in range(h):
        d.line([(x - i // 2, y - h + i), (x + i // 2, y - h + i)], fill=c)

def scene(P, night, f):
    t = f / FRAMES
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):  # céu em faixas
        k = min(2, y / 20)
        a, b = P["sky"][int(k)], P["sky"][min(2, int(k) + 1)]
        u = round((k - int(k)) * 4) / 4
        d.line([(0, y), (W, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3)))
    if night:
        rnd = random.Random(7)
        for _ in range(50):
            x, y, ph = rnd.randint(0, W - 1), rnd.randint(0, 24), rnd.random()
            if math.sin((t + ph) * 2 * math.pi) > 0.1:
                d.point((x, y), fill=P["star"])
        d.ellipse([30, 5, 40, 15], fill=(232, 230, 206))
        d.ellipse([33, 4, 43, 14], fill=P["sky"][0])
    else:  # raios de luz entre as árvores
        for i, x0 in enumerate((30, 66, 112)):
            a = 0.10 + 0.05 * math.sin((t + i / 3) * 2 * math.pi)
            for k in range(40):
                for w in range(6):
                    x, y = x0 + k // 2 + w, 4 + k
                    r, g, b = im.getpixel((x, y))
                    d.point((x, y), fill=(int(r + (250 - r) * a), int(g + (250 - g) * a), int(b + (236 - b) * a)))
    far = peaks(3, 40, 7, 12, 24, 1.1)
    mid = peaks(11, 50, 8, 8, 18, 1.3)
    for x in range(W):
        d.line([(x, far[x]), (x, H)], fill=P["far"])
    for x in range(W):
        d.line([(x, mid[x]), (x, H)], fill=P["mid"])
    # penhasco com cachoeira (lado direito)
    cx0, cx1, ctop = 150, 204, 26
    rr = random.Random(21)
    for x in range(cx0 - 6, cx1 + 7):
        edge = min(x - (cx0 - 6), (cx1 + 6) - x)
        top = ctop + max(0, 10 - edge * 2) + rr.randint(0, 2)
        d.line([(x, top), (x, 60)], fill=P["rock"])
        for yy in range(top + 3, 60, 5):  # rachaduras e blocos
            if rr.random() < 0.55:
                d.point((x, yy + rr.randint(0, 1)), fill=P["rock2"])
        if rr.random() < 0.7:
            d.line([(x, top), (x, top + rr.randint(0, 2))], fill=P["moss"])
    for fx0, fw in ((164, 9), (186, 5)):  # duas quedas animadas
        for yy in range(ctop - 1, 60):
            for xx in range(fx0, fx0 + fw):
                v = (yy - f * 3 + (xx % 3) * 4) % 9
                d.point((xx, yy), fill=P["foam"] if v < 6 else P["water2"])
        for k in range(fw + 6):  # espuma na base
            if (k + f) % 3:
                d.point((fx0 - 3 + k, 59 + (k + f) % 2), fill=P["foam"])
    # árvores em cima do penhasco
    for tx, r in ((146, 6), (156, 5), (176, 4), (198, 6), (210, 5)):
        tree_round(d, tx, ctop, r, P["forest"], P["leaf"])
    # floresta de trás e chão
    for x in range(W):
        y = 52 + int(math.sin(x * 0.21) * 2 + math.sin(x * 0.07) * 2)
        if not (cx0 <= x <= cx1):
            d.line([(x, y), (x, H)], fill=P["forest2"])
    for tx in (8, 22, 34, 58, 100, 118, 134, 216, 230):
        pine(d, tx, 56, 12 + tx % 5, P["forest"])
    # rio saindo da cachoeira
    for y in range(58, H):
        for x in range(0, W):
            cxr = 170 - (y - 58) * 9
            if abs(x - cxr) < 10 + (y - 58) * 3:
                sh = math.sin(x * 0.4 + y * 1.3 - t * 2 * math.pi * 2)
                d.point((x, y), fill=P["water2"] if sh > 0.75 else P["water"])
    for x in range(W):  # margem com grama
        y = 62 + int(math.sin(x * 0.3) * 1)
        if x < 96 or x > 214:
            d.line([(x, y), (x, H)], fill=P["ground"])
            if x % 3 == 0:
                d.point((x, y - 1), fill=P["moss"])
    # arbustos na frente
    for bx in (4, 228):
        d.ellipse([bx - 8, 58, bx + 8, 70], fill=P["dark"])
        d.ellipse([bx - 6, 58, bx + 4, 64], fill=P["forest"])
    # dev na pedra, laptop, cachorro, fogueira
    gx, gy = 52, 62
    d.rectangle([gx - 7, gy - 2, gx + 8, gy + 1], fill=P["rock"])
    d.line([(gx - 6, gy - 2), (gx + 7, gy - 2)], fill=P["rock2"])
    d.rectangle([gx, gy - 8, gx + 2, gy - 3], fill=(66, 92, 70) if not night else (40, 60, 48))  # moletom verde
    d.rectangle([gx, gy - 11, gx + 2, gy - 9], fill=(222, 178, 142))
    d.line([(gx, gy - 12), (gx + 2, gy - 12)], fill=(46, 32, 24))
    glow = (170, 232, 214) if (f // 3) % 2 else (130, 210, 196)
    d.rectangle([gx + 3, gy - 6, gx + 6, gy - 4], fill=glow)
    d.line([(gx + 3, gy - 3), (gx + 7, gy - 3)], fill=(168, 170, 160))
    if (f // 2) % 2:
        d.point((gx + 3, gy - 4), fill=(222, 178, 142))
    d.rectangle([gx - 6, gy - 4, gx - 3, gy - 3], fill=(176, 128, 82))
    d.point((gx - 6, gy - 5), fill=(176, 128, 82))
    fx, fy = 70, 62
    flame = [(255, 214, 110), (244, 150, 60), (214, 86, 44)]
    for i in range(4):
        h = 2 + ((f + i * 3) % 4)
        d.line([(fx + i - 2, fy), (fx + i - 2, fy - h)], fill=flame[(f + i) % 3])
    d.line([(fx - 3, fy + 1), (fx + 2, fy + 1)], fill=(84, 58, 38))
    for k in range(3):
        sy = fy - 6 - ((f + k * 8) % 18)
        sx = fx + int(math.sin((f + k * 7) * 0.4) * 2)
        d.point((sx, sy), fill=(255, 200, 120) if k == 0 else ((170, 176, 168) if not night else (90, 104, 106)))
    if night:  # vaga-lumes
        r2 = random.Random(9)
        for i in range(12):
            bx, by = r2.randint(0, W), r2.randint(40, 62)
            x = int(bx + math.sin((t + i) * 2 * math.pi) * 4)
            y = int(by + math.cos((t * 2 + i) * 2 * math.pi) * 2)
            if (f + i * 3) % 8 < 5:
                d.point((x % W, y), fill=(214, 250, 140))
    else:  # pássaros
        for k in range(2):
            bx = int((t * W * 1.5 + k * 40) % (W + 20)) - 10
            by = 12 + k * 5 + (1 if (f + k) % 4 < 2 else 0)
            d.point((bx, by), fill=(60, 72, 66)); d.point((bx - 1, by - 1), fill=(60, 72, 66)); d.point((bx + 1, by - 1), fill=(60, 72, 66))
    return im.resize((W * S, H * S), Image.NEAREST)

for name, P, night in (("assets/header.gif", DAY, False), ("assets/footer.gif", NIGHT, True)):
    frames = [scene(P, night, f).convert("P", palette=Image.ADAPTIVE, colors=64) for f in range(FRAMES)]
    frames[0].save(name, save_all=True, append_images=frames[1:], duration=120, loop=0, optimize=True, disposal=1)
    frames[6].convert("RGB").save(name.replace(".gif", "_preview.png"))
    print(name)
