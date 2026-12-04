#!/usr/bin/env python3
"""Builds scene.svg (pixel-art room) + the Library section of README.md + preview.html.

Run:  python3 generate.py            (fetches your latest public commits)
      python3 generate.py --offline  (uses sample commits)
"""
import json, os, sys, re, html, hashlib, urllib.request

USER = "Amrutha-J822"
NAME = "Amrutha Junnuri"
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 5x7 pixel font
G = {
 'A':".###.|#...#|#...#|#####|#...#|#...#|#...#", 'B':"####.|#...#|#...#|####.|#...#|#...#|####.",
 'C':".###.|#...#|#....|#....|#....|#...#|.###.", 'D':"####.|#...#|#...#|#...#|#...#|#...#|####.",
 'E':"#####|#....|#....|####.|#....|#....|#####", 'F':"#####|#....|#....|####.|#....|#....|#....",
 'G':".###.|#...#|#....|#.###|#...#|#...#|.####", 'H':"#...#|#...#|#...#|#####|#...#|#...#|#...#",
 'I':"#####|..#..|..#..|..#..|..#..|..#..|#####", 'J':"..###|...#.|...#.|...#.|...#.|#..#.|.##..",
 'K':"#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#", 'L':"#....|#....|#....|#....|#....|#....|#####",
 'M':"#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#", 'N':"#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
 'O':".###.|#...#|#...#|#...#|#...#|#...#|.###.", 'P':"####.|#...#|#...#|####.|#....|#....|#....",
 'Q':".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#", 'R':"####.|#...#|#...#|####.|#.#..|#..#.|#...#",
 'S':".####|#....|#....|.###.|....#|....#|####.", 'T':"#####|..#..|..#..|..#..|..#..|..#..|..#..",
 'U':"#...#|#...#|#...#|#...#|#...#|#...#|.###.", 'V':"#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
 'W':"#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.", 'X':"#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
 'Y':"#...#|#...#|.#.#.|..#..|..#..|..#..|..#..", 'Z':"#####|....#|...#.|..#..|.#...|#....|#####",
 '0':".###.|#...#|#..##|#.#.#|##..#|#...#|.###.", '1':"..#..|.##..|..#..|..#..|..#..|..#..|.###.",
 '2':".###.|#...#|....#|...#.|..#..|.#...|#####", '3':"####.|....#|....#|.###.|....#|....#|####.",
 '4':"...#.|..##.|.#.#.|#..#.|#####|...#.|...#.", '5':"#####|#....|####.|....#|....#|#...#|.###.",
 '6':".###.|#....|#....|####.|#...#|#...#|.###.", '7':"#####|....#|...#.|..#..|.#...|.#...|.#...",
 '8':".###.|#...#|#...#|.###.|#...#|#...#|.###.", '9':".###.|#...#|#...#|.####|....#|....#|.###.",
 ' ':".....|.....|.....|.....|.....|.....|.....", ':':".....|..#..|..#..|.....|..#..|..#..|.....",
 '-':".....|.....|.....|.###.|.....|.....|.....", '.':".....|.....|.....|.....|.....|..#..|..#..",
 '/':"....#|....#|...#.|..#..|.#...|#....|#....", '_':".....|.....|.....|.....|.....|.....|#####",
 '$':"..#..|.####|#.#..|.###.|..#.#|####.|..#..", '>':"#....|.#...|..#..|...#.|..#..|.#...|#....",
 '!':"..#..|..#..|..#..|..#..|..#..|.....|..#..", '(':"...#.|..#..|.#...|.#...|.#...|..#..|...#.",
 ')':".#...|..#..|...#.|...#.|...#.|..#..|.#...", '#':".#.#.|.#.#.|#####|.#.#.|#####|.#.#.|.#.#.",
 '+':".....|..#..|..#..|#####|..#..|..#..|.....", ',':".....|.....|.....|.....|..#..|..#..|.#...",
 '?':".###.|#...#|....#|...#.|..#..|.....|..#..", '=':".....|.....|#####|.....|#####|.....|.....",
 '&':".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#", "'":"..#..|..#..|.....|.....|.....|.....|.....",
 '*':".....|#.#.#|.###.|#####|.###.|#.#.#|.....",
}

G.update({
 'a':".....|.....|.###.|....#|.####|#...#|.####", 'b':"#....|#....|####.|#...#|#...#|#...#|####.",
 'c':".....|.....|.###.|#....|#....|#...#|.###.", 'd':"....#|....#|.####|#...#|#...#|#...#|.####",
 'e':".....|.....|.###.|#...#|#####|#....|.###.", 'f':"..##.|.#..#|.#...|###..|.#...|.#...|.#...",
 'g':".....|.####|#...#|#...#|.####|....#|.###.", 'h':"#....|#....|####.|#...#|#...#|#...#|#...#",
 'i':"..#..|.....|.##..|..#..|..#..|..#..|.###.", 'j':"...#.|.....|..##.|...#.|...#.|#..#.|.##..",
 'k':"#....|#....|#..#.|#.#..|##...|#.#..|#..#.", 'l':".##..|..#..|..#..|..#..|..#..|..#..|.###.",
 'm':".....|.....|##.#.|#.#.#|#.#.#|#.#.#|#.#.#", 'n':".....|.....|####.|#...#|#...#|#...#|#...#",
 'o':".....|.....|.###.|#...#|#...#|#...#|.###.", 'p':".....|.....|####.|#...#|####.|#....|#....",
 'q':".....|.....|.####|#...#|.####|....#|....#", 'r':".....|.....|#.##.|##..#|#....|#....|#....",
 's':".....|.....|.####|#....|.###.|....#|####.", 't':".#...|.#...|###..|.#...|.#...|.#..#|..##.",
 'u':".....|.....|#...#|#...#|#...#|#..##|.##.#", 'v':".....|.....|#...#|#...#|#...#|.#.#.|..#..",
 'w':".....|.....|#...#|#...#|#.#.#|#.#.#|.#.#.", 'x':".....|.....|#...#|.#.#.|..#..|.#.#.|#...#",
 'y':".....|.....|#...#|#...#|.####|....#|.###.", 'z':".....|.....|#####|...#.|..#..|.#...|#####",
})

def ptext(s, x, y, p, fill, extra=""):
    """Pixel text as one <path>. Each glyph is 5x7 pixels of size p, advance 6p."""
    d = []
    for i, ch in enumerate(s):
        rows = (G.get(ch) or G.get(ch.upper(), G['?'])).split('|')
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == '#':
                    d.append(f"M{x+(i*6+c)*p:g} {y+r*p:g}h{p:g}v{p:g}h-{p:g}z")
    return f'<path fill="{fill}" d="{"".join(d)}" {extra}/>' if d else ""

def R(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'

# ---------------------------------------------------------------- data
def load_books():
    with open(os.path.join(HERE, "books.json")) as f:
        return json.load(f)["books"]

SAMPLE = ["neetcode-submissions: add two-integer-sum", "neetcode-submissions: add duplicate-integer",
          "DebtWatch: update README.md", "IMAP-I-ALiRT-E: analytics: harden alerts",
          "IMAP-I-ALiRT-E: service: bump API version", "Guide-Bot: init typescript project",
          "neetcode-submissions: add is-anagram", "amrutha-j822: refresh profile scene"]

def fetch_commits(n=10):
    if "--offline" in sys.argv:
        return SAMPLE
    try:
        req = urllib.request.Request(f"https://api.github.com/users/{USER}/events/public?per_page=50",
                                     headers={"User-Agent": "profile-scene"})
        tok = os.environ.get("GITHUB_TOKEN")
        if tok:
            req.add_header("Authorization", f"Bearer {tok}")
        events = json.load(urllib.request.urlopen(req, timeout=10))
        out = []
        for e in events:
            if e.get("type") != "PushEvent":
                continue
            repo = e["repo"]["name"].split("/")[-1]
            for c in e["payload"].get("commits", []):
                out.append(f"{repo}: {c['message'].splitlines()[0]}")
        return out[:n] or SAMPLE
    except Exception as ex:
        print("commit fetch failed, using sample:", ex)
        return SAMPLE

# ---------------------------------------------------------------- scene
def scene(books, commits):
    W, H = 240, 135
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="960" height="540" shape-rendering="crispEdges">',
         """<style>
 .scroll{animation:scroll var(--d) linear infinite}
 @keyframes scroll{from{transform:translateY(0)}to{transform:translateY(var(--h))}}
 .blink{animation:blink 1s steps(1) infinite} @keyframes blink{50%{opacity:0}}
 .zz{animation:zz 3s ease-in-out infinite} @keyframes zz{0%{opacity:0;transform:translate(0,0)}50%{opacity:1}100%{opacity:0;transform:translate(3px,-8px)}}
 .min{transform-origin:163px 16px;animation:spin 3600s linear infinite;animation-delay:var(--md)}
 .hr{transform-origin:163px 16px;animation:spin 43200s linear infinite;animation-delay:var(--hd)}
 .steam{animation:steam 2.4s ease-out infinite;opacity:0} @keyframes steam{0%{opacity:0;transform:translateY(0)}30%{opacity:.7}100%{opacity:0;transform:translate(1px,-9px)}}
 @keyframes spin{to{transform:rotate(360deg)}}
 .cloud{animation:drift 20s linear infinite} @keyframes drift{from{transform:translateX(-20px)}to{transform:translateX(50px)}}
 .rib{animation:rib 2s ease-in-out infinite} @keyframes rib{50%{transform:translateY(1px)}}
 .tail{transform-origin:150px 107px;animation:tail 2.5s ease-in-out infinite} @keyframes tail{50%{transform:rotate(-15deg)}}
</style>""",
         '<defs><clipPath id="scr"><rect x="79" y="37" width="74" height="39"/></clipPath>'
         '<clipPath id="win"><rect x="12" y="16" width="44" height="42"/></clipPath></defs>']
    # wall + stripes + floor
    o.append(R(0, 0, W, 110, "#1f2235"))
    for x in range(0, W, 8):
        o.append(R(x, 0, 4, 110, "#23263b"))
    o.append(R(0, 110, W, 25, "#3b2a1e"))
    o.append(R(0, 110, W, 2, "#5a3e2b"))
    for y, off in ((117, 0), (124, 20), (131, 8)):
        for x in range(-off, W, 48):
            o.append(R(x, y, 46, 1, "#2e2017"))
    # window with sky, sun, drifting cloud
    o.append(R(10, 14, 48, 46, "#11131f"))
    o.append(f'<g clip-path="url(#win)">{R(12,16,44,42,"#8ec5ff")}{R(40,22,8,7,"#ffd84d")}'
             f'<g class="cloud">{R(20,26,12,3,"#fff")}{R(23,24,6,2,"#fff")}</g></g>')
    o.append(R(33, 16, 2, 42, "#11131f") + R(12, 36, 44, 2, "#11131f"))
    o.append(R(7, 60, 54, 3, "#6b4a33"))
    # name banner
    o.append(R(66, 7, 86, 14, "#11131f") + R(67, 8, 84, 12, "#f3ead3"))
    o.append(ptext(NAME, 66 + (86 - 15 * 4.8 + 0.8) / 2, 11.2, 0.8, "#1b1b1b"))
    # clock
    o.append('<circle cx="163" cy="16" r="8" fill="#11131f"/><circle cx="163" cy="16" r="6.5" fill="#f3ead3"/>')
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo("America/Los_Angeles"))
    secs_hr = now.minute * 60 + now.second
    secs_12 = (now.hour % 12) * 3600 + secs_hr
    o.append(f'<rect class="min" style="--md:-{secs_hr}s" x="162.5" y="10.5" width="1" height="6" fill="#1b1b1b"/>'
             f'<rect class="hr" style="--hd:-{secs_12}s" x="162.5" y="12.5" width="1.2" height="4" fill="#1b1b1b"/>'
             '<rect x="162.5" y="15.5" width="1" height="1" fill="#da3633"/>')
    # plant
    o.append(R(20, 96, 14, 14, "#9a5b3a") + R(18, 94, 18, 3, "#7a4529"))
    o.append(R(26, 74, 2, 20, "#3e8e41") + R(28, 78, 7, 3, "#4caf50") + R(19, 83, 7, 3, "#4caf50") + R(28, 87, 6, 3, "#4caf50"))
    # desk
    o.append(R(60, 86, 110, 4, "#6b4a33") + R(60, 90, 110, 2, "#4e3524") + R(64, 92, 3, 18, "#4e3524") + R(163, 92, 3, 18, "#4e3524"))
    # lamp
    o.append(R(68, 52, 1, 34, "#555") + R(63, 50, 10, 4, "#e8c95a") + R(65, 84, 8, 2, "#444"))
    o.append('<polygon points="63,54 73,54 78,86 58,86" fill="#ffe9a0" opacity=".08"/>')
    # monitor
    o.append(R(76, 34, 80, 46, "#3a3f55") + R(79, 37, 74, 39, "#0d1117") + R(112, 80, 8, 6, "#3a3f55") + R(104, 84, 24, 2, "#3a3f55"))
    lines = ["$ git log --oneline"] + [c[:24] for c in commits]
    lh, top = 5, 39
    n = len(lines)
    body = []
    for rep in range(2):
        for i, ln in enumerate(lines):
            col = "#e6edf3" if ln.startswith("$") else "#56d364"
            body.append(ptext(ln, 81, top + (rep * n + i) * lh, 0.5, col))
    o.append(f'<g clip-path="url(#scr)"><g class="scroll" style="--d:{n*1.6:.1f}s;--h:-{n*lh}px">{"".join(body)}</g></g>')
    o.append(R(148, 71, 2, 3, "#56d364", 'class="blink"'))
    # mug + keyboard
    o.append(R(158, 80, 6, 6, "#e9e2d0") + R(164, 82, 2, 2, "#e9e2d0") + R(90, 84, 36, 2, "#2a2e40"))
    for sx, d in ((159.5, 0), (161.5, .8), (160.5, 1.6)):
        o.append(f'<g class="steam" style="animation-delay:{d}s">{R(sx, 77, 1, 2, "#cfd6e4")}{R(sx+1, 75, 1, 2, "#cfd6e4")}{R(sx, 73, 1, 2, "#cfd6e4")}</g>')
    # bookcase
    o.append(R(174, 6, 62, 104, "#4e3524") + R(177, 9, 56, 98, "#2a1d14"))
    shelves = [38, 72, 106]
    for s in shelves:
        o.append(R(174, s, 62, 3, "#6b4a33"))
    palette = ["#3776ab", "#f89820", "#f7df1e", "#3178c6", "#8957e5", "#da3633", "#2ea043", "#2496ed",
               "#326ce5", "#db61a2", "#e3b341", "#1f6feb"]
    x, si, overflow = 178, 0, 0
    for b in books:
        label = (b.get("spine") or b["title"]).upper()[:9]
        hsh = int(hashlib.md5(b["title"].encode()).hexdigest(), 16)
        bw = 6 + hsh % 2
        bh = max(16, min(29, len(label) * 3 + 4))
        if x + bw > 233:
            si, x = si + 1, 178
        if si >= 2:  # bottom shelf holds the resume folder
            overflow += 1
            continue
        base = shelves[si]
        col = b.get("color") or palette[hsh % len(palette)]
        y = base - bh
        o.append(R(x, y, bw, bh, col) + R(x, y + 1, bw, 1, "#00000040") + R(x, base - 2, bw, 1, "#00000040"))
        light = int(col[1:3], 16) * .3 + int(col[3:5], 16) * .59 + int(col[5:7], 16) * .11 > 150
        tx = x + (bw + 3.5) / 2
        o.append(f'<g transform="translate({tx:g} {y+2:g}) rotate(90)">{ptext(label, 0, 0, 0.5, "#1b1b1b" if light else "#f3ead3")}</g>')
        if b.get("status") == "reading":
            o.append(R(x + bw - 2, y - 3, 1.5, 5, "#ff5c5c", 'class="rib"'))
        x += bw + 1
    if overflow:
        o.append(ptext(f"+{overflow}", 226, 100, 0.5, "#f3ead3"))
    # resume folder on the bottom shelf
    o.append('<a href="resume.pdf" target="_blank"><g id="folder" style="cursor:pointer">'
             + R(197, 91, 9, 3, "#d9a520") + R(196, 93, 24, 13, "#f4c430") + R(196, 96, 24, 1, "#d9a520")
             + ptext("Resume", 198.5, 99.5, 0.55, "#5a3e10") + '<title>Open resume</title></g></a>')
    # sleeping cat under the desk (id'd so the interactive page can walk it)
    o.append('<g id="cat" style="cursor:pointer"><title>Pet the cat</title><g id="catbody">'
             + R(128, 103, 20, 7, "#e0a15a") + R(144, 99, 7, 7, "#e0a15a") + R(144, 97, 2, 2, "#e0a15a") + R(149, 97, 2, 2, "#e0a15a")
             + '<g id="eyes-closed">' + R(146, 102, 2, 1, "#5a3e2b") + '</g>'
             + '<g id="eyes-open" style="display:none">' + R(146, 101, 1, 2, "#1b1b1b") + R(149, 101, 1, 2, "#1b1b1b") + '</g>'
             + R(130, 106, 14, 1, "#c98a45")
             + f'<g class="tail">{R(118, 107, 10, 2, "#c98a45")}</g></g>'
             + f'<g class="zz" id="zz">{ptext("Z", 152, 90, 0.6, "#9aa4bf")}</g>'
             + '<g id="bubble" style="display:none">' + R(140, 84, 34, 9, "#f3ead3") + R(146, 93, 2, 2, "#f3ead3")
             + ptext("Hi! Follow me", 141.5, 86.5, 0.42, "#1b1b1b") + '</g></g>')
    o.append('</svg>')
    return "\n".join(o)

# ---------------------------------------------------------------- README library + preview
def library_md(books):
    rows = ["| | Book | Status |", "|---|---|---|"]
    for b in books:
        s = {"done": "✅ done", "reading": "📖 reading"}.get(b.get("status", "done"), b.get("status"))
        rows.append(f"| {b.get('emoji','📘')} | {b['title']} | {s} |")
    return "\n".join(rows)

def md_to_html(md):
    out, in_table = [], False
    for line in md.splitlines():
        line_h = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img alt="\1" src="\2">', line)
        line_h = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', line_h)
        line_h = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', line_h)
        if line.startswith("|"):
            if set(line) <= set("|- "):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            cells = [re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', c) for c in cells]
            if not in_table:
                out.append("<table>"); in_table = True
            out.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
            continue
        if in_table:
            out.append("</table>"); in_table = False
        if line.startswith("<!--"):
            continue
        m = re.match(r'(#+) (.*)', line)
        if m:
            out.append(f"<h{len(m[1])}>{m[2]}</h{len(m[1])}>")
        elif line.startswith("- "):
            out.append(f"<li>{line_h[2:]}</li>")
        elif line.strip():
            out.append(f"<p>{line_h}</p>")
    if in_table:
        out.append("</table>")
    return "\n".join(out)

def main():
    books, commits = load_books(), fetch_commits()
    with open(os.path.join(HERE, "scene.svg"), "w") as f:
        f.write(scene(books, commits))
    rp = os.path.join(HERE, "README.md")
    md = open(rp).read()
    import cards; cards.build("--offline" in sys.argv)
    import base64
    b64 = base64.b64encode(open(os.path.join(HERE, "scene.svg"), "rb").read()).decode()
    b64p = base64.b64encode(open(os.path.join(HERE, "profile.svg"), "rb").read()).decode()
    md_prev = md.replace('src="https://raw.githubusercontent.com/Amrutha-J822/Amrutha-J822/output/scene.svg"', f'src="data:image/svg+xml;base64,{b64}"').replace('src="https://raw.githubusercontent.com/Amrutha-J822/Amrutha-J822/output/profile.svg"', f'src="data:image/svg+xml;base64,{b64p}"')
    page = f"""<!doctype html><meta charset="utf-8"><title>README preview</title>
<style>body{{background:#0d1117;color:#e6edf3;font:16px -apple-system,Segoe UI,sans-serif;margin:0}}
.box{{max-width:880px;margin:24px auto;border:1px solid #30363d;border-radius:6px;padding:32px}}
img{{max-width:100%}} a{{color:#4493f8}} h2{{border-bottom:1px solid #30363d;padding-bottom:6px}}
table{{border-collapse:collapse}} td{{border:1px solid #30363d;padding:6px 12px}} p[align]{{text-align:center}}
.hdr{{max-width:880px;margin:24px auto 0;color:#9198a1}}</style>
<div class="hdr">{USER} / README.md — local preview</div><div class="box">{md_to_html(md_prev)}</div>"""
    open(os.path.join(HERE, "preview.html"), "w").write(page)
    print(f"ok: {len(books)} books, {len(commits)} commits")

if __name__ == "__main__":
    main()
