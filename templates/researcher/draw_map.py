# layer: base
"""
Draw this home as one page, `map.html`: who the researcher is, what it understands of its owner, how
it is made, what it knows, what it can do, how the work is done and how it has grown.

    uv run --no-project python draw_map.py           write map.html
    uv run --no-project python draw_map.py --open    and open it in the browser

The page is one file. It needs no server and loads nothing from the internet. The script reads the
home it sits in, writes `map.html` beside itself and nothing else, and sends nothing out.

Never on the page: a note marked `restricted`, the day's briefs, and the name of a note marked
`confidential`, of which only the number is said, unless the owner wrote it in `RESEARCHER.md`. The
page still holds the owner's own words and projects, so it is for the owner: git ignores it.

It needs only the standard library, git, and the installed KaxaNuk Researcher package, whose own
scripts read the notes and the pieces, so the page says what the tools say.
"""
import argparse
import datetime
import html
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import webbrowser

HOME = pathlib.Path(__file__).resolve().parent
PAGE = HOME / "map.html"
INSTALLED_FOLDERS = (
    "KaxaNuk/Researcher",
    "KaxaNuk/KaxaNuk-Researcher",
    "_local/KaxaNuk-Researcher",
    "_local/Researcher",
)
STATES = {
    "passed": "✓",
    "partly": "◐",
    "not passed": "✗",
    "pending": "○",
}


def find_package():
    """
    The installed package's folder, or None.
    """
    modules = pathlib.Path.home() / ".apm" / "apm_modules"
    found = [modules / name for name in INSTALLED_FOLDERS if (modules / name / ".apm").is_dir()]
    return found[0] if found else None


def load_script(package, *parts):
    """
    One of the package's scripts, as a module.
    """
    path = package.joinpath(".apm", "skills", *parts)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


def text_of(path):
    """
    A file's text, or nothing when it is not there.
    """
    return path.read_text(encoding="utf-8-sig", errors="replace") if path.is_file() else ""


def inline(text):
    """
    One line of markdown as safe HTML: bold, italics, code, and a link's words without the link.
    """
    text = html.escape(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text), quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)


def section(text, heading, level=2):
    """
    What a markdown file says under one heading, up to the next of the same level or above.
    """
    found = re.search(
        rf"^{'#' * level} {re.escape(heading)}[ \t]*\n(.*?)(?=^#{{1,{level}}} |\Z)",
        text,
        re.S | re.M,
    )
    return re.sub(r"<!--.*?-->", "", found.group(1), flags=re.S).strip() if found else ""


def blocks(text):
    """
    Paragraphs and bullets as HTML: enough for the owner's own words.
    """
    out, bullets = [], []
    for part in re.split(r"\n\s*\n|\n(?=[-\d])", text):
        words = " ".join(part.split())
        if not words or words.startswith(("|", "#")):
            continue
        bullet = re.match(r"(?:-|\d+\.)\s+(.*)", words)
        if bullet:
            bullets.append(f"<li>{inline(bullet.group(1))}</li>")
            continue
        if bullets:
            out.append(f"<ul>{''.join(bullets)}</ul>")
            bullets = []
        out.append(f"<p>{inline(words)}</p>")
    if bullets:
        out.append(f"<ul>{''.join(bullets)}</ul>")
    return "".join(out)


def table_rows(text):
    """
    The cells of a markdown table, its heading and rule left out.
    """
    lines = [line for line in text.splitlines() if line.startswith("|")]
    rows = [[cell.strip() for cell in re.split(r"(?<!\\)\|", line)[1:-1]] for line in lines]
    return rows[2:]


def shorten(text, limit):
    """
    The text up to its last whole word inside the limit.
    """
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0].rstrip(",;:—") + "…"


def git_history():
    """
    By day: how many notes the library held, and how many versions were saved.
    """
    if not (HOME / ".git").exists():
        return {}, {}
    log = subprocess.run(
        ["git", "-C", str(HOME), "-c", "core.quotepath=false", "log", "--reverse",
         "--name-status", "-M", "--format=@%ad", "--date=short"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, check=False,
    ).stdout
    notes, versions, alive, day = {}, {}, set(), ""
    for line in log.splitlines():
        if line.startswith("@"):
            day = line[1:]
            versions[day] = versions.get(day, 0) + 1
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        if parts[0].startswith(("D", "R")):
            alive.discard(parts[1])
        path = parts[-1]
        is_note = path.startswith("Knowledge/") and path.endswith(".md")
        if not parts[0].startswith("D") and is_note and not path.endswith(("INDEX.md", "LOG.md")):
            alive.add(path)
        notes[day] = len(alive)
    return notes, versions


def bars(rows, unit):
    """
    One series of horizontal bars: a label, a bar, and its number at the end.
    """
    top = max((value for _, value, _ in rows), default=0) or 1
    out = []
    for label, value, title in rows:
        tip = html.escape(f"{title}: {value} {unit}", quote=True)
        out.append(
            f'<div class="bar" title="{tip}"><span class="bar-label">{inline(label)}</span>'
            f'<span class="bar-track"><i style="width:{100 * value / top:.1f}%"></i></span>'
            f"<b>{value}</b></div>"
        )
    return f'<div class="bars">{"".join(out)}</div>'


def growth_chart(notes):
    """
    The notes in the library over time: one line, its end named, each day in a tooltip.
    """
    if len(notes) < 2:
        return "<p>Too few saved versions to draw yet.</p>"
    days = sorted(notes)
    first, last = (datetime.date.fromisoformat(days[0]), datetime.date.fromisoformat(days[-1]))
    span = max((last - first).days, 1)
    most = max(notes.values())
    step = next(size for size in (1, 5, 10, 20, 50, 100, 200, 500, 1000, 5000) if most / size <= 5)
    top = step * -(-most // step)
    wide, high, left, right, up, down = 900, 260, 46, 74, 16, 30

    def place(day):
        across = (datetime.date.fromisoformat(day) - first).days / span
        return (
            left + across * (wide - left - right),
            up + (1 - notes[day] / top) * (high - up - down),
        )

    grid = "".join(
        f'<line x1="{left}" x2="{wide - right}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
        f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{value:,}</text>'
        for value in range(0, top + 1, step)
        for y in [up + (1 - value / top) * (high - up - down)]
    )
    points, path = [], ""
    for day in days:
        x, y = place(day)
        path += f"M{x:.1f},{y:.1f}" if not path else f"H{x:.1f}V{y:.1f}"
        points.append({"x": round(x, 1), "y": round(y, 1), "day": day, "notes": notes[day]})
    end_x, end_y = place(days[-1])
    return (
        f'<div class="chart" id="growth" data-points="{html.escape(json.dumps(points), quote=True)}">'
        f'<svg viewBox="0 0 {wide} {high}" role="img" aria-label="Notes and idea pages, from '
        f'{notes[days[0]]} on {days[0]} to {notes[days[-1]]} on {days[-1]}">{grid}'
        f'<path d="{path}" class="line"/><line class="cross" y1="{up}" y2="{high - down}" hidden/>'
        f'<circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="5" class="dot"/>'
        f'<text x="{end_x + 10:.1f}" y="{end_y + 5:.1f}" class="end">{notes[days[-1]]:,}</text>'
        f'<text x="{left}" y="{high - 6}">{days[0]}</text>'
        f'<text x="{wide - right}" y="{high - 6}" text-anchor="end">{days[-1]}</text></svg>'
        '<div class="tip" hidden></div></div>'
    )


def private_names(library):
    """
    What the server hides, with the notes marked `confidential` hidden the same way.
    """
    marked = re.compile(r"^(sensitivity:\s*['\"]?)confidential", re.M | re.I)
    texts = {path: marked.sub(r"\1restricted", library._read(path)) for path in library._markdown_files(HOME)}
    return library._restrictions(HOME, texts)


def read_questions(library, snapshot, researcher):
    """
    The owner's numbered questions, each with how many notes serve it.
    """
    found, seen = [], set()
    for line in library._section(researcher, "What you are reading for").splitlines():
        numbered = re.match(r"(?:- \*\*(\d+)\.\*\*|(\d+)\.)\s", line)
        number = int(numbered.group(1) or numbered.group(2)) if numbered else None
        if number is None or number in seen:
            continue
        seen.add(number)
        answer = library._tool_question(snapshot, {"number": number})
        asked = re.split(r"\s+— feeds:|\s*Would change my", answer["question"] or "")[0]
        found.append((number, asked, answer["count"]))
    return sorted(found)


def description_of(path):
    """
    What a piece says it is for, without what it does not do.
    """
    front = re.match(r"---\n(.*?)\n---", text_of(path).replace("\r\n", "\n"), re.S)
    said = re.search(r"^description:\s*[>|]?-?\s*(.*?)(?=^\w[\w-]*:|\Z)", front.group(1) if front else "", re.S | re.M)
    words = " ".join(said.group(1).split()).strip("'\"") if said else ""
    return re.split(r"\s(?:It )?(?:does|do) NOT\b", words, flags=re.I)[0]


def read_pieces(layers, package):
    """
    Every skill, command and agent, the home's own first, grouped as `AGENTS.md` lists them.
    """
    rules, listed = text_of(HOME / "AGENTS.md"), {}
    for layer in ("base", "investing"):
        row = re.search(rf"^\| \*\*{layer}\*\* \|.*$", rules, re.M)
        for group, names in re.findall(r"\*([^*]+):\*([^*|]+)", row.group(0)) if row else []:
            for name in re.findall(r"`([^`]+)`", names):
                listed[name] = group.strip()
    kinds, seen, groups = {"skill": "skill", "command": "command", "prompt": "command", "agent": "agent"}, set(), {}
    for where in (HOME, package):
        for piece in layers._pieces(where):
            if piece.kind not in kinds or (piece.kind, piece.name) in seen:
                continue
            seen.add((piece.kind, piece.name))
            path = piece.path / "SKILL.md" if piece.path.is_dir() else piece.path
            group = "second readers" if piece.kind == "agent" else listed.get(piece.name, "only in this home")
            groups.setdefault(group, []).append((piece.name, kinds[piece.kind], description_of(path)))
    last = ("second readers", "only in this home")
    return {name: groups[name] for name in sorted(groups, key=lambda name: (name in last, name not in last or last.index(name)))}


def health_lines(package):
    """
    What slipped in the home, by the package's own check: a count and the word that fixes it.
    """
    script = package / ".apm" / "skills" / "briefing" / "scripts" / "health.py"
    if not script.is_file():
        return []
    done = subprocess.run(
        [sys.executable, "-I", str(script), str(HOME)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, check=False,
    )
    return [line.strip() for line in done.stdout.splitlines() if line.strip()]


def owner_section(researcher):
    """
    What the researcher understands of its owner, each part with the section it comes from.
    """
    cards = []
    for heading in ("How I work", "How I invest"):
        for title, body in re.findall(r"^### ([^\n]+)\n(.*?)(?=^### |\Z)", section(researcher, heading), re.S | re.M):
            said = re.findall(r"^- \*\*([^*]+)\*\*\s*(.*?)(?=^- \*\*|\Z)", body, re.S | re.M)
            items = "".join(
                f"<details><summary>{inline(name)}</summary>"
                f"<p>{inline(' '.join(re.sub(r'[*][(]round [0-9]+[)][*]', '', words).split()))}</p></details>"
                for name, words in said
            )
            if items:
                cards.append(f'<div class="card"><h3>{inline(title)}</h3>{items}<small>{heading}</small></div>')
    goals = blocks(re.split(r"\nWhat goes in each folder", section(researcher, "What I am building"))[0])
    rules = blocks(section(researcher, "Non-negotiables"))
    return (
        f'<div class="two"><div><h3>What you want to achieve</h3>{goals}</div>'
        f"<div><h3>What is never broken</h3>{rules}</div></div>"
        f'<div class="cards">{"".join(cards)}</div>'
    )


def process_section(researcher):
    """
    The owner's steps with what was learned at each, and the projects.
    """
    process = section(researcher, "My process")
    steps = []
    for title, body in re.findall(r"^\*\*([^*\n]+)\*\*(.*?)(?=^\*\*[^*\n]+\*\*|^### |\Z)", process, re.S | re.M):
        first, *learned = re.split(r"\n(?=- )", body.strip().lstrip("—- "))
        lessons = "".join(f"<li>{inline(' '.join(line[2:].split()))}</li>" for line in learned)
        tag = f"<em>{len(learned)} learned</em>" if learned else ""
        steps.append(
            f"<details><summary>{inline(title)} {tag}</summary>"
            f"<p>{inline(' '.join(first.split()))}</p><ul>{lessons}</ul></details>"
        )
    projects = "".join(
        f"<tr><td>{inline(row[0])}</td><td>{inline(row[-1])}</td></tr>"
        for row in table_rows(section(researcher, "The strategies and projects it works on"))
    )
    return (
        f'<div class="steps">{"".join(steps)}</div><h3>The projects</h3>'
        f'<div class="scroll"><table><tr><th>Project</th><th>Where it stands</th></tr>{projects}</table></div>'
    )


def evolution_section(changelog, scorecards, versions, notes):
    """
    How the home grew, how it does in its tests, and what is next to improve.
    """
    rows = [row for scorecard in scorecards for row in table_rows(scorecard) if len(row) >= 5]
    newest = {row[2]: row for row in rows}
    before = {name: [row for row in rows if row[2] == name][:-1] for name in newest}
    counts = {state: sum(row[4] == state for row in newest.values()) for state in STATES}
    summary = "".join(
        f'<span class="state {state.replace(" ", "-")}">{icon} {counts[state]} {state}</span>'
        for state, icon in STATES.items()
        if counts[state]
    )
    order = ["not passed", "partly", "pending", "passed"]
    lines = "".join(
        f'<tr><td><span class="state {row[4].replace(" ", "-")}">{STATES.get(row[4], "")} {html.escape(row[4])}</span></td>'
        f"<td><strong>{inline(name)}</strong></td><td>{inline(row[3])}"
        + "".join(f'<small>before, {html.escape(old[1])}: {inline(old[3])}</small>' for old in before[name])
        + f"</td><td>{inline(row[5]) if len(row) > 5 else ''}</td><td>{html.escape(row[1])}<small class=day>{html.escape(row[0])}</small></td></tr>"
        for name, row in sorted(newest.items(), key=lambda item: order.index(item[1][4]) if item[1][4] in order else 9)
    )
    tests = (
        f'<p class="states">{summary}</p><div class="scroll"><table><tr><th>State</th><th>Test</th><th>Result</th>'
        f"<th>To improve</th><th>Version</th></tr>{lines}</table></div>"
        if newest else "<p>No test recorded yet: a <code>Scorecard.md</code> in <code>Work/</code> fills this.</p>"
    )
    changes = "".join(
        f"<details><summary>{inline(part.partition(chr(10))[0])}</summary>{blocks(part.partition(chr(10))[2])}</details>"
        for part in re.split(r"(?m)^## ", changelog)[1:9]
    )
    total = sum(versions.values())
    return (
        f"<h3>Its tests</h3>{tests}<h3>Notes and idea pages, day by day</h3><p>Indexes are left out.</p>{growth_chart(notes)}"
        f"<p>{total:,} versions saved over {len(versions):,} days.</p><h3>What changed, newest first</h3>{changes}"
    )


DIAGRAM = """
<svg viewBox="0 0 900 330" role="img" aria-label="Four layers: engine, package, home and projects. In the home, ideas move from Sources to Knowledge to Work." class="diagram">
<g><rect x="0" y="0" width="900" height="52" class="stone"/><text x="20" y="32" class="big">ENGINE</text><text x="200" y="32">Claude, Codex, Copilot, Grok Build, Antigravity: how it thinks. It can be changed.</text></g>
<g><rect x="0" y="62" width="900" height="52" class="stone"/><text x="20" y="94" class="big">PACKAGE</text><text x="200" y="94">The know-how anyone can install: skills, commands and second readers.</text></g>
<g><rect x="0" y="124" width="900" height="134" class="ink"/><text x="20" y="156" class="big on">HOME</text><text x="200" y="156" class="on">What is yours: your words, your library, your work.</text>
<rect x="200" y="178" width="190" height="60" class="red"/><text x="295" y="204" text-anchor="middle" class="mid">Sources</text><text x="295" y="225" text-anchor="middle" class="small">what you read</text>
<text x="415" y="214" text-anchor="middle" class="on">→</text>
<rect x="440" y="178" width="190" height="60" class="red"/><text x="535" y="204" text-anchor="middle" class="mid">Knowledge</text><text x="535" y="225" text-anchor="middle" class="small">notes and ideas</text>
<text x="655" y="214" text-anchor="middle" class="on">→</text>
<rect x="680" y="178" width="190" height="60" class="red"/><text x="775" y="204" text-anchor="middle" class="mid">Work</text><text x="775" y="225" text-anchor="middle" class="small">what you make</text></g>
<g><rect x="0" y="268" width="900" height="52" class="stone"/><text x="20" y="300" class="big">PROJECTS</text><text x="200" y="300">Each with its own rules and evidence. The researcher comes by invitation.</text></g>
</svg>
"""

STYLE = """
:root{--red:#E84328;--ink:#121110;--paper:#F2F0EB;--stone:#E4E1DA;--ink2:#3A3833;--label:#56534E;--redtext:#B8321A}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:64px}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.55 Archivo,"Segoe UI",system-ui,sans-serif}
main,header .in{max-width:1080px;margin:auto;padding:0 28px}
header{background:var(--ink);color:var(--paper);padding:56px 0 40px;border-top:14px solid var(--red)}
h1,h2,.num{font-family:"Archivo Black","Arial Black",Archivo,sans-serif;text-transform:uppercase;letter-spacing:-.03em;line-height:.95;font-weight:900}
h1{font-size:clamp(44px,9vw,104px);margin:0 0 18px}h2{font-size:clamp(28px,4.6vw,48px);margin:0 0 8px}
h3{font-size:15px;letter-spacing:.1em;text-transform:uppercase;color:var(--label);margin:34px 0 12px}
header p{max-width:62ch;font-size:19px;margin:0}.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:34px}
.num{font-size:40px;display:block;letter-spacing:-.02em}.tiles span:last-child{color:#CFCBC2;font-size:15px}
nav{position:sticky;top:0;background:var(--paper);border-bottom:2px solid var(--ink);z-index:5}
nav div{max-width:1080px;margin:auto;padding:0 28px;display:flex;gap:22px;overflow-x:auto}
nav a{color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;padding:13px 0;white-space:nowrap}
nav a:hover,nav a:focus-visible{color:var(--redtext)}section{padding:54px 0 10px;border-bottom:1px solid #CFCBC2}
.lead{max-width:68ch;color:var(--ink2);margin:0 0 18px}.two{display:grid;grid-template-columns:1fr 1fr;gap:36px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:16px;margin-top:22px}
.card{background:var(--stone);padding:18px 20px}.card h3{margin:0 0 8px;color:var(--ink)}
.day{white-space:nowrap}small{display:block;color:var(--label);font-size:13px;margin-top:6px}
details{border-top:1px solid #CFCBC2;padding:9px 0}summary{cursor:pointer;font-weight:600}
summary em{font-weight:400;font-style:normal;color:var(--label);font-size:14px;margin-left:8px}
code{font:14px Consolas,monospace;background:var(--stone);padding:1px 4px;overflow-wrap:anywhere}.card code{background:var(--paper)}
ul{padding-left:20px;margin:8px 0}li{margin:5px 0}
.bar{display:grid;grid-template-columns:minmax(0,5fr) minmax(90px,4fr) 44px;gap:14px;align-items:center;padding:6px 0;font-size:15px;line-height:1.35}
.bar:hover{background:var(--stone)}.bar-track{height:14px}.bar-track i{display:block;height:100%;background:var(--red);border-radius:0 4px 4px 0}
.bar b{font-variant-numeric:tabular-nums}
input{font:inherit;width:100%;max-width:520px;padding:10px 12px;border:2px solid var(--ink);background:#fff;border-radius:0}
input:focus-visible,summary:focus-visible,a:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0;max-height:300px;overflow:auto}
.chips a{background:var(--stone);color:var(--ink);text-decoration:none;padding:5px 10px;font-size:15px}.chips a:hover{background:var(--ink);color:var(--paper)}
.piece{display:grid;grid-template-columns:230px 1fr;gap:18px;border-top:1px solid #CFCBC2;padding:9px 0;font-size:15px;line-height:1.45}
.piece small{margin:0}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.45}
th{text-align:left;color:var(--label);font-size:13px;letter-spacing:.08em;text-transform:uppercase}
td,th{padding:10px 14px 10px 0;border-bottom:1px solid #CFCBC2;vertical-align:top}
.state{white-space:nowrap;font-weight:600;font-size:14px;display:inline-block;padding:3px 9px;background:var(--stone)}
.state.passed{background:var(--ink);color:var(--paper)}.state.not-passed{background:var(--redtext);color:#fff}
.state.pending{background:none;box-shadow:inset 0 0 0 1px var(--label)}.states{display:flex;gap:10px;flex-wrap:wrap}
.chart{position:relative;margin:8px 0}svg{display:block;width:100%;height:auto}svg text{font:14px Archivo,"Segoe UI",sans-serif;fill:var(--label)}
.grid{stroke:#CFCBC2}.line{fill:none;stroke:var(--red);stroke-width:2;stroke-linejoin:round}.dot{fill:var(--red);stroke:var(--paper);stroke-width:2}
svg .end{fill:var(--ink);font-weight:700}.cross{stroke:var(--label)}[hidden]{display:none!important}
.tip{position:absolute;top:0;background:var(--ink);color:var(--paper);padding:6px 10px;font-size:14px;pointer-events:none;white-space:nowrap}
.diagram .stone{fill:var(--stone)}.diagram .ink{fill:var(--ink)}.diagram .red{fill:var(--red)}.diagram text{fill:var(--ink);font-size:16px}
.diagram .big{font-weight:900;font-size:19px}.diagram .on{fill:var(--paper)}.diagram .mid{font-weight:700;font-size:18px}.diagram .small{font-size:14px}
footer{padding:28px 0 60px;color:var(--label);font-size:14px}
@media(max-width:720px){body{font-size:16px}header{padding:38px 0 30px}main,header .in,nav div{padding:0 18px}
.tiles,.two{grid-template-columns:1fr 1fr;gap:16px}.two{grid-template-columns:1fr}.num{font-size:32px}.piece{grid-template-columns:1fr;gap:3px}
.bar{grid-template-columns:1fr 38px}.bar-label{grid-column:1/-1}.diagram{min-width:760px}.scrollx{overflow-x:auto}section{padding-top:38px}
#evolves tr{display:block;padding:10px 0;border-bottom:1px solid #CFCBC2}#evolves td{display:block;border:0;padding:3px 0}#evolves th{display:none}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{nav,input{display:none}.chips{max-height:none}}
"""

SCRIPT = """
for(const box of document.querySelectorAll('input[data-for]')){const items=[...document.querySelectorAll(box.dataset.for)];
const plain=t=>t.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();
const said=document.getElementById(box.dataset.count);
box.addEventListener('input',()=>{const words=plain(box.value).split(/\\s+/).filter(Boolean);let n=0;
for(const item of items){const text=plain(item.textContent);item.hidden=!words.every(w=>text.includes(w));item.style.display=item.hidden?'none':'';if(!item.hidden)n++}
for(const g of document.querySelectorAll('.group'))g.style.display=[...g.querySelectorAll('.piece')].some(p=>!p.hidden)?'':'none';
said.textContent=n+' of '+items.length})}
const chart=document.getElementById('growth');if(chart){const points=JSON.parse(chart.dataset.points),svg=chart.querySelector('svg'),cross=chart.querySelector('.cross'),tip=chart.querySelector('.tip');
chart.addEventListener('pointermove',e=>{const r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*900/r.width;
const p=points.reduce((a,b)=>Math.abs(b.x-x)<Math.abs(a.x-x)?b:a);cross.removeAttribute('hidden');cross.setAttribute('x1',p.x);cross.setAttribute('x2',p.x);
tip.hidden=false;tip.textContent=p.day+': '+p.notes+' pages';const at=p.x*r.width/900;tip.style.left=Math.max(0,Math.min(at+10,r.width-tip.offsetWidth))+'px'});
chart.addEventListener('pointerleave',()=>{cross.setAttribute('hidden','');tip.hidden=true})}
"""


def draw(package):
    """
    The whole page, as text.
    """
    library = load_script(package, "query", "scripts", "researcher_library.py")
    layers = load_script(package, "new-skill", "scripts", "check_layers.py")
    snapshot = library._snapshot(HOME)

    def visible(name):
        return library._scrub(snapshot.restrictions, text_of(HOME / name), HOME).replace("\r\n", "\n")

    private = private_names(library)

    def unnamed(path):
        return library._scrub(private, text_of(path), path.parent).replace("\r\n", "\n")

    researcher = visible("RESEARCHER.md")
    called = re.search(r"\*\*Name:\*\*[ \t]*([^<\s]+)", researcher)
    name = called.group(1) if called else "Your researcher"
    counts = library._tool_health(snapshot, {})
    questions = read_questions(library, snapshot, researcher)
    pieces = read_pieces(layers, package)
    notes, versions = git_history()

    confidential, domains, pages = 0, {}, []
    for file in snapshot.files:
        path = library._relative_name(HOME, file.path)
        kind = library._kind(file.meta)
        if not path.startswith("Knowledge/") or kind not in ("note", "concept", "synthesis"):
            continue
        hidden = file.meta.get("sensitivity", "").strip("'\" ").lower() in ("confidential", "restricted")
        confidential += hidden
        domain = path.split("/")[1]
        if kind == "note":
            domains[domain] = domains.get(domain, 0) + 1
        elif not hidden:
            heading = re.search(r"^# (.+)$", file.text, re.M)
            pages.append((heading.group(1) if heading else file.path.stem.replace("_", " "), path, domain))

    who = section(researcher, f"Who {name} is") or section(researcher, "Who")
    lead = re.split(r"\n\s*\n", who)
    unread = [str(number) for number, _, count in questions if not count]
    concept_links = "".join(
        f'<a href="{html.escape(path, quote=True)}" title="{html.escape(domain)}">{inline(title)}</a>'
        for title, path, domain in sorted(pages, key=lambda page: page[0].lower())
    )
    groups = "".join(
        f'<div class="group"><h3>{inline(group)}</h3>'
        + "".join(
            f'<div class="piece"><div><code>{html.escape(piece)}</code><small>{kind}</small></div><div>{inline(does)}</div></div>'
            for piece, kind, does in rows
        )
        + "</div>"
        for group, rows in pieces.items()
    )
    how_many = sum(len(rows) for rows in pieces.values())
    health = "".join(f"<li>{inline(line)}</li>" for line in health_lines(package))
    version = re.search(r"^version:\s*['\"]?([\d.]+)", text_of(package / "apm.yml"), re.M)
    sections = (
        ("who", "Who", f"Who {name} is", "", "".join(f"<p class='lead'>{inline(' '.join(part.split()))}</p>" for part in lead)),
        ("you", "You", f"What {name} understands of you",
         "In your own words, from <code>RESEARCHER.md</code>. What is wrong here is wrong in every answer: correct it there, "
         "or by saying it.", owner_section(researcher)),
        ("made", "Made of", "How it is made",
         "Four layers. The engine can be changed and the rest stays. In the home, ideas move one way, so what you conclude "
         "is never used as evidence for itself.", f'<div class="scrollx">{DIAGRAM}</div>'),
        ("knows", "Knows", f"What {name} knows",
         f"{counts['sources']} sources, {counts['notes']} notes on them, and {counts['pages']} pages that join their ideas. "
         f"{confidential} {'is' if confidential == 1 else 'are'} confidential, and only counted here.",
         "<h3>Notes for each of your questions</h3><p>A note may serve several.</p>"
         + bars([(f"**{number}.** {shorten(asked, 130)}", count, f"Question {number}") for number, asked, count in questions], "notes")
         + (f"<p><strong>Nothing read yet for:</strong> {', '.join(unread)}.</p>" if unread else "<p>Every question has at least one note.</p>")
         + "<h3>Notes by field</h3>" + bars([(d, c, d) for d, c in sorted(domains.items(), key=lambda item: -item[1])], "notes")
         + f'<h3>Find an idea</h3><input data-for=".chips a" data-count="ideas" aria-label="Find an idea" placeholder="volatility, pricing, habits…">'
         f'<small id="ideas" aria-live="polite">{len(pages)} of {len(pages)}</small><div class="chips">{concept_links}</div>'),
        ("does", "Does", f"What {name} can do",
         f"{how_many} pieces. Ask in your own words and the right one is used; a command starts when you say its name.",
         f'<input data-for=".piece" data-count="count" aria-label="Find a piece" placeholder="backtest, brief, paper…">'
         f'<small id="count" aria-live="polite">{how_many} of {how_many}</small>{groups}'),
        ("works", "Works", "How the work is done",
         "Your process, with what was learned at each step. A line you change there wins over a skill's default.",
         process_section(researcher)),
        ("evolves", "Evolves", f"How {name} evolves",
         "A test is a line in the scorecard, with the version it ran on, so a change can be compared with what came before.",
         evolution_section(
             unnamed(HOME / "CHANGELOG.md"),
             [unnamed(path) for path in sorted((HOME / "Work").glob("*/Scorecard.md"))],
             versions,
             notes,
         )
         + (f"<h3>To put in order today</h3><ul>{health}</ul>" if health else "")),
    )
    nav = "".join(f'<a href="#{key}">{short}</a>' for key, short, *_ in sections)
    body = "".join(
        f'<section id="{key}"><h2>{inline(title)}</h2>' + (f'<p class="lead">{text}</p>' if text else "") + f"{inside}</section>"
        for key, _, title, text, inside in sections
    )
    tiles = "".join(
        f'<div><span class="num">{value:,}</span><span>{label}</span></div>'
        for value, label in (
            (counts["sources"], "sources"), (counts["notes"], "notes"), (counts["pages"], "ideas joined"), (how_many, "things it can do"),
        )
    )
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    return (
        f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="robots" content="noindex"><title>{html.escape(name)}, drawn</title><style>{STYLE}</style></head><body>'
        f'<header><div class="in"><h1>{html.escape(name)}</h1><p>A research companion that lives in a folder of yours. Any AI '
        f"assistant can work from it; what it learns stays with you when the chat ends or the assistant changes.</p>"
        f'<div class="tiles">{tiles}</div></div></header><nav aria-label="Sections"><div>{nav}</div></nav><main>{body}'
        f"<footer>Drawn {now} from this home, with the KaxaNuk Researcher {version.group(1) if version else ''}. It holds your own words "
        f"and projects: it is for you, not to share. Say <em>open the map</em> to draw it again.</footer></main>"
        f"<script>{SCRIPT}</script></body></html>"
    )


def main():
    """
    Draw the page, say where it is, and open it when asked.
    """
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--open", action="store_true", help="open the page in the browser")
    arguments = parser.parse_args()
    package = find_package()
    if package is None:
        print("The KaxaNuk Researcher package is not installed on this computer: say update in your home.")
        return 1
    PAGE.write_text(draw(package), encoding="utf-8", newline="\n")
    print(f"Drawn: {PAGE} ({PAGE.stat().st_size // 1024} KB)")
    if arguments.open:
        webbrowser.open(PAGE.as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
