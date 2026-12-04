"""Live profile builder: run by GitHub Actions every few hours.

    GITHUB_TOKEN=... python tools/live.py --out dist --readme README.md

Writes dist/banner.gif (sky follows the time in Dhaka), dist/world.svg
(contribution calendar as a voxel island), dist/stats.svg (debug-screen
stats) and refreshes the server log between <!--LOG:START/END--> in README.
"""
import argparse
import datetime as dt
import json
import math
import os
import random
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from pixlib import Canvas, save_gif, text_width, svg_text, hexc, shade  # noqa: E402
from sprites import ground_strip, robot_frame, robot_bob, ROBOT_PAL, ROBOT_BASE  # noqa: E402

USER = os.environ.get("PROFILE_USER", "NOXUSTIC")
TZ = dt.timezone(dt.timedelta(hours=6))  # Asia/Dhaka
BIOME = "NARAYANGANJ, BD"


# ================================================================ data
def _req(url, body=None):
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    headers = {"User-Agent": "profile-readme-bot", "Accept": "application/vnd.github+json"}
    if tok:
        headers["Authorization"] = f"bearer {tok}"
    data = json.dumps(body).encode() if body is not None else None
    with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=30) as r:
        return json.load(r)


QUERY = """query($login:String!){ user(login:$login){
  createdAt followers{totalCount}
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, first:100, isFork:false){
    totalCount nodes{ stargazerCount
      languages(first:6, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name color } } } } }
  contributionsCollection{ contributionCalendar{ totalContributions
    weeks{ contributionDays{ date weekday contributionCount contributionLevel } } } } } }"""


def fetch():
    u = _req("https://api.github.com/graphql", {"query": QUERY, "variables": {"login": USER}})
    if "errors" in u:
        raise SystemExit(f"GraphQL error: {u['errors']}")
    u = u["data"]["user"]
    events = _req(f"https://api.github.com/users/{USER}/events/public?per_page=60")
    return u, events


# ================================================================ time / sky
def phase_for(hour):
    if 5 <= hour < 7:
        return "DAWN"
    if 7 <= hour < 17:
        return "DAY"
    if 17 <= hour < 19:
        return "DUSK"
    return "NIGHT"


SKY = {
    "DAY": dict(top=(74, 150, 240), bot=(176, 218, 255), cloud=(250, 251, 255), cloud2=(214, 226, 245),
                sun=(255, 236, 120), sunb=(255, 196, 60), sunpos=(262, 8), hill=(110, 160, 222), hill2=(82, 132, 200)),
    "DAWN": dict(top=(60, 84, 160), bot=(255, 186, 140), cloud=(255, 226, 214), cloud2=(232, 180, 170),
                 sun=(255, 220, 120), sunb=(255, 150, 60), sunpos=(16, 28), hill=(120, 110, 170), hill2=(92, 84, 146)),
    "DUSK": dict(top=(42, 30, 84), bot=(255, 124, 72), cloud=(255, 170, 130), cloud2=(200, 110, 110),
                 sun=(255, 120, 60), sunb=(220, 60, 40), sunpos=(290, 30), hill=(96, 52, 110), hill2=(70, 36, 90)),
    "NIGHT": dict(top=(6, 10, 30), bot=(28, 40, 88), cloud=(56, 66, 104), cloud2=(40, 48, 82),
                  sun=(232, 234, 244), sunb=(170, 176, 200), sunpos=(262, 8), hill=(22, 30, 64), hill2=(14, 20, 46)),
}


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ================================================================ banner
CHROME = [(244, 253, 255), (222, 247, 255), (184, 236, 255), (124, 214, 245),
          (64, 180, 226), (34, 142, 200), (22, 108, 168)]
DRONE = ["pp...pp", ".k...k.", ".kkkkk.", "..kck..", "...k..."]


def build_banner(path, now):
    W, H, N = 320, 100, 40
    ph = phase_for(now.hour)
    s = SKY[ph]
    rng = random.Random(42)
    base = Canvas(W, H)
    bands = 10
    for y in range(76):
        base.rect(0, y, W, 1, lerp(s["top"], s["bot"], min(bands - 1, y * bands // 76) / (bands - 1)))
    stars = [(rng.randrange(W), rng.randrange(60), rng.random()) for _ in range(46)]
    # sun / moon
    sx, sy = s["sunpos"]
    base.rect(sx, sy, 16, 16, s["sunb"])
    base.rect(sx + 2, sy + 2, 12, 12, s["sun"])
    if ph == "NIGHT":
        for cx, cy in ((5, 5), (9, 9), (10, 4)):
            base.rect(sx + cx, sy + cy, 2, 2, s["sunb"])
    # blocky hills (two layers, static)
    for layer, col, step, lo, hi in ((0, s["hill"], 8, 52, 64), (1, s["hill2"], 6, 60, 72)):
        lr = random.Random(10 + layer)
        h = lr.randrange(lo, hi)
        for x in range(0, W, step):
            h = max(lo, min(hi, h + lr.choice((-4, -2, 0, 2, 4))))
            base.rect(x, h, step, 76 - h, col)
    # clouds tile (period 80)
    cloud = Canvas(80, 40, (255, 0, 255))
    for cx, cy, cw in ((6, 6, 26), (46, 22, 20)):
        cloud.rect(cx, cy, cw, 6, s["cloud"])
        cloud.rect(cx + 4, cy - 3, cw - 10, 3, s["cloud"])
        cloud.rect(cx, cy + 6, cw, 2, s["cloud2"])
    ground = [ground_strip(160, 3, seed=7, lit=True), ground_strip(160, 3, seed=7, lit=False)]
    title = "NOXUSTIC"
    sub = "ROBOTICS ENGINEER · CTO @ BOT ENGINEERS"
    splash = "BUILDS ROBOTS FOR FUN!"
    clock = f"DHAKA {now:%H:%M} · {ph}"
    frames = []
    for f in range(N):
        c = base.copy()
        if ph in ("NIGHT", "DUSK"):
            for i, (x, y, t) in enumerate(stars):
                if ph == "DUSK" and y > 25:
                    continue
                on = (f // 5 + i) % 7 != 0
                c.put(x, y, (255, 255, 230) if on and t > .3 else (120, 130, 170))
        off = (f * 2) % 80
        for k in range(-1, W // 80 + 1):
            c.blit(cloud, k * 80 - off, 4, key=(255, 0, 255))
        goff = (f * 4) % 160
        g = ground[0 if (f // 4) % 2 == 0 else 1]
        for k in range(0, W // 160 + 2):
            c.blit(g, k * 160 - goff, 76)
        # title with outline + shadow + chrome gradient
        tx, ty = (W - text_width(title, 4)) // 2 - 1, 17
        for k, col in ((4, (6, 16, 30)), (3, (14, 44, 70)), (2, (14, 44, 70)), (1, (20, 70, 110))):
            c.text(tx + k, ty + k, title, col, 4)
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                if ox or oy:
                    c.text(tx + ox, ty + oy, title, (6, 16, 30), 4)
        c.text(tx, ty, title, None, 4, grad=CHROME)
        sw = text_width(sub)
        c.text((W - sw) // 2, 52, sub, (255, 255, 255), shadow=(20, 24, 40))
        bob = round(math.sin(f / N * 2 * math.pi * 2))
        c.text((W - text_width(splash)) // 2 + 20, 63 + bob, splash, (255, 214, 0), shadow=(90, 60, 0))
        # live clock badge
        cw = text_width("LIVE " + clock) + 16
        c.rect(3, 3, cw, 11, (10, 14, 26))
        c.rect(5, 5, 5, 7, (255, 60, 60) if f % 10 < 6 else (120, 20, 20))
        c.text(12, 5, "LIVE", (255, 255, 255))
        c.text(12 + text_width("LIVE ") + 1, 5, clock, (0, 229, 255))
        # robot + drone
        c.sprite(36, 59 + robot_bob(f), robot_frame(f, blink=f % 20 == 0), ROBOT_PAL)
        drone = [r.replace("p", "w" if f % 2 else "p") for r in DRONE]
        c.sprite(14, 48 + round(math.sin(f / N * 2 * math.pi)), drone,
                 {"p": (200, 208, 220), "w": (90, 94, 104), "k": (40, 44, 52), "c": (0, 229, 255)})
        frames.append(c)
    save_gif(frames, path, 3, [100] * N)
    return ph


# ================================================================ world.svg
COL = {
    "grass": [(116, 196, 76), (98, 176, 60), (84, 158, 50)],
    "dirt": (134, 88, 52), "stone": (122, 122, 126), "pcb": (34, 128, 76),
    "gold": (241, 194, 50), "water": (64, 132, 238),
}
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def poly(pts, fill, extra=""):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polygon points="{p}" fill="{fill}" {extra}/>'


def build_world(path, cal, today):
    weeks = cal["weeks"]
    WX, WY, DX, DY, ZH = 13, 3, -6, 5, 8
    X0, Y0 = 60, 92
    width = X0 + len(weeks) * WX + 30
    height = Y0 + len(weeks) * WY + 7 * DY + 2 * ZH + 74

    def P(w, d, z):
        return (X0 + w * WX + d * DX, Y0 + w * WY + d * DY - z * ZH)

    days = [(w, d["weekday"], d) for w, wk in enumerate(weeks) for d in wk["contributionDays"]]
    best = max(days, key=lambda t: t[2]["contributionCount"])
    out = []
    for w, d, day in sorted(days, key=lambda t: (t[0] + t[1], t[0])):
        lvl = LEVELS.get(day["contributionLevel"], 0)
        g = []
        if lvl == 0:
            top, bottom = 0.55, -1
            tcol, lcol, rcol = COL["water"], shade(COL["water"], .78), shade(COL["water"], .62)
        else:
            top, bottom = lvl, -1
            tcol = COL["pcb"] if lvl == 4 else COL["grass"][min(lvl - 1, 2)]
            lcol, rcol = shade(COL["dirt"], .95), shade(COL["dirt"], .72)
        # right (+w) and front (+d) faces
        g.append(poly([P(w + 1, d, top), P(w + 1, d + 1, top), P(w + 1, d + 1, bottom), P(w + 1, d, bottom)], hexc(rcol)))
        g.append(poly([P(w, d + 1, top), P(w + 1, d + 1, top), P(w + 1, d + 1, bottom), P(w, d + 1, bottom)], hexc(lcol)))
        if lvl:
            # block seams, grass lip / circuit block on top unit
            for z in range(0, lvl):
                a, b = P(w, d + 1, z), P(w + 1, d + 1, z)
                c2 = P(w + 1, d, z)
                g.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}L{c2[0]:.1f} {c2[1]:.1f}" '
                         f'stroke="#000" stroke-opacity=".18" fill="none"/>')
            lip = top - (1 if lvl == 4 else .28)
            lc = COL["stone"] if lvl == 4 else COL["grass"][1]
            g.append(poly([P(w + 1, d, top), P(w + 1, d + 1, top), P(w + 1, d + 1, lip), P(w + 1, d, lip)], hexc(shade(lc, .72))))
            g.append(poly([P(w, d + 1, top), P(w + 1, d + 1, top), P(w + 1, d + 1, lip), P(w, d + 1, lip)], hexc(shade(lc, .9))))
            if lvl == 4:
                m = P(w + .5, d + 1, top - .5)
                g.append(f'<rect x="{m[0] - 1.5:.1f}" y="{m[1] - 1:.1f}" width="3" height="2" fill="{hexc(COL["gold"])}"/>')
        g.append(poly([P(w, d, top), P(w + 1, d, top), P(w + 1, d + 1, top), P(w, d + 1, top)], hexc(tcol),
                      'class="wv"' if lvl == 0 else ""))
        if lvl == 4:
            m = P(w + .5, d + .5, top)
            g.append(f'<rect x="{m[0] - 1.5:.1f}" y="{m[1] - 1:.1f}" width="3" height="2" fill="{hexc(COL["gold"])}"/>')
        delay = w * 0.025 + d * 0.01
        out.append(f'<g class="b" style="animation-delay:{delay:.2f}s">{"".join(g)}</g>')
        if (w, d) == (best[0], best[1]) and best[2]["contributionCount"] > 0:
            bx, by = P(w + .5, d + .5, top)
            out.append(f'<rect class="beam" x="{bx - 3:.1f}" y="0" width="6" height="{by:.1f}" fill="url(#beam)"/>')
    # robot standing on today's block
    tw, td, tday = next(((w, d, day) for w, d, day in days if day["date"] == today), days[-1])
    lvl = LEVELS.get(tday["contributionLevel"], 0)
    rx, ry = P(tw + .5, td + .5, lvl if lvl else .55)
    s = 1.1
    robot = "".join(
        f'<rect x="{x * s:.1f}" y="{y * s:.1f}" width="{s + .05:.2f}" height="{s + .05:.2f}" fill="{hexc(ROBOT_PAL[ch])}"/>'
        for y, row in enumerate(ROBOT_BASE) for x, ch in enumerate(row) if ch != "." and ch in ROBOT_PAL)
    out.append(f'<g class="bot" transform="translate({rx - 8 * s:.1f} {ry - 17 * s:.1f})">{robot}</g>')

    total = cal["totalContributions"]
    hdr = svg_text(20, 20, f"{USER}'S WORLD", "#ffffff", 3)
    sub = svg_text(20, 48, f"{total} BLOCKS PLACED IN THE LAST YEAR", "#00e5ff", 2)
    ly = height - 30
    legend = [("#4084ee", "WATER: 0"), ("#74c44c", "GRASS: ACTIVE"), ("#22804c", "CIRCUIT: TOP"),
              ("#00e5ff", f"BEACON: BEST {best[2]['contributionCount']}")]
    leg, x = [], 20
    for c, t in legend:
        leg.append(f'<rect x="{x}" y="{ly}" width="12" height="12" fill="{c}"/>' + svg_text(x + 18, ly - 1, t, "#c9d1d9", 2))
        x += 18 + text_width(t, 2) + 28
    leg = "".join(leg)
    css = """
.b{animation:drop .55s cubic-bezier(.2,.9,.3,1.25) backwards}
@keyframes drop{from{transform:translateY(-60px);opacity:0}to{transform:none;opacity:1}}
.beam{animation:pulse 2.4s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}
.wv{animation:wave 3s ease-in-out infinite}
@keyframes wave{0%,100%{opacity:1}50%{opacity:.82}}
"""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" shape-rendering="crispEdges">
<title>{USER} contribution world</title>
<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0f22"/><stop offset="1" stop-color="#18244a"/></linearGradient>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#00e5ff" stop-opacity="0"/><stop offset="1" stop-color="#9ff6ff" stop-opacity=".95"/></linearGradient></defs>
<style>{css}</style>
<rect x="2" y="2" width="{width - 4}" height="{height - 4}" fill="url(#bg)" stroke="#00e5ff" stroke-width="4"/>
{hdr}{sub}
{''.join(out)}
{leg}
</svg>"""
    open(path, "w", encoding="utf-8").write(svg)


# ================================================================ stats.svg
def streaks(cal, today):
    days = sorted((d["date"], d["contributionCount"]) for wk in cal["weeks"] for d in wk["contributionDays"])
    days = [d for d in days if d[0] <= today]
    best = cur = 0
    for _, n in days:
        cur = cur + 1 if n else 0
        best = max(best, cur)
    cur = 0
    seq = days[::-1]
    if seq and seq[0][1] == 0:
        seq = seq[1:]  # today not done yet: count from yesterday
    for _, n in seq:
        if not n:
            break
        cur += 1
    return cur, best


def build_stats(path, u, now):
    cal = u["contributionsCollection"]["contributionCalendar"]
    today = now.date().isoformat()
    cur, best = streaks(cal, today)
    repos = u["repositories"]
    stars = sum(r["stargazerCount"] for r in repos["nodes"])
    born = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    age = (now - born).days
    langs = {}
    skip = ("HTML", "CSS", "SCSS", "Jupyter Notebook", "PLpgSQL", "Shell", "Batchfile", "Makefile", "CMake")
    for r in repos["nodes"]:  # every repo weighs the same, split by its bytes
        edges = [e for e in r["languages"]["edges"] if e["node"]["name"] not in skip]
        tot = sum(e["size"] for e in edges)
        for e in edges:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or "#888888"])[0] += e["size"] / tot
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    lt = sum(v[0] for _, v in top) or 1
    total = cal["totalContributions"]
    level = int(math.isqrt(total))
    prog = (math.sqrt(total) - level)

    W, H = 860, 330
    el = []
    el.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" fill="#0b1020" stroke="#00e5ff" stroke-width="4"/>')
    el.append(f'<rect x="6" y="6" width="{W - 12}" height="34" fill="#141b33"/>')
    el.append(svg_text(20, 13, "F3 · DEBUG SCREEN · " + USER + " OS", "#ffffff", 3))
    el.append(f'<rect class="rec" x="{W - 150}" y="16" width="12" height="12" fill="#ff3c3c"/>')
    el.append(svg_text(W - 130, 16, "LIVE", "#ff8080", 2))
    rows = [
        ("XYZ", f"{repos['totalCount']} / {stars} / {u['followers']['totalCount']}", "REPOS/STARS/FOLLOW"),
        ("BLOCKS", f"{total}", "CONTRIBUTIONS, 1Y"),
        ("STREAK", f"{cur}D", f"BEST {best}D"),
        ("SPAWNED", born.strftime("%Y-%m-%d"), f"DAY {age}"),
        ("BIOME", BIOME, ""),
        ("CLOCK", f"{now:%H:%M} {phase_for(now.hour)}", "DHAKA"),
        ("SYNC", f"{now.astimezone(dt.timezone.utc):%Y-%m-%d %H:%M} UTC", ""),
    ]
    y = 58
    for k, v, note in rows:
        el.append(svg_text(24, y, k, "#ffd600", 2))
        el.append(svg_text(24 + 9 * 12, y, v, "#ffffff", 2))
        if note:
            el.append(svg_text(24 + 9 * 12 + text_width(v + " ", 2) + 6, y, note, "#6b7a99", 2))
        y += 26
    # materials (languages)
    x0 = 500
    el.append(svg_text(x0, 58, "TOP MATERIALS / REPO", "#ffd600", 2))
    y = 84
    for name, (size, color) in top:
        pct = size / lt
        el.append(svg_text(x0, y, name[:10], "#ffffff", 2))
        el.append(f'<rect x="{x0 + 130}" y="{y}" width="160" height="14" fill="#1d2540"/>')
        el.append(f'<rect class="grow" x="{x0 + 130}" y="{y}" width="{max(2, 160 * pct):.0f}" height="14" fill="{color}"/>')
        el.append(svg_text(x0 + 300, y, f"{pct * 100:.0f}%", "#9fb0d0", 2))
        y += 26
    # XP bar
    by = H - 46
    lv = f"LEVEL {level}"
    el.append(svg_text((W - text_width(lv, 3)) // 2, by - 30, lv, "#80ff20", 3, 'stroke="#1a3300" stroke-width=".25"'))
    el.append(f'<rect x="40" y="{by}" width="{W - 80}" height="16" fill="#1a1a1a" stroke="#000" stroke-width="2"/>')
    el.append(f'<rect class="grow" x="42" y="{by + 2}" width="{(W - 84) * prog:.0f}" height="12" fill="#80ff20"/>')
    for i in range(1, 18):
        x = 40 + (W - 80) * i / 18
        el.append(f'<rect x="{x:.0f}" y="{by}" width="2" height="16" fill="#000" opacity=".55"/>')
    css = """.rec{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
.grow{animation:grow 1.2s ease-out both;transform-box:fill-box;transform-origin:left}
@keyframes grow{from{transform:scaleX(0)}}"""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'shape-rendering="crispEdges"><title>{USER} live stats</title><style>{css}</style>{"".join(el)}</svg>')
    open(path, "w", encoding="utf-8").write(svg)


# ================================================================ README log
def describe(e):
    t, p = e["type"], e.get("payload", {})
    repo = e["repo"]["name"].replace(f"{USER}/", "")
    a = p.get("action")
    if t == "PushEvent":
        return f"pushed commits to {repo}"
    if t == "ReleaseEvent":
        return f"shipped a release of {repo}"
    if t == "CreateEvent":
        rt = p.get("ref_type")
        return {"repository": f"spawned a new repo: {repo}", "tag": f"tagged {repo}"}.get(rt, f"opened a branch in {repo}")
    if t == "PullRequestEvent" and a in ("opened", "merged"):
        return f"{a} a pull request in {repo}"
    if t == "PullRequestEvent" and a == "closed" and p.get("pull_request", {}).get("merged"):
        return f"merged a pull request in {repo}"
    if t == "IssuesEvent" and a in ("opened", "closed"):
        return f"{a} an issue in {repo}"
    if t == "WatchEvent":
        return f"starred {repo}"
    if t == "ForkEvent":
        return f"forked {repo}"
    if t == "PublicEvent":
        return f"open-sourced {repo}"
    return None


def build_log(events, limit=8):
    lines = []
    for e in sorted(events, key=lambda e: e["created_at"], reverse=True):
        msg = describe(e)
        if not msg:
            continue
        day = e["created_at"][:10]
        if lines and lines[-1][0] == day and lines[-1][1] == msg:
            lines[-1][2] += 1
            continue
        lines.append([day, msg, 1])
    out = [f"[{d}] <{USER}> {m}" + (f" ×{n}" if n > 1 else "") for d, m, n in lines[:limit]]
    return out or [f"[----------] <{USER}> is quietly building something..."]


def update_readme(path, log):
    txt = open(path, encoding="utf-8").read()
    block = "<!--LOG:START-->\n```text\n" + "\n".join(log) + "\n```\n<!--LOG:END-->"
    new = re.sub(r"<!--LOG:START-->.*?<!--LOG:END-->", lambda _: block, txt, flags=re.S)
    if new != txt:
        open(path, "w", encoding="utf-8", newline="\n").write(new)
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--readme")
    ap.add_argument("--hour", type=int, help="force Dhaka hour (preview phases)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    now = dt.datetime.now(TZ)
    if a.hour is not None:
        now = now.replace(hour=a.hour)
    u, events = fetch()
    cal = u["contributionsCollection"]["contributionCalendar"]
    ph = build_banner(os.path.join(a.out, "banner.gif"), now)
    build_world(os.path.join(a.out, "world.svg"), cal, now.date().isoformat())
    build_stats(os.path.join(a.out, "stats.svg"), u, now)
    log = build_log(events)
    changed = update_readme(a.readme, log) if a.readme else False
    print(f"phase={ph} contributions={cal['totalContributions']} readme_changed={changed}")
    print("\n".join(log))


if __name__ == "__main__":
    main()
