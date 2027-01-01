#!/usr/bin/env python3
"""Blue Squares profile generator for AbyBijo.
Fetches live public GitHub data and renders every README section as SVG.
Run: python3 profile/generate.py   (needs Pillow for the avatar mosaic)
"""
import json, os, re, urllib.request
from datetime import date, timedelta
from html import escape

USER = "AbyBijo"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "blue")
os.makedirs(OUT, exist_ok=True)

# palette
BG, PANEL, BORDER = "#0d1117", "#0a0f1e", "#1c2b4a"
TXT, MUT, DIM = "#e6edf3", "#8b949e", "#5b6b82"
BLUES = ["#12294d", "#1d4e89", "#2f7fd0", "#58a6ff", "#a5d6ff"]
ACC = "#58a6ff"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "blue-squares-profile",
        "Accept": "application/vnd.github+json"})
    data = urllib.request.urlopen(req, timeout=30).read()
    return data if raw else json.loads(data)

def anim(dur, extra=""):
    # GitSkins Red Squares animation system, copied intact (blue only):
    # every section loops: reveal in ~0.45s with overshoot, hold,
    # vanish near the end, replay. Durations per section: hero/streak 14s,
    # about 13s, stack/stats/title/push 12s, repo 11s, link 9s.
    def p(t): return f"{100*t/dur:.2f}%"
    hold, out = dur - 1.7, dur - 1.35
    css = (
     f'.pop{{animation:kpop {dur}s ease-out infinite backwards;transform-box:fill-box;transform-origin:center}}'
     f'@keyframes kpop{{0%{{opacity:0;transform:scale(.2)}}{p(0.27)}{{opacity:1;transform:scale(1.18)}}{p(0.45)}{{opacity:1;transform:scale(1)}}{p(hold)}{{opacity:1;transform:scale(1)}}{p(out)}{{opacity:0;transform:scale(.2)}}100%{{opacity:0;transform:scale(.2)}}}}'
     f'.fade{{animation:kfade {dur}s ease-out infinite backwards}}'
     f'@keyframes kfade{{0%{{opacity:0;transform:translateY(6px)}}{p(0.45)}{{opacity:1;transform:translateY(0)}}{p(hold)}{{opacity:1;transform:translateY(0)}}{p(out)}{{opacity:0;transform:translateY(6px)}}100%{{opacity:0;transform:translateY(6px)}}}}'
     f'.drop{{animation:kdrop {dur}s ease-out infinite backwards;transform-box:fill-box;transform-origin:center}}'
     f'@keyframes kdrop{{0%{{opacity:0;transform:translateY(-70px)}}{p(0.3)}{{opacity:1;transform:translateY(4px)}}{p(0.5)}{{opacity:1;transform:translateY(0)}}{p(hold)}{{opacity:1;transform:translateY(0)}}{p(out)}{{opacity:0;transform:translateY(-70px)}}100%{{opacity:0;transform:translateY(-70px)}}}}'
     f'.flip{{animation:kflip {dur}s ease-out infinite backwards;transform-box:fill-box;transform-origin:center}}'
     f'@keyframes kflip{{0%{{opacity:0;transform:scaleX(0)}}{p(0.36)}{{opacity:1;transform:scaleX(-.35)}}{p(0.6)}{{opacity:1;transform:scaleX(1)}}{p(hold)}{{opacity:1;transform:scaleX(1)}}{p(out)}{{opacity:0;transform:scaleX(0)}}100%{{opacity:0;transform:scaleX(0)}}}}'
     f'.line{{stroke-dasharray:180;animation:kline {dur}s linear infinite backwards}}'
     f'@keyframes kline{{0%{{stroke-dashoffset:180}}{p(2.1)}{{stroke-dashoffset:0}}{p(hold)}{{stroke-dashoffset:0}}{p(out)}{{stroke-dashoffset:180}}100%{{stroke-dashoffset:180}}}}'
     f'.spark{{animation:kspark {dur}s ease-out infinite backwards;transform-box:fill-box;transform-origin:center}}'
     f'@keyframes kspark{{0%{{opacity:0;transform:scale(.2)}}{p(0.2)}{{opacity:1;transform:scale(1)}}{p(hold)}{{opacity:1;transform:scale(1)}}{p(out)}{{opacity:0;transform:scale(.2)}}100%{{opacity:0;transform:scale(.2)}}}}'
     f'.beat{{animation:kbeat {dur}s ease-out infinite backwards}}'
     '@keyframes kbeat{0%{opacity:1}9.09%{opacity:.25}18.18%{opacity:1}27.27%{opacity:.25}36.36%{opacity:1}45.45%{opacity:.25}54.55%{opacity:1}63.64%{opacity:.25}72.73%{opacity:1}81.82%{opacity:.25}90.91%{opacity:1}100%{opacity:.25}}'
     f'.face{{animation:kface {dur}s ease-out infinite backwards}}'
     f'@keyframes kface{{0%{{opacity:0}}{p(0.25)}{{opacity:1}}{p(hold)}{{opacity:1}}{p(out)}{{opacity:0}}100%{{opacity:0}}}}'
     '@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
    return f"<style>{css}{extra}</style>"

def svg(w, h, body, dur=12, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="{MONO}">{anim(dur, extra)}'
            f'<rect width="{w}" height="{h}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>'
            f'{body}</svg>')

def save(name, content):
    open(os.path.join(OUT, name), "w").write(content)
    print("wrote", name, len(content))

def head(title, sub, x=28, y=40):
    return (f'<rect x="{x}" y="{y-11}" width="11" height="11" rx="2" fill="{ACC}"/>'
            f'<text x="{x+20}" y="{y}" font-size="17" font-weight="bold" fill="{TXT}">{title}</text>'
            f'<text x="{x+20+len(title)*11+14}" y="{y}" font-size="13" fill="{DIM}">{escape(sub)}</text>')

# ---------- live data ----------
user = get(f"https://api.github.com/users/{USER}")
repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed")
commits = get(f"https://api.github.com/search/commits?q=author:{USER}")["total_count"]
prs = get(f"https://api.github.com/search/issues?q=author:{USER}+type:pr")["total_count"]
issues = get(f"https://api.github.com/search/issues?q=author:{USER}+type:issue")["total_count"]
stars = sum(r["stargazers_count"] for r in repos)

langs = {}
for r in repos:
    if r["fork"]:
        continue
    try:
        for k, v in get(r["languages_url"]).items():
            langs[k] = langs.get(k, 0) + v
    except Exception:
        pass
total_lang = sum(langs.values()) or 1
lang_pct = sorted(((k, v * 100 / total_lang) for k, v in langs.items()),
                  key=lambda x: -x[1])

html = get(f"https://github.com/users/{USER}/contributions", raw=True).decode()
days = []
tips = dict(re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>', html))
for m in re.finditer(r'data-date="(\d{4}-\d{2}-\d{2})" id="(contribution-day-component-[^"]+)" data-level="(\d)"', html):
    d, cid, level = m.group(1), m.group(2), int(m.group(3))
    tip = tips.get(cid, "")
    n = 0 if tip.startswith("No ") else int(re.match(r"(\d+)", tip).group(1)) if re.match(r"\d", tip) else level
    days.append((date.fromisoformat(d), level, n))
days.sort()
total_contrib = sum(n for _, _, n in days)
# streaks
longest = cur = run = 0
longest_end = None
for d, level, n in days:
    run = run + 1 if n > 0 else 0
    if run > longest:
        longest, longest_end = run, d
today = date.today()
by_date = {d: n for d, _, n in days}
cur = 0
d = today if by_date.get(today, 0) > 0 else today - timedelta(days=1)
while by_date.get(d, 0) > 0:
    cur += 1
    d -= timedelta(days=1)
cur_start = d + timedelta(days=1)
longest_start = longest_end - timedelta(days=longest - 1) if longest_end else None

def fmt(d):
    return d.strftime("%b %-d") if d else ""

# ---------- hero: avatar mosaic + pixel name ----------
FONT = {
 'A': ["01110","10001","10001","11111","10001","10001","10001"],
 'B': ["11110","10001","10001","11110","10001","10001","11110"],
 'Y': ["10001","10001","01010","00100","00100","00100","00100"],
 'I': ["11111","00100","00100","00100","00100","00100","11111"],
 'J': ["00111","00010","00010","00010","00010","10010","01100"],
 'O': ["01110","10001","10001","10001","10001","10001","01110"],
 ' ': ["00000"]*7,
}
def pixel_text(text, x, y, cell=13, gap=4):
    out, cx = [], x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[' '])
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == '1':
                    shade = BLUES[2 + ((r + c) % 3)]
                    out.append(f'<rect class="spark" style="animation-delay:{0.18+(r+c)*0.02:.2f}s" x="{cx+c*(cell+gap)}" y="{y+r*(cell+gap)}" width="{cell}" height="{cell}" rx="2" fill="{shade}"/>')
        cx += 5 * (cell + gap) + 14
    return "".join(out), cx - x

mosaic = ""
rows = [""] * 34
try:
    from PIL import Image
    import io
    img = Image.open(io.BytesIO(get(user["avatar_url"] + "&s=200", raw=True))).convert("L")
    img = img.resize((34, 34))
    px = img.load()
    cell = 7
    for r in range(34):
        for c in range(34):
            v = px[c, r] / 255
            if v < 0.06:
                continue
            shade = BLUES[min(4, int(v * 5))]
            rows[r] += (f'<rect x="{36+c*(cell+1)}" y="{26+r*(cell+1)}" width="{cell}" '
                        f'height="{cell}" rx="1.5" fill="{shade}"/>')
    gone_css = ""
    for r in range(34):
        a, b = 1.5 + r * 0.074, 1.75 + r * 0.074
        gone_css += (f'.gone{r}{{animation:kgone{r} 14s ease-out infinite backwards}}'
                     f'@keyframes kgone{r}{{0%{{opacity:1}}{100*a/14:.2f}%{{opacity:1}}{100*b/14:.2f}%{{opacity:0}}87.86%{{opacity:0}}90.36%{{opacity:1}}100%{{opacity:1}}}}')
        mosaic += f'<g class="face gone{r}" style="animation-delay:{r*0.02:.2f}s">{rows[r]}</g>'
except Exception as e:
    print("mosaic skipped:", e)
    gone_css = chr(34)*0

n1,_ = pixel_text("ABY", 330, 28, cell=11, gap=3)
n2,_ = pixel_text("BIJO", 330, 132, cell=11, gap=3)
name_svg = n1 + n2
bio_lines = ["Android & web developer — offline-first apps",
             "that keep your work on your device.",
             "BCA student, Mar Augustinos College."]
body = mosaic + name_svg
for i, line in enumerate(bio_lines):
    body += f'<text class="fade" style="animation-delay:{0.3+i*0.12:.2f}s" x="332" y="{252+i*24}" font-size="15" fill="{MUT}">{escape(line)}</text>'
body += (f'<rect x="332" y="314" width="10" height="10" rx="2" fill="{ACC}"/>'
         f'<text x="350" y="323" font-size="14" fill="{DIM}">Kottayam, Kerala · github.com/{USER}</text>')
save("hero.svg", svg(860, 342, body, dur=14, extra=gone_css))

# ---------- about: git log ----------
recent = [r for r in repos if not r["fork"]][:3]
rows = []
for r in recent:
    rows.append((r["pushed_at"][:10], f"working on {r['name']}: {(r['description'] or '')[:50]}…", "recent"))
rows.append(("", f"made {total_contrib} contributions in the last year", str(today.year)))
rows.append(("", f"kept a {longest} day streak going", ""))
rows.append(("", "init: Kotlin & Flutter developer, Kottayam, Kerala", "since 2026"))
body = head("about", "git log --graph")
y = 86
for i, (when, msg, tag) in enumerate(rows):
    body += f'<circle class="pop" style="animation-delay:{i*0.18:.2f}s" cx="42" cy="{y-5}" r="6" fill="none" stroke="{ACC}" stroke-width="2"/>'
    if i < len(rows) - 1:
        body += f'<line class="line" x1="42" y1="{y+2}" x2="42" y2="{y+30}" stroke="{BLUES[1]}" stroke-width="2"/>'
    body += f'<text class="fade" style="animation-delay:{0.1+i*0.18:.2f}s" x="64" y="{y}" font-size="14.5" fill="{TXT}">{escape(msg)}</text>'
    body += f'<text x="832" y="{y}" font-size="12.5" fill="{DIM}" text-anchor="end">{escape(tag)}</text>'
    y += 36
save("about.svg", svg(860, y + 8, body, dur=13))

# ---------- whoami ----------
facts = [
    ("role", "Android & web developer"),
    ("studying", "BCA, Semester 4 — Mar Augustinos College, Ramapuram"),
    ("based in", "Kottayam, Kerala, India"),
    ("builds", "offline-first, private-by-design apps"),
    ("open to", "internships, collaborations, freelance"),
]
body = head("whoami", "$ cat ~/aby.txt")
body += (f'<text x="28" y="82" font-size="14.5" fill="{MUT}">I build tools for organising work, turning speech into text,</text>'
         f'<text x="28" y="104" font-size="14.5" fill="{MUT}">reading documents and preparing for exams — apps that work</text>'
         f'<text x="28" y="126" font-size="14.5" fill="{MUT}">offline and keep your data on your device, not on a server.</text>')
y = 164
for k, v in facts:
    body += (f'<rect x="28" y="{y-11}" width="10" height="10" rx="2" fill="{BLUES[2]}"/>'
             f'<text x="48" y="{y}" font-size="14" fill="{ACC}">{k}</text>'
             f'<text x="170" y="{y}" font-size="14" fill="{TXT}">{escape(v)}</text>')
    y += 30
save("whoami.svg", svg(860, y + 10, body))

# ---------- how I build ----------
principles = [
    ("Offline first", "No account, no cloud, no tracking — the app works on a plane."),
    ("Private by design", "Your notes, prayers and documents never leave your phone."),
    ("Understand the mechanism", "Know how it works, not just which button to press."),
    ("Ship, then refine", "Real releases, real users, honest changelogs."),
]
body = head("how-i-build", "principles.md")
y = 88
for title, desc in principles:
    body += (f'<rect x="28" y="{y-13}" width="12" height="12" rx="2" fill="{ACC}"/>'
             f'<text x="52" y="{y}" font-size="15" font-weight="bold" fill="{TXT}">{title}</text>'
             f'<text x="52" y="{y+22}" font-size="13.5" fill="{MUT}">{escape(desc)}</text>')
    y += 54
save("principles.svg", svg(860, y + 2, body))

# ---------- stack ----------
stack = ["Kotlin", "Jetpack Compose", "Flutter", "Dart", "Java", "Python",
         "JavaScript", "TypeScript", "HTML", "CSS", "C++", "Shell"]
body = head("stack", f"ls ~/stack | wc -l  {len(stack)}")
x, y = 28, 74
for s in stack:
    w = 46 + len(s) * 10.5
    if x + w > 832:
        x, y = 28, y + 56
    body += (f'<rect class="flip" style="animation-delay:{stack.index(s)*0.14:.2f}s" x="{x}" y="{y}" width="{w}" height="42" rx="9" fill="#0d1a30" stroke="{BORDER}"/>'
             f'<rect x="{x+14}" y="{y+16}" width="10" height="10" rx="2" fill="{ACC}"/>'
             f'<text x="{x+34}" y="{y+27}" font-size="14.5" fill="{TXT}">{s}</text>')
    x += w + 12
save("stack.svg", svg(860, y + 70, body))

# ---------- stats + languages ----------
stats = [(commits, "commits"), (prs, "PRs"), (issues, "issues"),
         (stars, "stars"), (user["public_repos"], "repos")]
body = head("stats", "log scale")
body += head("languages", "", x=470)
import math
maxv = max(v for v, _ in stats) or 1
for i, (v, label) in enumerate(stats):
    bx = 40 + i * 82
    h = 14 + 118 * (math.log10(v + 1) / math.log10(maxv + 1))
    blocks = int(h // 13)
    for b in range(blocks):
        body += (f'<rect class="drop" style="animation-delay:{i*0.14+b*0.06:.2f}s" x="{bx}" y="{212-(b+1)*13}" width="44" height="10" rx="2" '
                 f'fill="{BLUES[min(4, 1+b//4)]}"/>')
    body += (f'<text x="{bx+22}" y="{200-blocks*13}" font-size="16" font-weight="bold" '
             f'fill="{TXT}" text-anchor="middle">{v}</text>'
             f'<text x="{bx+22}" y="238" font-size="12.5" fill="{DIM}" text-anchor="middle">{label}</text>')
# language waffle 10x6
top = lang_pct[:5]
cells = []
for name, pct in top:
    cells += [name] * round(pct * 60 / 100)
cells = (cells + [top[-1][0]] * 60)[:60] if top else []
shades = {name: BLUES[4 - i] for i, (name, _) in enumerate(top)}
for i, name in enumerate(cells):
    cx, cy = 492 + (i % 10) * 19, 74 + (i // 10) * 19
    body += f'<rect class="pop" style="animation-delay:{i*0.015:.2f}s" x="{cx}" y="{cy}" width="15" height="15" rx="3" fill="{shades[name]}"/>'
ly = 74
for name, pct in top:
    body += (f'<rect x="700" y="{ly-10}" width="11" height="11" rx="2" fill="{shades[name]}"/>'
             f'<text x="719" y="{ly}" font-size="13.5" fill="{TXT}">{name}</text>'
             f'<text x="832" y="{ly}" font-size="13.5" fill="{MUT}" text-anchor="end">{pct:.0f}%</text>')
    ly += 24
save("stats.svg", svg(860, 262, body))

# ---------- streak grid ----------
body = head("streak", "contribution calendar")
start = days[0][0] if days else today
# align to Sunday
start -= timedelta(days=(start.weekday() + 1) % 7)
weeks = ((today - start).days // 7) + 1
cell, gap = 11, 3
gx = 92
for d, level, n in days:
    col = (d - start).days // 7
    row = (d.weekday() + 1) % 7
    fill = "#101c30" if level == 0 else BLUES[min(4, level)]
    cls = 'pop' if level > 0 else ''
    body += (f'<rect class="{cls}" style="animation-delay:{0.4+col*0.02:.2f}s" x="{gx+col*(cell+gap)}" y="{76+row*(cell+gap)}" width="{cell}" '
             f'height="{cell}" rx="2.5" fill="{fill}"/>')
for i, lab in enumerate(["Mon", "", "Wed", "", "Fri", "", ""]):
    if lab:
        body += f'<text x="80" y="{86+i*(cell+gap)}" font-size="11" fill="{DIM}" text-anchor="end">{lab}</text>'
months = {}
for d, _, _ in days:
    months.setdefault((d.year, d.month), d)
for (yy, mm), d in months.items():
    col = (d - start).days // 7
    body += f'<text x="{gx+col*(cell+gap)}" y="64" font-size="11" fill="{DIM}">{d.strftime("%b")}</text>'
sy = 76 + 7 * (cell + gap) + 26
body += (f'<text x="28" y="{sy}" font-size="15" fill="{TXT}"><tspan font-weight="bold" fill="{ACC}">{total_contrib}</tspan> contributions in the last year</text>'
         f'<text x="380" y="{sy}" font-size="15" fill="{TXT}"><tspan font-weight="bold" fill="{ACC}">{cur} days</tspan> current streak · {fmt(cur_start)} – {fmt(today)}</text>'
         f'<text x="28" y="{sy+28}" font-size="15" fill="{TXT}"><tspan font-weight="bold" fill="{ACC}">{longest} days</tspan> longest streak · {fmt(longest_start)} – {fmt(longest_end)}</text>')
save("streak.svg", svg(860, sy + 48, body, dur=14))

# ---------- projects ----------
PROJECTS = [
    ("Thoughts", "A private, on-device notebook. Catch your thoughts, revisit anytime. No cloud, no account.", "Dart · Flutter"),
    ("Folio", "PDF Studio — create and edit beautiful documents, with Malayalam support.", "Flutter"),
    ("open-flow", "Free, open-source Android voice dictation. On-device speech to text, no subscription.", "Kotlin"),
    ("Keel", "A calm, offline task manager for anyone who leads more than one team.", "Dart · Flutter"),
    ("Agent-zero", "Training for focus and discipline — chapters, drills, cases and an exam.", "Kotlin · Compose"),
    ("learning-tools", "Browser study tools that keep your work on your device.", "HTML · JavaScript"),
    ("Wickora", "Wikipedia has the answer. Reading it should not feel like work.", "Dart · Flutter"),
]
body = head("projects", "gh repo list")
save("projects-title.svg", svg(860, 62, body))
repo_by_name = {r["name"]: r for r in repos}
for i, (name, desc, tech) in enumerate(PROJECTS):
    r = repo_by_name.get(name, {})
    st = r.get("stargazers_count", 0)
    words, lines, line = desc.split(), [], ""
    for w in words:
        if len(line) + len(w) > 46:
            lines.append(line); line = w
        else:
            line = (line + " " + w).strip()
    if line:
        lines.append(line)
    b = (f'<rect class="pop" x="24" y="22" width="12" height="12" rx="2" fill="{ACC}"/>'
         f'<text class="fade" style="animation-delay:.08s" x="46" y="34" font-size="17" font-weight="bold" fill="{ACC}">{name}</text>'
         f'<text class="fade" style="animation-delay:.16s" x="400" y="34" font-size="12.5" fill="{DIM}" text-anchor="end">Public{"  ★ " + str(st) if st else ""}</text>')
    for j, ln in enumerate(lines[:3]):
        b += f'<text class="fade" style="animation-delay:{0.2+j*0.1:.2f}s" x="24" y="{64+j*21}" font-size="13.5" fill="{MUT}">{escape(ln)}</text>'
    b += (f'<circle class="beat" cx="30" cy="140" r="5" fill="{BLUES[3]}"/>'
          f'<text class="fade" style="animation-delay:.5s" x="43" y="145" font-size="13" fill="{DIM}">{tech}</text>')
    save(f"project-{name}.svg", svg(424, 162, b, dur=11))

# ---------- journey ----------
journey = [
    ("Jun 2026", "init — first commits, Lumora and the web experiments"),
    ("Nov 2026", "Keel, VoxFlow and the 36-day streak begins"),
    ("Dec 2026", "Thoughts v2.6.0, Folio v1.4.0 and OpenFlow v2.4.6 ship public"),
    ("Now", "Semester 4 — AI, Java, and building in the open"),
]
body = head("journey", "git log --oneline --reverse")
y = 86
for when, what in journey:
    body += (f'<circle class="pop" style="animation-delay:{journey.index((when,what))*0.18:.2f}s" cx="42" cy="{y-5}" r="6" fill="none" stroke="{ACC}" stroke-width="2"/>'
             f'<text class="fade" style="animation-delay:{0.1+journey.index((when,what))*0.18:.2f}s" x="64" y="{y}" font-size="14" fill="{ACC}">{when}</text>'
             f'<text class="fade" style="animation-delay:{0.16+journey.index((when,what))*0.18:.2f}s" x="170" y="{y}" font-size="14" fill="{TXT}">{escape(what)}</text>')
    y += 36
save("journey.svg", svg(860, y + 8, body))


# ---------- links + push footer ----------
for name, label in [("link-website", "Website"), ("link-linkedin", "LinkedIn"),
                    ("link-instagram", "Instagram"), ("link-coffee", "Buy Me a Coffee")]:
    w = 206
    b = (f'<rect class="pop" x="18" y="25" width="12" height="12" rx="2" fill="{ACC}"/>'
         f'<text class="fade" style="animation-delay:.1s" x="{w//2+8}" y="38" font-size="15" fill="{TXT}" text-anchor="middle">{label}</text>')
    save(f"{name}.svg", svg(w, 62, b, dur=9))

body = (f'<text class="fade" x="28" y="44" font-size="16" fill="{TXT}"><tspan fill="{ACC}">$</tspan> git push origin main</text>'
        f'<text class="fade" style="animation-delay:.2s" x="28" y="72" font-size="13.5" fill="{DIM}">Writing objects: 100% ({total_contrib}/{total_contrib}), done.</text>')
for i in range(38):
    body += f'<rect class="pop" style="animation-delay:{0.3+i*0.04:.2f}s" x="{28+i*15}" y="88" width="11" height="11" rx="2" fill="{BLUES[1 + (i % 4)]}"/>'
body += f'<text class="fade" style="animation-delay:1.9s" x="832" y="98" font-size="13.5" fill="{ACC}" text-anchor="end">Everything up-to-date</text>'
save("push.svg", svg(860, 122, body))

print(f"data: commits={commits} prs={prs} issues={issues} stars={stars} "
      f"contrib={total_contrib} cur={cur} longest={longest} langs={lang_pct[:5]}")
