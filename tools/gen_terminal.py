"""Terminal animado (SVG) do perfil: digita, apaga e reescreve as frases.
Roda: python tools/gen_terminal.py  -> assets/terminal.svg
Só CSS dentro do SVG (o GitHub anima em <img>). Sem fontes nem serviços externos."""

P = 18.0          # duração do loop (s)
CW = 9.0          # largura de cada caractere (forçada com textLength)
FS = 15           # tamanho da fonte
LH = 30           # altura da linha
X0, Y0 = 28, 62   # início do texto
TYPE, DEL = 0.055, 0.025  # s por caractere digitando / apagando

# (prompt, [frases]) — 1 frase = digita e fica; várias = reescreve em ciclo
LINES = [
    ("whoami", ["vinicius, mobile developer from rio de janeiro"]),
    ("building", ["nurtr, a relationship app for couples",
                  "careclub, for families caring for their parents",
                  "the next app at peak valley studio"]),
    ("stack", ["react native · expo · typescript · firebase · revenuecat"]),
    ("offline", ["training kickboxing",
                 "following the jdm and drifting scene",
                 "listening to way too much heavy metal"]),
    ("ask-me-about", ["indie hacking", "flag theory", "remote react native roles"]),
]

BG, BAR, FG, DIM, ACC = "#17231d", "#22342b", "#ece6d2", "#7f9a88", "#e0b45c"
PROMPT_COL = ["#e0b45c", "#9cc48a", "#8fc1c8", "#d9c49a", "#b5d68a"]

W = 820
H = Y0 + LH * len(LINES) + 8
css, body = [], []
kid = 0

def pct(t):
    return f"{max(0.0, min(100.0, t / P * 100)):.3f}%"

def keyframes(name, segs, prop):
    """segs: lista de (t, valor, passos_ate_o_proximo)."""
    out = [f"@keyframes {name}{{"]
    for t, v, steps in segs:
        tf = f"animation-timing-function:steps({steps},end);" if steps else ""
        out.append(f"{pct(t)}{{{prop}:{v};{tf}}}")
    out.append("}")
    return "".join(out)

for i, (prompt, phrases) in enumerate(LINES):
    y = Y0 + i * LH
    px = X0 + (len(prompt) + 3) * CW  # depois de "$ prompt "
    body.append(f'<text x="{X0}" y="{y}" fill="{DIM}">$</text>'
                f'<text x="{X0 + 2 * CW}" y="{y}" fill="{PROMPT_COL[i]}" textLength="{len(prompt) * CW}">{prompt}</text>')
    start = 0.4 + i * 0.5
    slot = (P - start) / len(phrases)
    cur = [(0, f"translateX(0px)", 0)]
    for j, ph in enumerate(phrases):
        t0 = start + j * slot
        n = len(ph)
        tw = n * TYPE
        cyc = len(phrases) > 1
        t_del = t0 + slot - n * DEL - 0.3 if cyc else P - 0.2
        wfull = n * CW
        segs = [(0, "0px", 0), (t0, "0px", n), (t0 + tw, f"{wfull}px", 0)]
        if cyc:
            segs += [(t_del, f"{wfull}px", n), (t_del + n * DEL, "0px", 0)]
        segs.append((P, "0px" if cyc else f"{wfull}px", 0))
        name = f"w{kid}"; kid += 1
        css.append(keyframes(name, segs, "width"))
        css.append(f"#c{name} rect{{animation:{name} {P}s infinite;}}")
        body.append(f'<clipPath id="c{name}"><rect x="{px}" y="{y - FS}" height="{LH}" width="0"/></clipPath>'
                    f'<text x="{px}" y="{y}" fill="{FG}" textLength="{wfull}" lengthAdjust="spacing" clip-path="url(#c{name})">{ph}</text>')
        cur += [(t0, "translateX(0px)", n), (t0 + tw, f"translateX({wfull}px)", 0)]
        if cyc:
            cur += [(t_del, f"translateX({wfull}px)", n), (t_del + n * DEL, "translateX(0px)", 0)]
    if len(phrases) == 1:
        cur.append((P, f"translateX({len(phrases[0]) * CW}px)", 0))
    name = f"k{i}"
    css.append(keyframes(name, cur, "transform"))
    css.append(f".{name}{{animation:{name} {P}s infinite, blink 1s steps(1) infinite;}}")
    body.append(f'<rect class="{name}" x="{px + 2}" y="{y - FS + 2}" width="{CW - 1}" height="{FS + 1}" fill="{ACC}"/>')

css.append("@keyframes blink{0%{opacity:1}50%{opacity:0}}")
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Vinicius Deniz: mobile developer from Rio de Janeiro. Building Nurtr and CareClub at Peak Valley Studio. Stack: React Native, Expo, TypeScript, Firebase, RevenueCat. Outside of code: kickboxing, JDM and drifting, heavy metal. Ask me about indie hacking, flag theory and remote React Native roles.">
<style>text{{font-family:"Courier New",Courier,monospace;font-size:{FS}px;font-weight:bold;white-space:pre}}{"".join(css)}</style>
<rect width="{W}" height="{H}" fill="{BG}" shape-rendering="crispEdges"/>
<rect width="{W}" height="28" fill="{BAR}" shape-rendering="crispEdges"/>
<rect x="14" y="10" width="8" height="8" fill="#c96a5a"/><rect x="30" y="10" width="8" height="8" fill="#e0b45c"/><rect x="46" y="10" width="8" height="8" fill="#9cc48a"/>
<text x="{W / 2}" y="19" fill="{DIM}" text-anchor="middle" style="font-size:12px">vinicius@peak-valley: ~</text>
{"".join(body)}
</svg>'''
open("assets/terminal.svg", "w", encoding="utf-8").write(svg)
print("assets/terminal.svg", len(svg), "bytes")
