"""ASCII Universe: tells your dev story as the creation of a universe, in one looping SVG (CSS only).
It runs inside a GitHub README: no JavaScript, no video, no external files.

Usage:  python3 tools/universe.py [config.json] [output prefix]
        (defaults: config.json  assets/universe)
Output: <prefix>-dark.svg and <prefix>-light.svg

Every scene, caption and label comes from the config file (see config.json).
The final scene uses your character (frames + masks made by tools/character.py) when it exists."""
import sys, os, json, math, random, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

cfg_path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
out = sys.argv[2] if len(sys.argv) > 2 else "assets/universe"
cfg = json.load(open(cfg_path, encoding="utf-8"))
U = cfg["universe"]
random.seed(11); rng = np.random.default_rng(11)

W, H = 960, 540
CW, FS = 9.6, 16  # caption character width and font size

css = []
_n = [0]
T = 1.0  # loop length, set after the timeline is known


def nid():
    _n[0] += 1
    return f"e{_n[0]}"
def P(t): return f"{max(0.0, min(100.0, 100 * t / T)):.3f}%"
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, cls="", size=FS, cw=None, anchor_center=False):
    cw = cw or size * 0.6
    if anchor_center: x = x - len(s) * cw / 2
    return (f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" style="font-size:{size}px" '
            f'textLength="{len(s) * cw:.1f}" lengthAdjust="spacingAndGlyphs">{esc(s)}</text>')


# Animations are written lazily (lambdas) because percentages depend on T, known only at the end.
def window(inner, a, b, fade=0.45, rise=0):
    """show inner between a and b seconds, with a fade (and an optional rise)"""
    i = nid(); f = min(fade, (b - a) / 3)
    tr = lambda v: f"transform:translateY({v}px);" if rise else ""
    css.append(lambda: f"@keyframes {i}{{0%,{P(a)}{{opacity:0;{tr(rise)}}}{P(a + f)}{{opacity:1;{tr(0)}}}{P(b - f)}{{opacity:1;{tr(0)}}}{P(b)},100%{{opacity:0;{tr(0)}}}}}"
                       f".{i}{{opacity:0;animation:{i} {T}s linear infinite}}")
    return f'<g class="{i}">{inner}</g>'


def flip(frames, a, b, dt):
    """frames (list of markup) swapped every dt seconds, looping between a and b"""
    n = len(frames); res = []
    for k, fr in enumerate(frames):
        i = nid()
        def kf(i=i, k=k):
            pts = ["0%{visibility:hidden}"]; t = a + k * dt
            while t < b - 1e-6:
                pts.append(f"{P(t)}{{visibility:visible}}"); pts.append(f"{P(min(t + dt, b))}{{visibility:hidden}}")
                t += n * dt
            return f"@keyframes {i}{{{''.join(pts)}}}.{i}{{visibility:hidden;animation:{i} {T}s step-end infinite}}"
        css.append(kf)
        res.append(f'<g class="{i}">{fr}</g>')
    return "".join(res)


def move(inner, a, b, x0, y0, x1, y1, fade=0.3, ease="linear"):
    i = nid()
    css.append(lambda: f"@keyframes {i}{{0%,{P(a)}{{opacity:0;transform:translate({x0}px,{y0}px)}}{P(a + fade)}{{opacity:1}}"
                       f"{P(b - fade)}{{opacity:1}}{P(b)}{{opacity:0;transform:translate({x1}px,{y1}px)}}100%{{opacity:0;transform:translate({x1}px,{y1}px)}}}}"
                       f".{i}{{opacity:0;animation:{i} {T}s {ease} infinite}}")
    return f'<g class="{i}">{inner}</g>'


def caption(lines, accent, a, b, y0=458):
    """lines that appear word by word, centered at the bottom; words containing an accent term turn blue"""
    g, t = [], a
    for li, line in enumerate(lines):
        x = (W - len(line) * CW) / 2
        for w in line.split(" "):
            cls = "acc" if any(k in w for k in accent) else "fg"
            g.append(window(text(x, y0 + li * 30, w, cls, cw=CW), t, b, fade=0.35, rise=5))
            x += (len(w) + 1) * CW; t += 0.16
        t += 0.25
    return "".join(g)


def grid(rows, x0, y0, size=12, cls="fg"):
    cw, ch = size * 0.6, size * 1.15
    return "".join(text(x0, y0 + r * ch, row.rstrip(), cls, size=size, cw=cw) for r, row in enumerate(rows) if row.strip())


def bold_font(size):
    for p in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "DejaVuSans-Bold.ttf"]:
        try: return ImageFont.truetype(p, size)
        except OSError: pass
    return ImageFont.load_default(size=size)


def cap(sc, a, b, **kw):
    return caption(sc.get("caption", []), sc.get("highlight", []), a, b, **kw)


cx, cy = W / 2, 230

# ------------------------------------------------------------------ scenes
# each scene receives (config, start, end) and returns markup; times are absolute seconds

def s_genesis(sc, a, b):
    S = [flip([text(cx, cy, "_", "fg", size=18, anchor_center=True), ""], a + 0.2, a + 3.4, 0.45),
         caption(sc.get("caption", []), sc.get("highlight", []), a + 0.6, b - 0.4),
         flip([text(cx, cy, c, "acc", size=s, anchor_center=True) for c, s in [(".", 16), ("·", 18), ("o", 18), ("O", 22), ("@", 26), ("@", 30)]], a + 3.4, a + 4.6, 0.2)]
    for k in range(80):
        ang = rng.random() * 2 * math.pi; r = 120 + rng.random() * 360
        ch = random.choice("*+.·oO@#%&=~:"); i = nid()
        dx, dy = math.cos(ang) * r, math.sin(ang) * r * 0.6
        css.append(lambda i=i, dx=dx, dy=dy: f"@keyframes {i}{{0%,{P(a + 4.6)}{{opacity:0;transform:translate(0,0)}}{P(a + 4.65)}{{opacity:1}}{P(a + 6.2)}{{opacity:0;transform:translate({dx:.0f}px,{dy:.0f}px)}}100%{{opacity:0}}}}"
                                             f".{i}{{opacity:0;animation:{i} {T}s cubic-bezier(.1,.7,.3,1) infinite}}")
        S.append(f'<g class="{i}">{text(cx, cy, ch, "acc" if k % 3 == 0 else "fg", size=14, anchor_center=True)}</g>')
    return "".join(S)


def s_browser(sc, a, b):
    url, h1, body = sc.get("url", "https://my-first-site"), sc.get("heading", "Hello, world!"), sc.get("body", "my first website")
    inner = ["<html>", "  <body>", f"    <h1>{h1}</h1>", '    <p style="color: #58a6ff">', f"      {body}", "    </p>", "  </body>", "</html>"]
    wdt = max(42, max(len(l) for l in inner) + 6, len(url) + 14)
    line = "+" + "-" * wdt + "+"
    rows = [line, "|  o o o      " + url.ljust(wdt - 13) + "|", line] + ["|  " + l.ljust(wdt - 2) + "|" for l in inner] + [line]
    bx, by = (W - len(rows[0]) * 7.2) / 2, 95
    S = [window(text(bx, by + r * 16, row, "acc" if r == 5 else "fg", size=12, cw=7.2), a + 0.3 + r * 0.22, b - 0.4, fade=0.25) for r, row in enumerate(rows)]
    S.append(flip([text(bx + (len(body) + 9) * 7.2, by + 7 * 16, "_", "acc", size=12, cw=7.2), ""], a + 3.0, b - 0.6, 0.4))
    S.append(cap(sc, a + 0.6, b - 0.2))
    return "".join(S)


def s_planet(sc, a, b):
    im = Image.new("L", (64, 32), 0)
    ImageDraw.Draw(im).text((32, 16), sc.get("letter", "W")[:2], font=bold_font(30), fill=255, anchor="mm")
    M = np.asarray(im) > 128
    ramp, R = " .:-=+*#%@", 10
    lt = sc.get("letter", "W")[0]
    def planet(phase):
        rows = []
        for yy in range(-R, R + 1):
            row = ""
            for xx in range(-2 * R, 2 * R + 1):
                x, y = xx / (2 * R), yy / R; d2 = x * x + y * y
                if d2 > 1: row += " "; continue
                z = math.sqrt(1 - d2); light = max(0.08, -0.5 * x - 0.4 * y + 0.75 * z)
                lon = (math.atan2(x, z) + phase) / (2 * math.pi) % 1
                u, v = int(lon * M.shape[1] * 2) % M.shape[1], min(M.shape[0] - 1, int((y + 1) / 2 * M.shape[0]))
                if M[v, u] and z > 0.15: row += lt.upper() if light > 0.45 else lt.lower()
                else: row += ramp[min(len(ramp) - 1, int(light * (len(ramp) - 1)))]
            rows.append(row)
        return rows
    pl = [grid(planet(k * 2 * math.pi / 24), (W - 41 * 7.2) / 2, 88, size=12) for k in range(24)]
    return window(flip(pl, a, b, 0.12), a, b, fade=0.5) + cap(sc, a + 0.4, b)


def s_bigtext(sc, a, b):
    cols, rows = 46, 14
    im = Image.new("L", (cols * 6, rows * 12), 0)
    ImageDraw.Draw(im).text((im.width // 2, im.height // 2), sc.get("text", "JS"), font=bold_font(rows * 11), fill=255, anchor="mm")
    g = np.asarray(im.resize((cols, rows), Image.LANCZOS)) / 255
    art = ["".join("#" if v > 0.6 else ("+" if v > 0.3 else " ") for v in r) for r in g]
    jx, jy = (W - cols * 7.2) / 2, 120
    sparks = ["".join(text(jx + rng.random() * cols * 7.2, jy - 20 + rng.random() * 220, random.choice("*+'`.·"), "acc", size=12) for _ in range(18)) for _ in range(8)]
    return window(grid(art, jx, jy, size=12) + flip(sparks, a, b, 0.15), a, b, fade=0.5) + cap(sc, a + 0.3, b)


def s_rocket(sc, a, b):
    rocket = ["      /\\      ", "     /  \\     ", "    | <> |    ", "    |    |    ", "   /|    |\\   ", "  /_|____|_\\  "]
    flame = [["     '||'     ", "      ''      "], ["     \"||\"     ", "      ``      "]]
    rk = grid(rocket, 0, 0, size=18)
    fl = flip([grid(f, 0, 6 * 20.7, size=18, cls="acc") for f in flame], a, b, 0.12)
    return move(f'<g transform="rotate(55 75 60)">{rk}{fl}</g>', a, b, -160, 330, 1000, -80, fade=0.4) + cap(sc, a + 0.4, b)


def s_float(sc, a, b):
    syms = sc.get("symbols", ["</>", "{ }", "[ ]", ";", "=>", "( )", "#", "&&", "::", "fn", "let", "<div>"])
    S = []
    for k in range(22):
        x = 60 + rng.random() * (W - 120); y0 = 430 + rng.random() * 40; t0 = a + 0.2 + rng.random() * 1.8
        S.append(move(text(x, 0, random.choice(syms), "acc" if k % 4 == 0 else "fg", size=12 + int(rng.random() * 8)),
                      t0, b, 0, y0, rng.normal(0, 25), y0 - 260 - rng.random() * 160, fade=0.6, ease="ease-out"))
    return "".join(S) + cap(sc, a + 0.5, b)


def s_gitlog(sc, a, b):
    commits = sc.get("commits", [])
    gx, gy = 250, 92; S = []
    for r, (graph, msg) in enumerate(commits):
        h = hashlib.md5(msg.encode()).hexdigest()[:7] if msg else ""
        row = text(gx, gy + r * 21, graph, "acc", size=15, cw=9)
        if msg: row += text(gx + 40, gy + r * 21, h, "dim", size=15, cw=9) + text(gx + 112, gy + r * 21, msg, "fg", size=15, cw=9)
        S.append(window(row, a + 0.3 + r * 0.32, b, fade=0.2))
    return "".join(S) + cap(sc, a + 0.5, b)


def s_ship(sc, a, b):
    def boxes(labels, indent):
        top = " " * indent + " ".join("+--------+" for _ in labels)
        mid = " " * indent + " ".join("|" + l[:8].center(8) + "|" for l in labels)
        return [top, mid, top]
    up, low = sc.get("top", []), sc.get("bottom", [])
    rows = boxes(up, 12) + boxes(low, 4)
    width = max(len(r) for r in rows) + 4
    deck = "  __" + "_" * (width - 4)
    hull = "  \\" + " ".join(sc.get("hull", "DOCKER")).center(width - 4) + "/"
    keel = "   \\" + "_" * (width - 6) + "/"
    rows += [deck, hull, keel]
    acc_rows = {1, 4, 7}
    shipg = "".join(text(0, r * 17, row, "acc" if r in acc_rows else "fg", size=14, cw=8.4) for r, row in enumerate(rows))
    waves = []
    for k in range(4):
        line = ("~~ ~~~ ~~  ~~~~ ~ ~~~ " * 8)[k * 3:k * 3 + 110]
        waves.append(text(10, 335, line, "dim", size=14, cw=8.6) + text(10, 352, line[5:] + line[:5], "dim", size=14, cw=8.6))
    return (move(shipg, a + 0.2, b, 980, 170, 120, 170, fade=0.5, ease="cubic-bezier(.2,.6,.4,1)")
            + window(flip(waves, a + 0.2, b, 0.25), a + 0.2, b, fade=0.5) + cap(sc, a + 0.5, b))


def s_galaxy(sc, a, b):
    gcx, gcy, SQ = W / 2, 222, 0.42
    names = sc.get("rings", [])
    radii = [92 + k * (300 / max(1, len(names) - 1)) for k in range(len(names))]
    periods = [26 + k * 46 / max(1, len(names) - 1) for k in range(len(names))]
    accent = set(sc.get("accent", []))
    inv = 1 / SQ; gal, rcls = [], []
    for R, per, ring in zip(radii, periods, names):
        sp, cr = nid(), nid()
        css.append(lambda sp=sp, cr=cr, per=per: f"@keyframes {sp}{{from{{transform:rotate(0deg)}}to{{transform:rotate(360deg)}}}}.{sp}{{animation:{sp} {per:.0f}s linear infinite}}"
                                                 f"@keyframes {cr}{{from{{transform:rotate(0deg) scale(1,{inv:.4f})}}to{{transform:rotate(-360deg) scale(1,{inv:.4f})}}}}.{cr}{{animation:{cr} {per:.0f}s linear infinite}}")
        items, off = [], rng.random() * 360
        for k, nm in enumerate(ring):
            ang = math.radians(off + k * 360 / len(ring))
            items.append(f'<g transform="translate({R * math.cos(ang):.1f},{R * math.sin(ang):.1f})"><g class="{cr}">'
                         f'{text(0, 4, nm, "acc" if nm in accent else "fg", size=13, cw=7.8, anchor_center=True)}</g></g>')
        gal.append((sp, items)); rcls.append(cr)
    for arm in range(2):
        for k in range(190):
            r = 34 + (rng.random() ** 0.8) * 390
            th = arm * math.pi + math.log(r / 34) * 2.1 + rng.normal(0, 0.22)
            ri = int(np.argmin([abs(r - R) for R in radii]))
            ch = random.choice("....··::*+") if r < 300 else random.choice("...··:")
            gal[ri][1].append(f'<g transform="translate({r * math.cos(th):.1f},{r * math.sin(th):.1f})"><g class="{rcls[ri]}">'
                              f'{text(0, 3, ch, "dim" if rng.random() < .75 else "acc", size=10, cw=6)}</g></g>')
    orbits = "".join(f'<ellipse cx="0" cy="0" rx="{R:.0f}" ry="{R * SQ:.1f}" class="orb"/>' for R in radii)
    core = "".join(text(rng.normal(0, 22), rng.normal(0, 8) + 4, random.choice("@@#%*+:"), "acc" if k % 2 else "fg", size=13, cw=7.8, anchor_center=True) for k in range(70))
    rings = "".join(f'<g class="{sp}">{"".join(items)}</g>' for sp, items in gal)
    galaxy = f'<g transform="translate({gcx},{gcy})">{orbits}{core}<g transform="scale(1,{SQ})">{rings}</g></g>'
    zi = nid()
    css.append(lambda: f"@keyframes {zi}{{0%,{P(a)}{{transform:translate({gcx}px,{gcy}px) scale(.15) translate(-{gcx}px,-{gcy}px)}}"
                       f"{P(a + 2.2)},100%{{transform:translate({gcx}px,{gcy}px) scale(1) translate(-{gcx}px,-{gcy}px)}}}}"
                       f".{zi}{{animation:{zi} {T}s cubic-bezier(.2,.7,.2,1) infinite}}")
    return window(f'<g class="{zi}">{galaxy}</g>', a, b, fade=0.8) + cap(sc, a + 1.2, b, y0=478)


# ------------------------------------------------------------------ final scene: your character
def load_character(folder):
    fdir, mdir = os.path.join(folder, "frames"), os.path.join(folder, "masks")
    if not (os.path.isdir(fdir) and os.path.isdir(mdir)): return None
    names = sorted(f for f in os.listdir(fdir) if f.endswith(".png") and os.path.exists(os.path.join(mdir, f)))
    if not names: return None
    COLS = 96
    def load(n):
        g = Image.open(os.path.join(fdir, n)).convert("L").filter(ImageFilter.UnsharpMask(radius=3, percent=160, threshold=2))
        m = np.asarray(Image.open(os.path.join(mdir, n)).convert("L"), dtype=float) / 255
        return np.asarray(g, dtype=float) / 255, np.clip((m - 0.35) / 0.3, 0, 1)
    sample = [load(names[i]) for i in range(0, len(names), 10)]
    ref = np.sort(np.concatenate([g[m > 0.5] for g, m in sample]))
    fw, fh = Image.open(os.path.join(fdir, names[0])).size
    ROWS = int(fh / fw * COLS * 0.5)
    CR = " .,:;-~=+*cxoe%#&8@"
    def levels(n):
        a0, mask = load(n)
        pct = np.searchsorted(ref, a0) / len(ref)
        blur = np.asarray(Image.fromarray((a0 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)), dtype=float) / 255
        a = np.clip(0.18 + 0.62 * pct + 2.2 * (a0 - blur), 0, 1) * mask * (1 - 0.30 * np.clip((a0 - 0.75) / 0.2, 0, 1))
        a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((COLS, ROWS), Image.LANCZOS), dtype=float) / 255
        return np.clip(a * (len(CR) - 1), 0, len(CR) - 1)
    return dict(lv=[levels(n) for n in names], COLS=COLS, ROWS=ROWS, CR=CR)


def outro_length(sc, ch):
    return (1.2 + len(ch["lv"]) * 0.1 + 0.8 + 22 * 0.075 + 0.35) if ch else sc.get("seconds", 8)


def s_outro(sc, a, b, ch):
    lines, sig = sc.get("lines", []), sc.get("signature", "")
    if not ch:  # no character: the closing lines, centered
        S = [window(text(cx, 210 + k * 34, l, "fg", size=20, cw=12, anchor_center=True), a + 0.4 + k * 0.6, b - 0.4, fade=0.5, rise=6) for k, l in enumerate(lines)]
        if sig: S.append(window(text(cx, 230 + len(lines) * 34, sig, "acc", size=15, anchor_center=True), a + 1.2 + len(lines) * 0.6, b - 0.4, fade=0.5, rise=6))
        return "".join(S)
    lv, COLS, ROWS, CR = ch["lv"], ch["COLS"], ch["ROWS"], ch["CR"]
    FS2, px, py = 8.6, 30, 105
    def frame(l, ov=None):
        return grid(["".join((ov[y][x] if ov and ov[y][x] else CR[int(round(l[y, x]))]) for x in range(COLS)) for y in range(ROWS)], px, py, size=FS2)
    lock = (np.arange(ROWS)[:, None] / ROWS) * 0.6 + rng.random((ROWS, COLS)) * 0.4
    form = []
    for f in range(12):  # stardust falls and locks into the first frame
        t = (f + 1) / 12
        form.append(frame(lv[0], [[(random.choice("*+.·:") if t > lock[y, x] - 0.3 else " ") if (lv[0][y, x] >= 0.5 and t < lock[y, x]) else None for x in range(COLS)] for y in range(ROWS)]))
    t1 = a + 1.2; t2 = t1 + len(lv) * 0.1; t3 = t2 + 0.8
    S = [flip(form, a, t1, 0.1), flip([frame(l) for l in lv], t1, t2, 0.1), flip([frame(lv[0])], t2, t3, 0.8)]
    # exit: the character turns back into stardust that rises and fades, bottom first, face last
    EN, EDT = 22, 0.075
    dis = (1 - np.arange(ROWS)[:, None] / ROWS) * 0.55 + rng.random((ROWS, COLS)) * 0.45
    drift = rng.integers(-1, 2, (ROWS, COLS))
    base = [[CR[int(round(lv[0][y, x]))] for x in range(COLS)] for y in range(ROWS)]
    ex = []
    for f in range(EN):
        t = (f + 1) / EN * 1.25
        g = [[" "] * COLS for _ in range(ROWS)]
        for y in range(ROWS):
            for x in range(COLS):
                c = base[y][x]
                if c == " ": continue
                age = t - dis[y, x]
                if age < 0: g[y][x] = c; continue
                if age > 0.4: continue
                ny, nx = y - int(age * 22), x + drift[y, x] * int(age * 6)
                if 0 <= ny < ROWS and 0 <= nx < COLS:
                    g[ny][nx] = "*" if age < 0.12 else ("+" if age < 0.22 else ("·" if age < 0.32 else "."))
        ex.append(grid(["".join(r) for r in g], px, py, size=FS2))
    S.append(flip(ex, t3, t3 + EN * EDT, EDT))
    fx, end = 580, t3 + 0.3
    for k, l in enumerate(lines):
        S.append(window(text(fx, 250 + k * 30, l, "fg", size=17, cw=10.2), t1 + 0.4 + k * 0.7, end, fade=0.5, rise=6))
    if sig: S.append(window(text(fx, 280 + len(lines) * 30, sig, "acc", size=14), t1 + 1.6 + len(lines) * 0.4, end, fade=0.5, rise=6))
    return "".join(S)


# ------------------------------------------------------------------ timeline
SCENES = dict(genesis=s_genesis, browser=s_browser, planet=s_planet, bigtext=s_bigtext, rocket=s_rocket,
              float=s_float, gitlog=s_gitlog, ship=s_ship, galaxy=s_galaxy)
base_dir = os.path.dirname(os.path.abspath(cfg_path))
ch = load_character(os.path.join(base_dir, U.get("character", "work/character")))
parts, t, stars_end = [], 0.0, None
for sc in U["scenes"]:
    if sc["type"] == "outro":
        stars_end = t
        d = outro_length(sc, ch)
        parts.append(s_outro(sc, t, t + d, ch))
    else:
        d = sc.get("seconds", 6)
        parts.append(SCENES[sc["type"]](sc, t, t + d))
    t += d
T = t
stars = []
for k in range(150):
    x, y = rng.random() * W, rng.random() * 420 + 10
    i = nid(); d = 2 + rng.random() * 4; dl = -rng.random() * d
    css.append(lambda i=i, d=d, dl=dl: f"@keyframes {i}{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}.{i}{{animation:{i} {d:.1f}s ease-in-out {dl:.1f}s infinite}}")
    stars.append(f'<g class="{i}">{text(x, y, random.choice(".··*+"), "dim", size=10)}</g>')
parts.insert(1, window("".join(stars), 4.9, stars_end if stars_end else T - 1, fade=1.2))


def svg(c):
    style = (f"text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}}"
             f".fg{{fill:{c['fg']}}}.dim{{fill:{c['dim']}}}.acc{{fill:{c['acc']}}}"
             f".orb{{fill:none;stroke:{c['dim']};stroke-width:1;stroke-dasharray:2 7;opacity:.35}}" + "".join(f() for f in css))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<style>{style}</style><rect width="100%" height="100%" rx="14" fill="{c["bg"]}"/>{"".join(parts)}</svg>')


themes = {"dark": dict(fg="#c9d1d9", dim="#8b949e", acc="#58a6ff", bg="#0d1117"),
          "light": dict(fg="#24292f", dim="#8c959f", acc="#0969da", bg="#ffffff")}
for k, v in cfg.get("theme", {}).items(): themes[k].update(v)
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
for k, v in themes.items():
    open(f"{out}-{k}.svg", "w", encoding="utf-8").write(svg(v))
print(f"{out}-dark.svg / -light.svg · {os.path.getsize(out + '-dark.svg') // 1024} KB · {T:.1f} s loop · character: {'yes' if ch else 'no'}")
