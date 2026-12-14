"""Animated dev panel for a GitHub README (SVG + CSS only): contributions, languages and current projects.
Data comes live from the GitHub GraphQL API; texts come from the "panel" section of the config.

Usage:  python3 tools/panel.py [config.json] [output prefix]     (defaults: config.json  assets/panel)
Token:  GH_TOKEN or GITHUB_TOKEN in the environment, or a logged-in `gh` CLI.
        Use a token of your own account to count private repositories."""
import sys, os, json, subprocess, collections, datetime as dt, urllib.request

cfg_path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
out = sys.argv[2] if len(sys.argv) > 2 else "assets/panel"
cfg = json.load(open(cfg_path, encoding="utf-8"))
C = cfg["panel"]
L = C["labels"]
LOGIN = C["login"]


def gql(q):
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if tok:
        req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": q}).encode(),
                                     headers={"Authorization": f"bearer {tok}", "User-Agent": "ascii-universe-panel"})
        res = json.load(urllib.request.urlopen(req))
    else:
        res = json.loads(subprocess.check_output(["gh", "api", "graphql", "-f", f"query={q}"]))
    if res.get("errors"): raise SystemExit(res["errors"])
    return res["data"]


today = dt.date.today()
start = today - dt.timedelta(days=364)
u = gql(f'{{ user(login:"{LOGIN}") {{ contributionsCollection(from:"{start}T00:00:00Z", to:"{today}T23:59:59Z") {{ contributionCalendar {{ totalContributions weeks {{ contributionDays {{ date contributionCount }} }} }} }} }} }}')["user"]
cal = u["contributionsCollection"]["contributionCalendar"]
days = [d for w in cal["weeks"] for d in w["contributionDays"]]
total = cal["totalContributions"]
streak = best_streak = 0
for d in days:
    streak = streak + 1 if d["contributionCount"] else 0
    best_streak = max(best_streak, streak)
months = collections.OrderedDict()
for d in days: months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["contributionCount"]
months = list(months.items())[-12:]
best_m = max(months, key=lambda m: m[1])

# languages = in how many repositories each one is at least 5% of the code
langs, nrepos = collections.Counter(), 0
merge = C.get("merge_languages", {"HTML": "HTML/CSS", "CSS": "HTML/CSS"})
ignore = set(C.get("ignore_languages", ["Shell", "Makefile", "Dockerfile", "PowerShell", "Batchfile", "Jupyter Notebook", "Mako", "NSIS", "Handlebars", "PLpgSQL"]))
def count(nodes):
    global nrepos
    for n in nodes:
        if n["isFork"]: continue
        nrepos += 1
        edges = n["languages"]["edges"]; tot = sum(e["size"] for e in edges) or 1; seen = set()
        for e in edges:
            nm = merge.get(e["node"]["name"], e["node"]["name"])
            if nm in ignore or nm in seen or e["size"] / tot < 0.05: continue
            langs[nm] += 1; seen.add(nm)
REPOS = "repositories(first:100{extra}) {{ nodes {{ isFork languages(first:10){{edges{{size node{{name}}}}}} }} }}"
count(gql(f'{{ user(login:"{LOGIN}") {{ {REPOS.format(extra=", ownerAffiliations:[OWNER]")} }} }}')["user"]["repositories"]["nodes"])
for o in C.get("orgs", []):
    count(gql(f'{{ organization(login:"{o}") {{ {REPOS.format(extra="")} }} }}')["organization"]["repositories"]["nodes"])
top = langs.most_common(6)

# ------------------------------------------------------------------ drawing
W, H = 960, 640
MES = L["months"]
css, body = [], []
_n = [0]
def nid():
    _n[0] += 1
    return f"p{_n[0]}"
def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def text(x, y, s, cls="fg", size=13, anchor="start", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" font-size="{size}" text-anchor="{anchor}"{w}>{esc(s)}</text>'
def appear(inner, delay, dur=0.5, rise=6):
    i = nid()
    css.append(f"@keyframes {i}{{from{{opacity:0;transform:translateY({rise}px)}}to{{opacity:1;transform:none}}}}"
               f".{i}{{opacity:0;animation:{i} {dur}s ease-out {delay:.2f}s forwards}}")
    return f'<g class="{i}">{inner}</g>'
def card(x, y, w, h, title, delay):
    return appear(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="card"/>' + text(x + 14, y + 22, title, "dim", 12), delay, rise=0)
def fmt(n): return f"{n:,}".replace(",", L.get("thousands", ","))
def counter(x, y, n, delay, size=30, cls="fg"):
    """a number that counts up from 0 and stays on the final value"""
    steps, dur, g = 16, 1.4, []
    for k in range(steps + 1):
        v = round(n * (1 - (1 - k / steps) ** 3)); i = nid()
        t0, t1 = delay + dur * k / steps, delay + dur * (k + 1) / steps
        fill = "1" if k < steps else "1 forwards"
        d = f"{t1 - t0:.3f}s" if k < steps else ".01s"
        css.append(f"@keyframes {i}{{0%,100%{{visibility:visible}}}}.{i}{{visibility:hidden;animation:{i} {d} step-end {t0:.3f}s {fill}}}")
        g.append(f'<g class="{i}">{text(x, y, fmt(v), cls, size, weight="600")}</g>')
    return "".join(g)

body.append(appear(text(24, 34, L["title"], "fg", 15, weight="600")
                   + text(W - 24, 34, f'{L["source"]} · {today.strftime(L.get("date_format", "%Y-%m-%d"))}', "dim", 12, "end"), 0.1))

mlab = f'{MES[int(best_m[0][5:]) - 1]}/{best_m[0][2:4]}'
tiles = [(total, L["contributions"]), (nrepos, L["repositories"]), (best_streak, L["streak"]), (best_m[1], L["best_month"].format(month=mlab))]
tw = (W - 48 - 3 * 14) / 4
for k, (n, lab) in enumerate(tiles):
    x = 24 + k * (tw + 14); d = 0.2 + k * 0.12
    body.append(appear(f'<rect x="{x:.1f}" y="52" width="{tw:.1f}" height="86" rx="10" class="card"/>', d, rise=0))
    body.append(counter(x + 16, 96, n, d + 0.2, cls="acc" if k == 0 else "fg"))
    body.append(appear(text(x + 16, 122, lab, "dim", 12), d + 0.3))

cx0, cy0, cw_, ch_ = 24, 154, 560, 250
body.append(card(cx0, cy0, cw_, ch_, L["per_month"], 0.7))
mx = max(v for _, v in months) or 1
bw = (cw_ - 40) / len(months); base = cy0 + ch_ - 34
for k, (m, v) in enumerate(months):
    hgt = max(2, (ch_ - 88) * v / mx); x = cx0 + 20 + k * bw + 5; i = nid(); d = 1.0 + k * 0.07
    css.append(f"@keyframes {i}{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}"
               f".{i}{{transform:scaleY(0);transform-box:fill-box;transform-origin:50% 100%;animation:{i} .8s cubic-bezier(.2,.8,.2,1) {d:.2f}s forwards}}")
    body.append(f'<rect class="{i} {"bar acc-f" if m == best_m[0] else "bar"}" x="{x:.1f}" y="{base - hgt:.1f}" width="{bw - 10:.1f}" height="{hgt:.1f}" rx="3"/>')
    body.append(appear(text(x + (bw - 10) / 2, base + 18, MES[int(m[5:]) - 1], "dim", 11, "middle"), d))
    if v and (m == best_m[0] or k == len(months) - 1):
        body.append(appear(text(x + (bw - 10) / 2, base - hgt - 7, fmt(v), "acc" if m == best_m[0] else "dim", 11, "middle"), d + 0.7))

sx0, sw_ = 24 + cw_ + 14, W - 48 - cw_ - 14
body.append(card(sx0, cy0, sw_, ch_, L["languages"], 0.8))
for k, (nm, cnt) in enumerate(top):
    y = cy0 + 50 + k * 32; d = 1.2 + k * 0.1; full = sw_ - 32; i = nid()
    css.append(f"@keyframes {i}{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}"
               f".{i}{{transform:scaleX(0);transform-box:fill-box;transform-origin:0 50%;animation:{i} 1s cubic-bezier(.2,.8,.2,1) {d:.2f}s forwards}}")
    body.append(appear(text(sx0 + 16, y, nm, "fg", 12) + text(sx0 + sw_ - 16, y, L["projects_count"].format(n=cnt), "dim", 12, "end"), d))
    body.append(appear(f'<rect x="{sx0 + 16}" y="{y + 7}" width="{full:.1f}" height="6" rx="3" class="track"/>', d, rise=0))
    body.append(f'<rect class="{i} {"acc-f" if k == 0 else "bar"}" x="{sx0 + 16}" y="{y + 7}" width="{max(4, full * cnt / top[0][1]):.1f}" height="6" rx="3"/>')

projects = C.get("projects", [])[:4]
py0 = cy0 + ch_ + 14
if projects:
    body.append(appear(text(24, py0 + 22, L["now"], "dim", 12), 1.9))
pw = (W - 48 - 3 * 14) / 4
for k, p in enumerate(projects):
    x = 24 + k * (pw + 14); y = py0 + 34; d = 2.0 + k * 0.15; i = nid()
    css.append(f"@keyframes {i}{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}.{i}{{animation:{i} 2s ease-in-out {k * .4:.1f}s infinite}}")
    lines, cur = [], ""
    for w in p["description"].split():
        if len(cur) + len(w) + 1 > 26: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur)
    inner = (f'<rect x="{x:.1f}" y="{y}" width="{pw:.1f}" height="150" rx="10" class="card"/>'
             f'<circle cx="{x + 20:.1f}" cy="{y + 24}" r="4" class="acc-f {i}"/>' + text(x + 32, y + 29, p["title"], "fg", 15, weight="600")
             + "".join(text(x + 16, y + 56 + j * 17, ln, "dim", 12) for j, ln in enumerate(lines[:3])))
    tx, ty = x + 16, y + 104
    for t in p.get("tags", []):
        tw2 = len(t) * 6.6 + 14
        if tx + tw2 > x + pw - 12: tx, ty = x + 16, ty + 25
        inner += f'<rect x="{tx:.1f}" y="{ty - 13}" width="{tw2:.1f}" height="19" rx="9.5" class="tag"/>' + text(tx + tw2 / 2, ty + 0.5, t, "acc", 11, "middle")
        tx += tw2 + 6
    body.append(appear(inner, d))
Hh = H if projects else py0 + 6


def svg(c):
    style = (f"text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}"
             f".fg{{fill:{c['fg']}}}.dim{{fill:{c['dim']}}}.acc{{fill:{c['acc']}}}.bar{{fill:{c['dim']};opacity:.55}}.acc-f{{fill:{c['acc']};opacity:1}}"
             f".card{{fill:{c['card']};stroke:{c['line']}}}.track{{fill:{c['track']}}}.tag{{fill:none;stroke:{c['acc']};opacity:.5}}" + "".join(css))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}">'
            f'<style>{style}</style><rect width="100%" height="100%" rx="14" fill="{c["bg"]}"/>{"".join(body)}</svg>')


themes = {"dark": dict(fg="#e6edf3", dim="#8b949e", acc="#58a6ff", bg="#0d1117", card="#161b22", line="#30363d", track="#21262d"),
          "light": dict(fg="#1f2328", dim="#656d76", acc="#0969da", bg="#ffffff", card="#f6f8fa", line="#d0d7de", track="#eaeef2")}
for k, v in cfg.get("theme", {}).items(): themes[k].update({kk: vv for kk, vv in v.items() if kk in themes[k]})
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
for k, v in themes.items():
    open(f"{out}-{k}.svg", "w", encoding="utf-8").write(svg(v))
print(f"{out}-dark.svg / -light.svg · {total} contributions · {nrepos} repos · streak {best_streak} · top {top}")
