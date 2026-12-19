"""Builds profile.svg: About / Stats / Projects / Activity cards, styled to match the pixel scene."""
import json, os, base64, hashlib, datetime, urllib.request
from generate import ptext, USER, HERE

BG, CARD, LINE, GREEN, TXT, MUTED = "#0d1117", "#161b22", "#30363d", "#56d364", "#e6edf3", "#9198a1"
SANS = "font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
MONO = "font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
LANG = {"Python": "#3776ab", "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "CSS": "#663399",
        "Java": "#b07219", "HTML": "#e34c26", "Jupyter Notebook": "#DA5B0B"}

EMAIL = "amrutha.junnuri98@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/amrutha-junnuri"

FALLBACK = {
    "name": "Amrutha Junnuri", "bio": ["Python & GenAI engineer - building LLM, RAG and agent systems.", "Actively looking for roles in AI / ML / Software Engineering."],
    "followers": 2, "repos": 34, "stars": 3, "commits": 69, "prs": 1, "avatar": None,
    "projects": [
        {"name": "DebtWatch", "stars": 0, "lang": "TypeScript",
         "desc": "Scans GitHub repos for exposed secrets & risky code, with AI summaries."},
        {"name": "GuardianAI", "stars": 0, "lang": "Python",
         "desc": "Multi-agent AI that spots hazards on camera and guides you to shelter."}],
    "days": [],
}

Q = """query($u:String!){user(login:$u){name bio followers{totalCount}
 repositories(ownerAffiliations:OWNER,first:100,privacy:PUBLIC){totalCount nodes{stargazerCount}}
 pinnedItems(first:4,types:REPOSITORY){nodes{... on Repository{name description stargazerCount primaryLanguage{name}}}}
 contributionsCollection{totalCommitContributions totalPullRequestContributions
  contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""

def fetch(offline):
    tok = os.environ.get("GITHUB_TOKEN")
    if offline or not tok:
        return FALLBACK
    try:
        req = urllib.request.Request("https://api.github.com/graphql",
            data=json.dumps({"query": Q, "variables": {"u": USER}}).encode(),
            headers={"Authorization": f"Bearer {tok}", "User-Agent": "profile-scene"})
        u = json.load(urllib.request.urlopen(req, timeout=15))["data"]["user"]
        cc = u["contributionsCollection"]
        profile_req = urllib.request.Request(
            f"https://api.github.com/users/{USER}",
            headers={"Authorization": f"Bearer {tok}", "User-Agent": "profile-scene"},
        )
        profile = json.load(urllib.request.urlopen(profile_req, timeout=15))
        repos_req = urllib.request.Request(
            f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner",
            headers={"Authorization": f"Bearer {tok}", "User-Agent": "profile-scene"},
        )
        repos = json.load(urllib.request.urlopen(repos_req, timeout=15))
        d = {"name": u["name"] or FALLBACK["name"], "bio": FALLBACK["bio"],
             "followers": u["followers"]["totalCount"], "repos": profile["public_repos"],
             "stars": sum(r["stargazers_count"] for r in repos),
             "commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"],
             "projects": FALLBACK["projects"],  # hand-picked: DebtWatch + GuardianAI
             "days": [x for w in cc["contributionCalendar"]["weeks"] for x in w["contributionDays"]]}
        d["avatar"] = avatar()
        return d
    except Exception as ex:
        print("profile fetch failed, using fallback:", ex)
        return FALLBACK

def avatar():
    """Your photo.png, pixelated, as an embedded PNG (needs Pillow; skipped if missing)."""
    try:
        from PIL import Image
        import io
        im = Image.open(os.path.join(HERE, "photo.png")).convert("RGB")
        s = min(im.size); im = im.crop(((im.width - s) // 2, 0, (im.width + s) // 2, s))
        im = im.resize((56, 56), Image.BILINEAR).resize((224, 224), Image.NEAREST)
        buf = io.BytesIO(); im.save(buf, "PNG")
        return base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return None

def calendar():
    """Scrape the public contribution calendar (same data as your profile page, no token needed)."""
    import re, subprocess
    url = f"https://github.com/users/{USER}/contributions"
    try:
        page = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "profile-scene"}), timeout=15).read().decode()
    except Exception:
        page = subprocess.run(["curl", "-s", url], capture_output=True, text=True).stdout
    tips = {m[0]: (0 if m[1].startswith("No") else int(m[1].split()[0]))
            for m in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page)}
    days = [{"date": m[0], "id": m[1], "level": int(m[2])}
            for m in re.findall(r'data-date="([^"]+)" id="([^"]+)" data-level="(\d)"', page)]
    for x in days:
        x["contributionCount"] = tips.get(x["id"], x["level"])
    days.sort(key=lambda x: x["date"])
    total = re.search(r'([\d,]+)\s+contributions?\s+in the last year', page)
    return days, int(total[1].replace(",", "")) if total else sum(x["contributionCount"] for x in days)

def streaks(days):
    best = cur = 0
    for x in days:
        cur = cur + 1 if x["contributionCount"] else 0
        best = max(best, cur)
    cur = 0
    for x in reversed(days):
        if x["contributionCount"]: cur += 1
        elif cur or x is not days[-1]: break
    return cur, best

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")

def card(x, y, w, h): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{CARD}" stroke="{LINE}"/>'

def identicon(name, x, y, size, col):
    h = int(hashlib.md5(name.encode()).hexdigest(), 16)
    c = size / 9
    o = [f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="8" fill="{col}" opacity=".25"/>']
    for r in range(7):
        for k in range(4):
            if h >> (r * 4 + k) & 1:
                for kk in {k, 6 - k}:
                    o.append(f'<rect x="{x+c*(kk+1):.1f}" y="{y+c*(r+1):.1f}" width="{c:.1f}" height="{c:.1f}" fill="{col}"/>')
    return "".join(o)

def build(offline=False):
    d = fetch(offline)
    W = 960
    try:
        days, year = calendar()
    except Exception as ex:
        print("calendar fetch failed:", ex); days, year = [], 0
    cur, best = streaks(days) if days else (0, 0)
    d["avatar"] = d.get("avatar") or avatar()
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} 930" width="{W}" height="930">']
    # About
    o.append(card(0, 0, W, 240))
    o.append(ptext("> About", 40, 40, 3, GREEN))
    o.append(f'<text x="40" y="112" fill="#fff" style="{SANS};font-size:38px;font-weight:800;letter-spacing:-1px">{esc(d["name"])}</text>')
    for k, line in enumerate(d["bio"]):
        o.append(f'<text x="40" y="{148+k*26}" fill="{TXT}" style="{SANS};font-size:19px">{esc(line)}</text>')
    o.append(f'<text x="40" y="212" fill="{MUTED}" style="{MONO};font-size:15px">{d["followers"]} followers · {d["repos"]} repositories · ★ {d["stars"]} stars</text>')
    o.append(f'<rect x="772" y="26" width="158" height="158" fill="none" stroke="#fff" stroke-width="4"/>')
    if d["avatar"]:
        o.append(f'<image x="777" y="31" width="148" height="148" style="image-rendering:pixelated" href="data:image/png;base64,{d["avatar"]}"/>')
    else:
        o.append(identicon(USER, 777, 31, 148, "#db61a2"))
    # Stats
    o.append(card(0, 260, W, 100))
    for i, (v, lab) in enumerate([(d["commits"], "Commits"), (d["prs"], "Pull Reqs"), (d["stars"], "Stars"), (f"{best}d", "Best Streak")]):
        x = 30 + i * 230
        o.append(ptext(str(v), x, 280, 5, "#fff"))
        o.append(ptext(lab, x, 326, 3, MUTED))
    # Projects
    o.append(ptext("> Projects", 0, 392, 4, GREEN))
    o.append(f'<line x1="250" y1="406" x2="{W}" y2="406" stroke="{LINE}" stroke-width="2" stroke-dasharray="6 6"/>')
    projs = d["projects"][:2]
    pw = (W - 16) / 2
    for i, p in enumerate(projs):
        x, y = i * (pw + 16), 440
        col = LANG.get(p["lang"], "#8957e5")
        o.append(card(x, y, pw, 200))
        o.append(identicon(p["name"], x + 20, y + 40, 120, col))
        o.append(f'<text x="{x+160}" y="{y+56}" fill="#fff" style="{MONO};font-size:18px;font-weight:700">{esc(p["name"])}</text>')
        import textwrap
        for k, ln in enumerate(textwrap.wrap(p["desc"], 34)[:3]):
            o.append(f'<text x="{x+160}" y="{y+88+k*21}" fill="{MUTED}" style="{SANS};font-size:15px">{esc(ln)}</text>')
        o.append(ptext(f"* {p['stars']}", x + 160, y + 162, 2.5, GREEN))
        if p["lang"]:
            o.append(f'<circle cx="{x+pw-34-len(p["lang"])*9.7}" cy="{y+170}" r="6" fill="{col}"/>')
            o.append(f'<text x="{x+pw-20}" y="{y+176}" text-anchor="end" fill="{TXT}" style="{MONO};font-size:16px">{esc(p["lang"])}</text>')
    # Activity
    o.append(card(0, 670, W, 260))
    o.append(ptext("> Activity", 40, 706, 3, GREEN))
    shades = ["#21262d", "#0e4429", "#006d32", "#26a641", "#56d364"]
    # full year, laid out like GitHub: one column per week (Sun..Sat), month labels on top
    if days:
        first = datetime.date.fromisoformat(days[0]["date"])
        start = first - datetime.timedelta(days=(first.weekday() + 1) % 7)  # back to Sunday
        last_month = None
        for x in days:
            dt = datetime.date.fromisoformat(x["date"])
            col, row = (dt - start).days // 7, (dt.weekday() + 1) % 7
            cx, cy = 40 + col * 10.6, 760 + row * 10.6
            o.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="8.6" height="8.6" rx="1.5" fill="{shades[x["level"]]}"/>')
            if dt.day <= 7 and row == 0 and dt.month != last_month:
                last_month = dt.month
                o.append(f'<text x="{cx:.1f}" y="752" fill="{MUTED}" style="{MONO};font-size:11px">{dt.strftime("%b")}</text>')
        o.append(f'<text x="40" y="866" fill="{MUTED}" style="{MONO};font-size:12px">{year} contributions in the last year</text>')
    for j, (lab, val) in enumerate([("Current Streak", f"{cur} days"), ("Best Streak", f"{best} days"), ("Last Year", str(year))]):
        y = 730 + j * 66
        o.append(f'<text x="660" y="{y}" fill="{MUTED}" style="{MONO};font-size:15px;letter-spacing:2px">{lab.upper()}</text>')
        o.append(f'<text x="660" y="{y+34}" fill="#fff" style="{SANS};font-size:28px;font-weight:800">{val}</text>')
    o.append("</svg>")
    with open(os.path.join(HERE, "profile.svg"), "w") as f:
        f.write("\n".join(o))
