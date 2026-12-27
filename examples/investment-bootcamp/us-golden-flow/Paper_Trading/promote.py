"""
The promotion of an experiment to paper -- step 7 of 8.  Run once, when an experiment graduates --
every soundness and every performance criterion of the gate in `BITACORA.md` holds, and a person
has signed it there -- or when a person has signed it there as sound and regime-dependent, on
probation, or at the owner's discretion, its terms registered.  Never again for the same book.

In plain words: freeze the strategy.  Every file the book needs to go from raw prices to a priced
book is copied byte for byte, from the commit that graduated, into `Paper_Trading/Paper_Trading_N/`
in the strategy's own layout -- `Data/`, `Experiments/`, `Universe/` -- and `FREEZE.json` records
the commit, the date and the hash of each file.  Because every module here resolves its paths from
its own folder, the copies read and write inside the book's folder alone: an experiment under
construction can change the shared modules tomorrow, and the graduated book never moves.

What it copies is listed in `FROZEN_FILES`, and it refuses to run on a working tree with changes
to tracked files: a freeze of code nobody committed is a freeze nobody can reproduce.  It refuses
too unless the book's section of the committed `BITACORA.md`, headed `### Paper_Trading_N`, holds
exactly one sign-off line -- a person, a date and one of the three outcomes that put a book on
paper, graduating, sound and regime-dependent, on paper on probation, or on paper at the owner's
discretion -- and, for the last two, the terms the book is read against at its review, with the
blocking items and the reasons where it is the owner's discretion.  It checks that a person
signed, never what the gate should have said, which is theirs.  The rule itself is not copied here
-- it lives in a cell of the experiment's marimo notebook -- so `paper_trading_N.py` carries it,
written from the experiment's cells and committed before the promotion.

Two things cannot be copied, because every book shares them: the raw price files, and the
calculations the Curator runs while it writes them.  `FREEZE.json` records the hash of those
calculations and the Curator's version, and `daily_update.py` refuses to run a book whose shared
inputs no longer match.

One frozen file is not in the commit: the security master, which the universe notebook writes from
the provider's data.  It is copied from disk and hashed like the rest, and `.gitignore` keeps the
book's copy out of git, as it keeps the one in `Universe/`: it stays on the machine that froze the
book, backed up with the record.

It produces `Paper_Trading_N/` with its frozen files and `FREEZE.json` -- the sign-off it froze on
among them -- committed by a person, all but the security master.

It prevents a graduated book changing because somebody improved the code it was frozen on.
"""

# --- example: begin ---

# What US-Golden-Flow's copy of this file does. The docstring above is the template's, kept as
# it is; where the two differ, this is what the code below does.
#
# The promotion of an experiment to paper -- step 7 of 8.  Run once, when a person has signed a book
# onto paper in `BITACORA.md`: graduating, sound and regime-dependent on probation, or on paper at
# the owner's discretion, its terms registered.  Never again for the same book.
#
#     uv run python Paper_Trading/promote.py 2
#
# What it copies is listed in `FROZEN_FILES`, and it refuses to run on a working tree with changes
# to tracked files: a freeze of code nobody committed is a freeze nobody can reproduce. It refuses
# too unless the book's section of the committed `BITACORA.md`, headed `### Paper_Trading_N`, holds
# exactly one sign-off line -- `Signed off by <name> on <YYYY-MM-DD>, as <outcome>`, one of the
# three outcomes that put a book on paper -- and the terms its outcome is read against, each a bold
# label in the section: the bands and the kill switch always; the regime prediction and the
# probation on probation or at the owner's discretion; the blocking items and the reasons at the
# owner's discretion. It checks that a person signed, never what the gate should have said, which is
# theirs. The rule itself is not copied here -- it lives in a cell of the experiment's marimo
# notebook -- so `paper_trading_N.py` carries it, written from the experiment's cells and committed
# before the promotion.
#
# Two things cannot be copied, because every book shares them: the raw price files, and the
# calculations the Curator runs while it writes them.  `FREEZE.json` records the hash of those
# calculations -- `Data/curator.py` and `Data/Curator/custom_calculations.py` -- and the Curator's
# version, and `daily_update.py` refuses to run a book whose shared inputs no longer match.
#
# Two frozen files are not in the commit: the security master and the data-issues register, which
# the universe notebook writes from the provider's data. They are copied from disk and hashed like
# the rest, and `.gitignore` keeps the book's copies out of git, as it keeps the ones in
# `Universe/`: they stay on the machine that froze the book, backed up with the record.
#
# It produces `Paper_Trading_N/` with its frozen files and `FREEZE.json` -- the sign-off it froze on
# among them -- committed by a person, all but the two files from disk.
#
# It prevents a book on paper changing because somebody improved the code it was frozen on.

import argparse
import datetime
import hashlib
import importlib.metadata
import json
import pathlib
import re
import subprocess
import sys

__all__ = [
    "FROZEN_FILES",
    "main",
]

REPOSITORY_DIRECTORY = pathlib.Path(__file__).resolve().parent.parent
BITACORA_PATH = "Paper_Trading/BITACORA.md"

# Every file a book needs from raw prices to a priced book, copied from the signed commit.
FROZEN_FILES = (
    "Data/Refinery/custom_calculations.py",
    "Data/hand_supplied.py",
    "Data/refinery.py",
    "Data/time_series.py",
    "Experiments/backtest_engine.py",
    "Experiments/portfolio_construction.py",
    "Experiments/securities_panel.py",
    "Universe/Investable_Universe.csv",
)
# Written by the universe notebook from the provider's data: copied from disk, never committed.
FROZEN_FROM_DISK = (
    "Universe/Data_Issues.csv",
    "Universe/Security_Master.csv",
)
# Shared by every book and run before any of them: hashed, never copied.
SHARED_INPUTS = (
    "Data/Curator/custom_calculations.py",
    "Data/curator.py",
)
LIBRARIES = (
    "kaxanuk-attribution_analysis",
    "kaxanuk-backtest_engine",
    "kaxanuk.data_curator",
    "kaxanuk.portfolio_construction",
    "pandas",
    "pyarrow",
)

# The three outcomes that put a book on paper, and the bold labels each must register.
DISCRETION = "on paper at the owner's discretion"
GRADUATING = "graduating"
PROBATION = "sound and regime-dependent, on paper on probation"
LABELS_ALWAYS = (
    "The bands",
    "The kill switch",
)
LABELS_BY_OUTCOME = {
    DISCRETION: (
        "The blocking items",
        "The probation",
        "The reasons",
        "The regime prediction",
    ),
    GRADUATING: (),
    PROBATION: (
        "The probation",
        "The regime prediction",
    ),
}
SIGN_OFF_PATTERN = re.compile(
    r"^Signed off by (?P<name>\S.*?) on (?P<date>\d{4}-\d{2}-\d{2}), as (?P<outcome>.+?)\.?\s*$",
)


def bitacora_section(
    bitacora: str,
    number: int,
) -> str:
    """The book's section of `BITACORA.md`: from its heading to the next heading or rule."""
    heading = f"### Paper_Trading_{number}"
    lines = bitacora.splitlines()
    starts = [
        position
        for position, line in enumerate(lines)
        if line == heading or line.startswith(f"{heading} ")
    ]

    if len(starts) != 1:
        message = f"BITACORA.md holds {len(starts)} sections headed {heading}, not one"

        raise ValueError(message)

    section = []

    for line in lines[starts[0] + 1:]:
        if line.startswith(("### ", "## ")) or line.strip() == "---":
            break

        section.append(line)

    return "\n".join(section)


def committed_bytes(
    commit: str,
    path: str,
) -> bytes:
    """A file's bytes as the commit holds them."""
    completed = subprocess.run(
        [
            "git",
            "show",
            f"{commit}:{path}",
        ],
        cwd=REPOSITORY_DIRECTORY,
        capture_output=True,
        check=False,
    )

    if completed.returncode != 0:
        message = f"{path} is not in commit {commit}"

        raise FileNotFoundError(message)

    return completed.stdout


def file_hash(
    content: bytes,
) -> str:
    """The SHA-256 of a file's bytes, the hash `FREEZE.json` and `daily_update.py` compare."""
    digest = hashlib.sha256(content)

    return digest.hexdigest()


def git_output(
    arguments: list[str],
) -> str:
    """What one git command prints, stripped; it raises when git fails."""
    completed = subprocess.run(
        ["git", *arguments],
        cwd=REPOSITORY_DIRECTORY,
        capture_output=True,
        text=True,
        check=True,
    )

    return completed.stdout.strip()


def library_versions() -> dict[str, str]:
    """The installed version of every library the book runs on, or `missing`."""
    versions = {}

    for library in LIBRARIES:
        try:
            versions[library] = importlib.metadata.version(library)
        except importlib.metadata.PackageNotFoundError:
            versions[library] = "missing"

    return versions


def main() -> int:
    """Freeze one book, after checking the tree is clean and the book is signed."""
    parser = argparse.ArgumentParser(description="Freeze a signed experiment onto paper.")
    parser.add_argument(
        "number",
        type=int,
        help="the experiment's number, N in Paper_Trading_N",
    )
    arguments = parser.parse_args()
    number = arguments.number
    book_directory = REPOSITORY_DIRECTORY / "Paper_Trading" / f"Paper_Trading_{number}"
    freeze_path = book_directory / "FREEZE.json"

    if freeze_path.exists():
        frozen_message = f"{freeze_path} exists: a book is frozen once; a new freeze is a new book"

        raise FileExistsError(frozen_message)

    changed = git_output([
        "status",
        "--porcelain",
        "--untracked-files=no",
    ])

    if changed:
        dirty_message = f"the working tree has changes to tracked files:\n{changed}"

        raise RuntimeError(dirty_message)

    commit = git_output(["rev-parse", "HEAD"])
    bitacora = committed_bytes(
        commit,
        BITACORA_PATH,
    ).decode("utf-8")
    section = bitacora_section(
        bitacora,
        number,
    )
    sign_off = read_sign_off(section)
    rule_path = f"Paper_Trading/Paper_Trading_{number}/paper_trading_{number}.py"
    rule_content = committed_bytes(
        commit,
        rule_path,
    )
    # Every input is checked before the first file is written, so a refusal leaves no half-made
    # book behind it.
    missing_on_disk = [
        disk_path
        for disk_path in FROZEN_FROM_DISK
        if not (REPOSITORY_DIRECTORY / disk_path).is_file()
    ]

    if missing_on_disk:
        missing_message = f"{missing_on_disk} missing: run Universe/universe_marimo.py first"

        raise FileNotFoundError(missing_message)

    committed = {
        path: committed_bytes(
            commit,
            path,
        )
        for path in FROZEN_FILES
    }
    from_disk = {
        disk_path: (REPOSITORY_DIRECTORY / disk_path).read_bytes()
        for disk_path in FROZEN_FROM_DISK
    }
    every_file = {
        **committed,
        **from_disk,
    }
    hashes = {}

    for path, content in every_file.items():
        write_frozen(
            book_directory / path,
            content,
        )
        hashes[path] = file_hash(content)

    shared = {
        path: file_hash((REPOSITORY_DIRECTORY / path).read_bytes())
        for path in SHARED_INPUTS
    }
    freeze = {
        "book": f"Paper_Trading_{number}",
        "commit": commit,
        "freeze_date": datetime.date.today().isoformat(),
        "frozen_files": hashes,
        "frozen_from_disk": list(FROZEN_FROM_DISK),
        "libraries": library_versions(),
        "rule": rule_path,
        "rule_hash": file_hash(rule_content),
        "shared_inputs": shared,
        "sign_off": sign_off,
    }
    freeze_text = json.dumps(
        freeze,
        indent=2,
        sort_keys=True,
    )
    freeze_path.write_text(
        f"{freeze_text}\n",
        encoding="utf-8",
        newline="\n",
    )
    report = ", ".join([
        f"froze Paper_Trading_{number} at {commit[:12]}: {len(hashes)} files",
        f"signed by {sign_off['name']} on {sign_off['date']}",
        f"as {sign_off['outcome']}",
    ])
    print(report)
    print("commit the folder and FREEZE.json; the two files from disk stay out of git")

    return 0


def read_sign_off(
    section: str,
) -> dict[str, str]:
    """
    The one sign-off line of the section, and the terms its outcome must register.

    A line that only describes the format -- inside a sentence, or with a placeholder -- does not
    start the line, so it is not read as one.  A line in backticks, or with a typographic
    apostrophe, is read as the plain line it stands for.
    """
    stripped_lines = [
        line.strip().strip("`")
        for line in section.splitlines()
    ]
    plain_lines = [
        line.replace("\u2019", "'")
        for line in stripped_lines
    ]
    matches = [
        SIGN_OFF_PATTERN.match(line)
        for line in plain_lines
        if line.startswith("Signed off by ")
    ]
    signed = [
        match
        for match in matches
        if match is not None and "<" not in match.group(0)
    ]

    if len(signed) != 1:
        message = f"the section holds {len(signed)} sign-off lines, not one: nothing is frozen"

        raise ValueError(message)

    outcome = signed[0].group("outcome")

    if outcome not in LABELS_BY_OUTCOME:
        outcome_message = f"the outcome {outcome!r} is not one that puts a book on paper"

        raise ValueError(outcome_message)

    datetime.date.fromisoformat(signed[0].group("date"))
    missing = [
        label
        for label in (*LABELS_ALWAYS, *LABELS_BY_OUTCOME[outcome])
        if f"**{label}**" not in section
    ]

    if len(missing) > 0:
        labels_message = f"the section does not register, as bold labels: {', '.join(missing)}"

        raise ValueError(labels_message)

    return {
        "date": signed[0].group("date"),
        "line": signed[0].group(0).strip(),
        "name": signed[0].group("name"),
        "outcome": outcome,
    }


def write_frozen(
    path: "pathlib.Path",
    content: bytes,
) -> None:
    """Write one frozen file, byte for byte, refusing to overwrite one already there."""
    if path.exists():
        message = f"{path} exists: a book is frozen once"

        raise FileExistsError(message)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    path.write_bytes(content)


if __name__ == "__main__":
    sys.exit(main())

# --- example: end ---
