# /// script
# requires-python = ">=3.12"
# dependencies = ["marimo>=0.26", "altair>=5.5", "pandas>=2.2"]
# ///
# layer: base
"""
The map of a researcher's home: open it to see what it holds and how it works.

    uvx marimo run --sandbox map.py

Open it with `run`, never `edit`: `edit` leaves a `__marimo__` folder in the home, safe to delete.

It reads the home it sits in and sends nothing out. Notes marked `restricted` and the day's briefs
are never shown. The one thing it can write is a section of RESEARCHER.md, on the owner's click.

What it knows about notes and pieces it asks the installed KaxaNuk Researcher package, so the page
says the same as the tools do. Without the package it still opens, with fewer tabs filled.
"""
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="The map of this home")

with app.setup:
    import datetime
    import difflib
    import importlib.util
    import pathlib
    import re
    import subprocess
    import sys
    import textwrap
    import unicodedata

    import altair
    import marimo as mo
    import pandas

    HOME = pathlib.Path(__file__).resolve().parent
    BLUE = "#257de0"
    GRID = "#efefef"
    INK = "#666666"
    # Where an install for the user puts the package, the current name first.
    INSTALLED_FOLDERS = (
        "KaxaNuk/Researcher",
        "KaxaNuk/KaxaNuk-Researcher",
        "_local/KaxaNuk-Researcher",
        "_local/Researcher",
    )
    NOT_INSTALLED = (
        "*The KaxaNuk Researcher package is not installed on this computer, so this is empty: "
        "say* update *in your home.*"
    )


@app.function
def bar_chart(frame, label, value, unit):
    """
    One series, longest first, each bar labelled with its value.
    """
    base = altair.Chart(frame).encode(
        y=altair.Y(
            f"{label}:N",
            sort="-x",
            title=None,
            axis=altair.Axis(labelLimit=420, labelFontSize=13, ticks=False, domain=False),
        ),
        x=altair.X(f"{value}:Q", title=None, axis=None),
        tooltip=[
            altair.Tooltip(f"{label}:N", title=" "),
            altair.Tooltip(f"{value}:Q", title=unit),
        ],
    )
    bars = base.mark_bar(color=BLUE, height=14, cornerRadiusEnd=4)
    numbers = base.mark_text(align="left", dx=5, color=INK, fontSize=13).encode(text=f"{value}:Q")

    return (bars + numbers).properties(
        width="container",
        height=26 * max(len(frame), 1),
    ).configure_view(strokeWidth=0)


@app.function
def description_of(path, kind):
    """
    One sentence on what a piece does, from its own file.
    """
    text = text_of(path)

    if kind in ("hook", "server"):
        comments = [
            line.lstrip("# ")
            for line
            in text.splitlines()[1:6]
            if line.startswith("# ") and not line.startswith("# layer")
        ]
        docstring = text.split('"""')[1].strip().split("\n\n")[0] if '"""' in text else " ".join(comments)
        said = " ".join(docstring.split()).split(": ", 1)[-1]
    else:
        found = re.search(r"^description:\s*(?:[>|]-?\s*)?(.*?)(?=^\S|\Z)", text, re.S | re.M)
        said = " ".join(found.group(1).split()).strip("\"'") if found else ""

    first = re.split(r"(?<=[.])\s|\s+Use (?:when|from|after)", said)[0].rstrip(":")

    return textwrap.shorten(first, 200, placeholder="…")


@app.function
def domain_of(path):
    """
    The domain folder a note sits in, read as words.
    """
    return path.split("/")[1].replace("_", " ") if path.count("/") > 1 else "(no domain)"


@app.function
def find_package():
    """
    The package installed for the user, or None.
    """
    modules = pathlib.Path.home() / ".apm" / "apm_modules"
    found = [
        modules / name
        for name
        in INSTALLED_FOLDERS
        if (modules / name / ".apm").is_dir()
    ]

    return found[0] if found else None


@app.function
def load_script(name, path):
    """
    A script of the package as a module, or None when it is not there.
    """
    if path is None or not path.is_file():

        return None

    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)

    return module


@app.function
def plain_table(rows, columns, **options):
    """
    A table to read, with no selection and no column summaries.
    """
    return mo.ui.table(
        pandas.DataFrame(rows, columns=columns),
        selection=None,
        show_data_types=False,
        show_column_summaries=False,
        **options,
    )


@app.function
def text_of(path):
    """
    A file's text, empty when it is not there.
    """
    return path.read_text(encoding="utf-8-sig", errors="replace") if path.is_file() else ""


@app.function
def without_help(text):
    """
    A section without the paragraphs in italics, which are the template's help and examples.
    """
    paragraphs = re.split(r"\n[ \t]*\n", text)
    kept = [
        paragraph
        for paragraph
        in paragraphs
        if not (
            paragraph.lstrip().startswith("*")
            and not paragraph.lstrip().startswith("**")
            and paragraph.rstrip().endswith("*")
        )
    ]

    return "\n\n".join(kept).strip()


@app.cell
def _():
    package = find_package()
    library = load_script(
        "researcher_library",
        package / ".apm" / "skills" / "query" / "scripts" / "researcher_library.py" if package else None,
    )
    layer_check = load_script(
        "check_layers",
        package / ".apm" / "skills" / "new-skill" / "scripts" / "check_layers.py" if package else None,
    )
    return layer_check, library, package


@app.cell
def _(library):
    # Read once, when the page opens: every tab answers from the same files. Reload to read again.
    snapshot = library._snapshot(HOME) if library else None
    notes, pages = [], []
    if snapshot:
        notes = [file for file in snapshot.library if library._kind(file.meta) == "note"]
        pages = [file for file in snapshot.library if library._kind(file.meta) in ("concept", "synthesis")]

    _raw = text_of(HOME / "RESEARCHER.md")
    researcher = library._scrub(snapshot.restrictions, _raw, HOME) if snapshot else _raw
    _called = re.search(r"\*\*Name:\*\*[ \t]*([^<\s][^\s]*)", researcher)
    name = _called.group(1) if _called else "Your researcher"
    return name, notes, pages, researcher, snapshot


@app.cell
def _(library, researcher, snapshot):
    questions = []
    if snapshot:
        _theme, _seen = "", set()
        for _line in without_help(library._section(researcher, "What you are reading for")).splitlines():
            if _line.startswith("### "):
                _theme = _line[4:]
            _numbered = re.match(r"(?:- \*\*(\d+)\.\*\*|(\d+)\.)\s", _line)
            if not _numbered:
                continue
            _number = int(_numbered.group(1) or _numbered.group(2))
            if _number in _seen:
                continue
            _seen.add(_number)
            _answer = library._tool_question(snapshot, {"number": _number})
            _asked = re.split(r"\s+— feeds:|\s*Would change my", _answer["question"] or "")[0]
            questions.append({
                "number": _number,
                "theme": _theme,
                "question": _asked,
                "notes": _answer["count"],
                "paths": [note["path"] for note in _answer["notes"]],
            })
        questions.sort(key=lambda question: question["number"])
    return (questions,)


@app.cell
def _(library, name, questions, snapshot):
    if snapshot:
        _health = library._tool_health(snapshot, {})
        _empty = sum(1 for question in questions if not question["notes"])
        _numbers = mo.hstack(
            [
                mo.stat(_health["sources"], label="Sources", caption="what was read"),
                mo.stat(_health["notes"], label="Notes", caption="one per paper or chapter"),
                mo.stat(_health["pages"], label="Concept pages", caption="ideas that join notes"),
                mo.stat(len(questions), label="Questions", caption=f"{_empty} with no note yet"),
            ],
            widths="equal",
        )
    else:
        _numbers = mo.md(NOT_INSTALLED)
    header = mo.vstack([mo.md(f"# {name}: the map of this home"), _numbers])
    return (header,)


@app.cell
def _(name):
    learn = mo.vstack([
        mo.md(f"""
## What this is

A **researcher** is a home on your computer that any AI assistant can work from. The assistant does
the reading and the writing; the home keeps what was learned, so nothing is lost when a chat ends or
you change assistant. Here the researcher is called **{name}**.

You edit one file, **`RESEARCHER.md`**: who you are, how you work and what you want to find out.
Everything else follows from it.
"""),
        mo.mermaid("""
%%{init: {'theme': 'neutral'}}%%
flowchart LR
  Y["RESEARCHER.md<br/>your words"] --> A["AGENTS.md<br/>the rules"]
  A --> S["Sources<br/>what you read"]
  S -->|read| K["Knowledge<br/>notes and ideas"]
  K -->|study| W["Work<br/>what you make"]
  W -.->|new questions| Y
"""),
        mo.md("""
Ideas move one way, from left to right, so what you conclude is never used as evidence for itself.
Before anything is written you see a plan and say *go*.

## The kinds of pieces

| Kind | What it is | An example | What you say |
| :--- | :--- | :--- | :--- |
| **Rules** | how everyone who works here behaves | `AGENTS.md` | nothing: they always apply |
| **Skill** | know-how, loaded when a task calls for it | `query` | *what have we read about this?* |
| **Command** | a task you start by name | `study` | *study whether to change how we do it* |
| **Agent** | a second reader who cannot write | `researcher-critic` | *have someone read this cold* |
| **Server** | a tool every assistant uses the same way | `researcher-library` | nothing: assistants call it |
| **Hook** | a rule that holds even if everyone forgets it | the check before a copy is sent | nothing: it runs alone |

## Your first four steps

1. **Say who you are.** *interview*, or write in `RESEARCHER.md`.
2. **Write one question** you want answered, under *What you are reading for*.
3. **Add something to read.** Attach a document and say *read this for question 1*.
4. **Ask.** *What do we know about question 1?* Every answer names its source.

Lost? Say *what now?* A task you repeat becomes a piece with *new skill*.
"""),
    ])
    return (learn,)


@app.cell
def _(library, researcher, snapshot):
    if snapshot:
        _found = [
            path
            for path
            in library._source_files(HOME)
            if all(
                library._is_nameable(snapshot.restrictions, HOME / part)
                for part
                in path.relative_to(HOME).parts
            )
        ]
        _inside = [path.relative_to(HOME / "Sources") for path in _found]
        _folders = [path.parts[0] if len(path.parts) > 1 else "(not filed)" for path in _inside]
        _counts = [{"folder": folder, "sources": _folders.count(folder)} for folder in sorted(set(_folders))]
        _table = "\n".join(
            line
            for line
            in library._section(researcher, "What I am building").splitlines()
            if line.startswith("|")
        )
        _every = [
            {"folder": path.parent.as_posix(), "source": path.stem.replace("_", " ")}
            for path
            in _inside
        ]
        sources_tab = mo.vstack([
            mo.md("## Sources\nWhat was read, filed by what it is."),
            bar_chart(pandas.DataFrame(_counts), "folder", "sources", "sources")
            if _counts else mo.md("*Nothing here yet: attach a document and say* read this."),
            mo.accordion({
                "What belongs in each folder": mo.md(_table or "*Not written yet.*"),
                "Every source": plain_table(_every, ["folder", "source"], page_size=15),
            }),
        ])
    else:
        sources_tab = mo.vstack([mo.md("## Sources"), mo.md(NOT_INSTALLED)])
    return (sources_tab,)


@app.cell
def _(library, pages, questions, snapshot):
    titles = {}
    if snapshot:
        for _file in snapshot.files:
            _heading = re.search(r"^# (.+)$", _file.text, re.M)
            titles[library._relative_name(HOME, _file.path)] = (
                _heading.group(1) if _heading else _file.path.stem.replace("_", " ")
            )

    pick_question = None
    if questions:
        pick_question = mo.ui.dropdown(
            {f"{q['number']}. {q['question'][:110]}": q["number"] for q in questions},
            label="A question",
            full_width=True,
        )

    pick_page = None
    if pages:
        _choices = {}
        for _page in sorted(pages, key=lambda page: titles[library._relative_name(HOME, page.path)]):
            _path = library._relative_name(HOME, _page.path)
            _label = titles[_path] if titles[_path] not in _choices else f"{titles[_path]} ({_path})"
            _choices[_label] = _path
        pick_page = mo.ui.dropdown(_choices, label="An idea", searchable=True, full_width=True)
    return pick_page, pick_question, titles


@app.cell
def _(library, notes, questions):
    _paths = [library._relative_name(HOME, note.path) for note in notes] if library else []
    domains = sorted({domain_of(path) for path in _paths})

    if not questions:
        coverage = mo.md("*No question yet: write one under* What you are reading for *in* RESEARCHER.md.")
    elif not domains:
        coverage = plain_table(
            [{"number": q["number"], "question": q["question"]} for q in questions],
            ["number", "question"],
            wrapped_columns=["question"],
        )
    else:
        _rows = []
        for _question in questions:
            _label = f"{_question['number']}. {textwrap.shorten(_question['question'], 64, placeholder='…')}"
            _served = [domain_of(path) for path in _question["paths"]]
            for _domain in domains:
                _rows.append({
                    "question": _label,
                    "asked": _question["question"],
                    "domain": _domain,
                    "notes": _served.count(_domain),
                    "number": _question["number"],
                    "theme": _question["theme"],
                })
        _frame = pandas.DataFrame(_rows)
        _dark = max(1, int(_frame["notes"].max())) * 0.6
        _base = altair.Chart(_frame).encode(
            x=altair.X("domain:N", title=None, axis=altair.Axis(
                orient="top", labelAngle=0, labelFontSize=13, ticks=False, domain=False,
            )),
            y=altair.Y("question:N", sort=altair.SortField("number"), title=None, axis=altair.Axis(
                labelLimit=460, labelFontSize=13, ticks=False, domain=False,
            )),
            tooltip=["theme:N", "asked:N", "domain:N", "notes:Q"],
        )
        _cells = _base.mark_rect(stroke="white", strokeWidth=2).encode(
            color=altair.condition(
                "datum.notes > 0",
                altair.Color("notes:Q", scale=altair.Scale(scheme="blues", type="sqrt"), legend=None),
                altair.value(GRID),
            ),
        )
        _figures = _base.transform_filter("datum.notes > 0").mark_text(fontSize=13).encode(
            text="notes:Q",
            color=altair.condition(f"datum.notes > {_dark}", altair.value("white"), altair.value("#2b2a27")),
        )
        coverage = (_cells + _figures).properties(
            width="container",
            height=30 * len(questions),
        ).configure_view(strokeWidth=0)
    return (coverage,)


@app.cell
def _(coverage, library, pages, pick_page, pick_question, questions, snapshot, titles):
    _served = mo.md("")
    if pick_question is not None and pick_question.value is not None:
        _question = next(q for q in questions if q["number"] == pick_question.value)
        _served = mo.vstack([
            mo.md(f"**{_question['question']}**"),
            plain_table(
                [
                    {"domain": domain_of(p), "note": titles.get(p, p)}
                    for p
                    in _question["paths"]
                ],
                ["domain", "note"],
                page_size=10,
            ),
        ])

    _near = mo.md("")
    if pick_page is not None and pick_page.value:
        _about = library._tool_related(snapshot, {"path": pick_page.value})
        _kinds = {library._relative_name(HOME, file.path): library._kind(file.meta) for file in snapshot.files}
        _around = dict.fromkeys(_about["links_to"] + [card["path"] for card in _about["linked_from"]])
        _ideas = [path for path in _around if _kinds.get(path) in ("concept", "synthesis")]
        _based = [path for path in _about["links_to"] if _kinds.get(path) == "note"]
        _labels = {
            path: textwrap.shorten(titles.get(path, path).replace('"', "'"), 56, placeholder="…")
            for path
            in [pick_page.value, *_ideas, *_based]
        }
        _lines = ["flowchart LR", f'  me(["{_labels[pick_page.value]}"])']
        _lines += [f'  s{index}["{_labels[path]}"] --> me' for index, path in enumerate(_based[:8])]
        _lines += [f'  me --- c{index}("{_labels[path]}")' for index, path in enumerate(_ideas[:8])]
        _typed = "\n".join(
            f"- *{found['relation']}*: {found['text'].split('](')[0].lstrip('[')}"
            for found
            in _about["typed"]
        )
        _near = mo.vstack([
            mo.mermaid("%%{init: {'theme': 'neutral'}}%%\n" + "\n".join(_lines)),
            mo.md(
                f"Left, the notes it rests on ({len(_based)}); right, the ideas beside it ({len(_ideas)}); "
                f"up to eight of each are drawn. Contradictions recorded on it: **{_about['tensions_on_it']}**."
            ),
            mo.md(_typed or "*No link with its relation named yet:* connect *proposes them.*"),
        ])

    if snapshot:
        _unread = [q for q in questions if not q["notes"]]
        _missing = " · ".join(f"{q['number']}. {textwrap.shorten(q['question'], 70, placeholder='…')}" for q in _unread)
        knowledge_tab = mo.vstack([
            mo.md("## Knowledge\nHow many notes serve each question, by domain. A note may serve several."),
            coverage,
            mo.callout(
                mo.md(f"**Nothing read yet for:** {_missing}\n\nSay *what should I read next on question N?*"),
                kind="warn",
            ) if _unread else mo.md(""),
            pick_question if pick_question is not None else mo.md(""),
            _served,
            mo.md(f"### Follow an idea\nEach concept page joins what several sources say. Pages so far: {len(pages)}."),
            pick_page if pick_page is not None else mo.md("*No concept page yet:* read *writes them as you go.*"),
            _near,
        ])
    else:
        knowledge_tab = mo.vstack([mo.md("## Knowledge"), mo.md(NOT_INSTALLED)])
    return (knowledge_tab,)


@app.cell
def _(library, snapshot):
    if snapshot:
        _states = ("idea", "active", "parked", "closed", "moved")
        _topics = []
        for _topic in library._tool_work(snapshot, {})["topics"]:
            _said = _topic["state"].lstrip("# ").replace("*", "")
            _word = re.match(r"[A-Za-z]*", _said).group(0).lower()
            _date = re.search(r"\d{4}-\d{2}-\d{2}", _said)
            _topics.append({
                "topic": _topic["topic"].replace("_", " "),
                "state": _word if _word in _states else "not said",
                "date": _date.group(0) if _date else "",
                "what it says": _said,
                "files": _topic["files"],
            })
        work_tab = mo.vstack([
            mo.md("## Work\nWhat is made from the library: ideas, decisions, lessons. One folder each."),
            plain_table(_topics, list(_topics[0]), wrapped_columns=["what it says"])
            if _topics else mo.md("*Nothing yet: say* study *and a subject.*"),
        ])
    else:
        work_tab = mo.vstack([mo.md("## Work"), mo.md(NOT_INSTALLED)])
    return (work_tab,)


@app.cell
def _():
    show_own = mo.ui.switch(label="Show the pieces that are private to this home", value=False)
    return (show_own,)


@app.cell
def _(layer_check, package, show_own):
    if layer_check:
        _rules = text_of(HOME / "AGENTS.md")
        _listed = {}
        for _layer in ("base", "investing"):
            _row = re.search(rf"^\| \*\*{_layer}\*\* \|.*$", _rules, re.M)
            for _group, _names in re.findall(r"\*([^*]+):\*([^*|]+)", _row.group(0)) if _row else []:
                for _listed_name in re.findall(r"`([^`]+)`", _names):
                    _listed[_listed_name] = (_layer, _group)

        # The home's pieces come first, so one named like a package piece counts once, as the home's.
        _found = []
        _mine = layer_check._pieces(HOME)
        _said = layer_check._layers(HOME, _mine)
        _found += [("this home", piece, _said[piece.path] or "own") for piece in _mine]
        _hook = HOME / ".githooks" / "pre-push"
        if _hook.is_file():
            _as_piece = layer_check.Piece(files=[_hook], kind="hook", name="pre-push", path=_hook)
            _found.append(("this home", _as_piece, "base"))
        _found += [("the package", piece, layer_check._layer_of(piece)) for piece in layer_check._pieces(package)]
        _server = package / ".apm" / "skills" / "query" / "scripts" / "researcher_library.py"
        if _server.is_file():
            _as_piece = layer_check.Piece(files=[_server], kind="server", name="researcher-library", path=_server)
            _found.append(("the package", _as_piece, "base"))

        _rows, _seen = [], set()
        for _where, _piece, _layer in _found:
            if (_piece.kind, _piece.name) in _seen:
                continue
            _seen.add((_piece.kind, _piece.name))
            _default = {"agent": "investing", "instruction": "base"}.get(_piece.kind, "not said")
            _group = {"agent": "second readers", "instruction": "rules", "hook": "keeping you safe"}
            _rows.append({
                "layer": _layer or _listed.get(_piece.name, (_default,))[0],
                "for": _listed[_piece.name][1] if _piece.name in _listed else _group.get(_piece.kind, "other"),
                "piece": _piece.name,
                "kind": _piece.kind,
                "does": description_of(_piece.path, _piece.kind).replace("|", "/").replace("<", "&lt;"),
                "from": _where,
            })

        _shown = [row for row in _rows if show_own.value or row["layer"] != "own"]
        _tables = {}
        for _layer, _label in (
            ("base", "Base — for anyone, in any field"),
            ("investing", "Investing — the research process, step by step"),
            ("own", "Own — private to this home"),
            ("not said", "No layer said"),
        ):
            _of_layer = sorted(
                (row for row in _shown if row["layer"] == _layer),
                key=lambda row: (row["for"], row["piece"]),
            )
            if not _of_layer:
                continue
            _parts = []
            for _group_name in dict.fromkeys(row["for"] for row in _of_layer):
                _head = "| Piece | Kind | What it does |\n| :-- | :-- | :-- |"
                _parts.append(f"\n#### {_group_name.capitalize()}\n\n{_head}")
                _parts += [
                    f"| **{row['piece']}** | {row['kind']} | {row['does']} |"
                    for row
                    in _of_layer
                    if row["for"] == _group_name
                ]
            _tables[f"{_label} ({len(_of_layer)})"] = mo.md("\n".join(_parts))
        pieces_tab = mo.vstack([
            mo.md(f"## Pieces\nWhat this researcher knows how to do: {len(_shown)} pieces, by who they are for."),
            show_own,
            mo.accordion(_tables, multiple=True),
        ])
    else:
        pieces_tab = mo.vstack([mo.md("## Pieces"), mo.md(NOT_INSTALLED)])
    return (pieces_tab,)


@app.cell
def _(researcher):
    _whole = re.search(r"^## My process[ \t]*\r?\n(.*?)(?=^## |\Z)", researcher, re.S | re.M)
    _process = without_help(_whole.group(1).replace("\r\n", "\n")) if _whole else ""
    _blocks = re.split(r"(?m)^(?=### |\*\*[^*\n]+\*\*)", _process)
    _steps, _asides, _sections, _opening = {}, {}, {}, []
    for _block in _blocks:
        _bold = re.match(r"\*\*([^*\n]+)\*\*", _block)
        if _bold:
            _body = _block[_bold.end():].strip().lstrip("—- ")
            _target = _steps if re.match(r"\d+\.", _bold.group(1)) else _asides
            _target[_bold.group(1)] = mo.md(_body or "*Nothing more said.*")
        elif _block.startswith("### "):
            _title, _, _body = _block[4:].partition("\n")
            if _body.strip():
                _sections[_title.strip()] = mo.md(_body)
        else:
            _opening.append(_block.strip())

    _nodes = [
        f'  n{index}["{step.replace(chr(34), chr(39))}"]' + (f" --> n{index + 1}" if index + 1 < len(_steps) else "")
        for index, step
        in enumerate(_steps)
    ]
    process_tab = mo.vstack([
        mo.md("## Process\nThe steps you follow when the work matters, as *My process* in `RESEARCHER.md` says them."),
        mo.md("\n\n".join(part for part in _opening if part)),
        mo.mermaid("%%{init: {'theme': 'neutral'}}%%\nflowchart LR\n" + "\n".join(_nodes))
        if _steps else mo.md("*Not written yet: say what steps your work follows, and they go in* RESEARCHER.md."),
        mo.accordion({**_steps, **_asides}),
        mo.accordion(_sections),
    ])
    return (process_tab,)


@app.cell
def _(library, snapshot):
    _log = ""
    # Only the home's own history: a home inside another repository shows none.
    if (HOME / ".git").exists():
        try:
            _log = subprocess.run(
                [
                    "git",
                    "-C",
                    str(HOME),
                    "-c",
                    "core.quotepath=false",
                    "log",
                    "--reverse",
                    "--name-status",
                    "-M",
                    "--format=@%ad",
                    "--date=short",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
            ).stdout
        except (OSError, subprocess.TimeoutExpired):
            _log = ""

    _days, _versions, _alive, _day = {}, {}, set(), ""
    for _line in _log.splitlines():
        if _line.startswith("@"):
            _day = _line[1:]
            _versions[_day] = _versions.get(_day, 0) + 1
            continue
        _parts = _line.split("\t")
        if len(_parts) < 2:
            continue
        if _parts[0].startswith(("D", "R")):
            _alive.discard(_parts[1])
        _path = _parts[-1]
        _counted = _path.startswith("Knowledge/") and _path.endswith(".md")
        if not _parts[0].startswith("D") and _counted and not _path.endswith(("INDEX.md", "LOG.md")):
            _alive.add(_path)
        _days[_day] = len(_alive)

    _axis = altair.X("day:T", title=None, axis=altair.Axis(format="%d %b", grid=False, labelColor=INK))
    _scale = altair.Axis(gridColor=GRID, domain=False, ticks=False, labelColor=INK, tickMinStep=1)
    _growing = mo.md("*No note saved in a version yet.*")
    if _days:
        _frame = pandas.DataFrame([{"day": day, "files": count} for day, count in _days.items()])
        _chart = altair.Chart(_frame).encode(x=_axis, y=altair.Y("files:Q", title=None, axis=_scale))
        _growing = (
            _chart.mark_line(color=BLUE, strokeWidth=2, interpolate="step-after")
            + _chart.mark_point(size=60, filled=True, color=BLUE).encode(
                tooltip=[altair.Tooltip("day:T", format="%d %b %Y"), "files:Q"],
            )
        ).properties(width="container", height=220).configure_view(strokeWidth=0)
    _saving = mo.md("*No saved version yet.*")
    if _versions:
        _frame = pandas.DataFrame([{"day": day, "versions": count} for day, count in _versions.items()])
        _saving = altair.Chart(_frame).mark_bar(color=BLUE, width=6, cornerRadiusEnd=3).encode(
            x=_axis,
            y=altair.Y("versions:Q", title=None, axis=_scale),
            tooltip=[altair.Tooltip("day:T", format="%d %b %Y"), "versions:Q"],
        ).properties(width="container", height=140).configure_view(strokeWidth=0)

    _raw = text_of(HOME / "CHANGELOG.md")
    _history = library._scrub(snapshot.restrictions, _raw, HOME) if snapshot else _raw
    _changes = re.split(r"(?m)^## ", _history)[1:]
    evolution_tab = mo.vstack([
        mo.md("## Evolution\nNotes and concept pages in the library, day by day."),
        _growing,
        mo.md("Saved versions of the home, day by day."),
        _saving,
        mo.md("### What changed, newest first"),
        mo.accordion({part.split("\n", 1)[0]: mo.md(part.partition("\n")[2]) for part in _changes[:8]}),
    ])
    return (evolution_tab,)


@app.cell
def _():
    saved_at, set_saved_at = mo.state("")
    return saved_at, set_saved_at


@app.cell
def _(saved_at):
    saved_at()
    _file = HOME / "RESEARCHER.md"
    # Bytes, not text: the file keeps its own line endings.
    opened = _file.read_bytes().decode("utf-8") if _file.is_file() else ""
    _heads = list(dict.fromkeys(found.group(1).strip() for found in re.finditer(r"(?m)^## (.+)$", opened)))
    pick_section = mo.ui.dropdown(_heads, value=_heads[0] if _heads else None, label="The section to change")
    return opened, pick_section


@app.cell
def _(library, opened, pick_section, snapshot):
    _found = None
    if pick_section.value:
        _found = re.search(rf"(?ms)^## {re.escape(pick_section.value)}[ \t]*\r?$.*?(?=^## |\Z)", opened)
    original = _found.group(0) if _found else ""
    starts_at = _found.start() if _found else 0
    # A section that names something restricted is not opened here: it is changed in the file.
    withheld = False
    if snapshot:
        _plain = unicodedata.normalize("NFC", original)
        withheld = library._scrub(snapshot.restrictions, _plain, HOME) != _plain
    editor = mo.ui.text_area(
        value="" if withheld else original.replace("\r\n", "\n"),
        rows=22,
        full_width=True,
        debounce=True,
        disabled=withheld or not original,
    )
    save = mo.ui.run_button(label="Save this section", kind="success", disabled=withheld or not original)
    return editor, original, save, starts_at, withheld


@app.cell
def _(editor, opened, original, pick_section, save, saved_at, set_saved_at, starts_at, withheld):
    _changed = []
    if not withheld:
        _changed = list(difflib.unified_diff(
            original.replace("\r\n", "\n").rstrip("\n").splitlines(),
            editor.value.rstrip("\n").splitlines(),
            "now",
            "after",
            lineterm="",
            n=0,
        ))
    _said = mo.md(saved_at())
    if save.value and _changed:
        _file = HOME / "RESEARCHER.md"
        _heading = f"## {pick_section.value}"
        _lines = editor.value.split("\n")
        if _lines[0].rstrip() != _heading:
            _said = mo.callout(f"Not saved: the first line must stay {_heading}", kind="danger")
        elif any(line.startswith("## ") for line in _lines[1:]):
            _said = mo.callout(
                "Not saved: a second section heading would split this one. Use ### inside a section.",
                kind="danger",
            )
        elif _file.read_bytes().decode("utf-8") != opened:
            _said = mo.callout(
                "Not saved: RESEARCHER.md changed since you opened it here. "
                "Copy your words, reload the page and paste them again.",
                kind="danger",
            )
        else:
            _ending = "\r\n" if "\r\n" in opened else "\n"
            _rest = opened[starts_at + len(original):]
            _text = editor.value.rstrip("\n") + ("\n\n" if _rest else "\n")
            _whole = opened[:starts_at] + _text.replace("\n", _ending) + _rest
            _file.write_bytes(_whole.encode("utf-8"))
            set_saved_at(
                f"**Saved** in `RESEARCHER.md` at {datetime.datetime.now():%H:%M}. "
                "Tell your researcher *save this version* to keep it in the history."
            )

    _count = sum(1 for line in _changed[2:] if line[:1] in ("+", "-"))
    _diff = "\n".join(_changed[2:])
    if withheld:
        _preview = mo.md("*This section names a restricted note, so it is not shown: change it in the file itself.*")
    elif _changed:
        _preview = mo.accordion({f"What will change ({_count} lines)": mo.md(f"```diff\n{_diff}\n```")})
    else:
        _preview = mo.md("*Nothing changed yet.*")
    edit_tab = mo.vstack([
        mo.md("## Edit\nThis is `RESEARCHER.md`, the one file that is yours to write. Pick a section, "
              "change your words and save."),
        pick_section,
        editor,
        _preview,
        save,
        _said,
    ])
    return (edit_tab,)


@app.cell
def _(edit_tab, evolution_tab, header, knowledge_tab, learn, pieces_tab, process_tab, sources_tab, work_tab):
    mo.vstack(
        [
            header,
            mo.ui.tabs({
                "Learn": learn,
                "Sources": sources_tab,
                "Knowledge": knowledge_tab,
                "Work": work_tab,
                "Pieces": pieces_tab,
                "Process": process_tab,
                "Evolution": evolution_tab,
                "Edit": edit_tab,
            }),
        ],
        gap=1.5,
    )
    return


if __name__ == "__main__":
    app.run()
