"""
Open a strategy's experiment or its next attempt, keep the list of trials, and compare two runs.

No subcommand computes a performance figure: a Sharpe is copied, as written, from the file the
engine's run wrote.  `new`, `attempt` and `add` print what they would do and change nothing until
`--write`.

Usage:
    uv run --no-project python experiment.py new <strategy> <N> [--write]
    uv run --no-project python experiment.py attempt <strategy> <N> --name <short-name> [--write]
    uv run --no-project python experiment.py trials <strategy>
    uv run --no-project python experiment.py add <strategy> <N> --attempt <short-name> --from <summary.csv>
        [--row <words>] [--write]
    uv run --no-project python experiment.py mentions <strategy> <count>
    uv run --no-project python experiment.py compare <folder A> <folder B>

`new` writes `Experiments/Experiment_N/` from the blank documents and notebook, never over a folder
that is there, and names the notebook's lines to rewrite by hand.  `attempt` tags the saved version
as `experiment-N-<short-name>` and moves the outputs to `Data/Curator/_history/`; nothing is deleted.
`add` appends to `Experiments/trials.csv`, which is never rewritten.  `trials` counts them,
`mentions` lists the lines that state a count, and `compare` checks two folders' `.csv` files byte
for byte.

The blanks are read from the `references/` folder of the skill this script sits in, or else from the
`experiment-lifecycle` skill's beside it.

Exit code 0 when the subcommand did, or would do, what was asked; 1 when it refuses, the reason on
the error stream, and when `compare` finds a difference; 2 for a command line it cannot read.
"""
import argparse
import collections
import csv
import datetime
import hashlib
import pathlib
import re
import shutil
import subprocess
import sys

__all__ = [
    'Refusal',
    'add',
    'attempt',
    'compare',
    'find_blanks_folder',
    'main',
    'mentions',
    'new',
    'trials',
]

# Each blank document and notebook, and the name it takes in an experiment's folder.
BLANKS = {
    'blueprint-template.md': 'BLUEPRINT_{number}.md',
    'experiment-notebook_marimo.py': 'experiment_{number}_marimo.py',
    'findings-template.md': 'FINDINGS_{number}.md',
    'journal-template.md': 'JOURNAL_{number}.md',
}
NOTEBOOK_BLANK = 'experiment-notebook_marimo.py'
# Where the blanks are: this skill's own folder first, then the experiment-lifecycle skill's.
SCRIPT_PATH = pathlib.Path(__file__).resolve()
OWN_BLANKS_FOLDER = SCRIPT_PATH.parents[1] / 'references'
SHARED_BLANKS_FOLDER = SCRIPT_PATH.parents[2] / 'experiment-lifecycle' / 'references'
# The folders `mentions` does not read: the library, the data and what is installed.
FOLDERS_NOT_SEARCHED = frozenset({
    'Bibliotheca',
    'Data',
    'Provider_Cache',
    'node_modules',
})
# How the notebook blank speaks of Experiment 1.  The paragraph that opens with these words is about
# Experiment 1 alone, so it is left as it is for a person to rewrite.
FIRST_EXPERIMENT_MENTION = re.compile(r'Experiment 1(?!\d)')
FIRST_EXPERIMENT_OPENING = 'Experiment 1 is '
FIRST_EXPERIMENT_TITLE = re.compile(r'^(?P<indent>[ \t]*)# Experiment 1 .*$')
# A file or folder of Experiment 1 as the notebook names its own; the benchmark was chosen once, in
# Experiment 1's journal, so that mention stays.
NOTEBOOK_OWN_NAME = re.compile(r'(?P<stem>BLUEPRINT|JOURNAL|FINDINGS|Experiment|experiment)(?P<joint>[_-])1(?!\d|\.md` chose)')
DOCUMENT_OWN_NAME = re.compile(r'(?P<stem>BLUEPRINT|JOURNAL|FINDINGS)_N\b')
ATTEMPT_NAME = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
OUTPUT_FOLDERS = (
    'Attribution',
    'Backtest',
    'Portfolio',
)
# The subcommands that take a strategy's folder, and those that also take a number and `--write`.
STRATEGY_COMMANDS = (
    'add',
    'attempt',
    'mentions',
    'new',
    'trials',
)
NUMBERED_COMMANDS = (
    'add',
    'attempt',
    'new',
)
TRIAL_COLUMNS = (
    'trial',
    'date',
    'experiment',
    'attempt',
    'book',
    'sharpe',
    'source',
)


class Refusal(Exception):
    """
    Why a subcommand does nothing, in words the owner reads.
    """


def add(
    options: argparse.Namespace,
) -> int:
    """
    Append to the trials each book of a run's table that is not kept yet, with the Sharpe as written.
    """
    root = options.strategy
    path = _trials_path(root)
    rows = _read_trials(path)
    source = options.source.resolve()
    resolved_root = root.resolve()

    if not source.is_relative_to(resolved_root):
        message = 'the file must be inside the strategy: a figure is copied from the run that wrote it'

        raise Refusal(message)

    if not source.is_file():
        missing_source = f'{source} does not exist'

        raise Refusal(missing_source)

    shown = source.relative_to(resolved_root).as_posix()
    table = _read_table(source)
    fresh = _fresh_trials(
        table,
        rows,
        options,
        shown,
    )
    verb = 'add' if options.write else 'would add'

    for row in fresh:
        sharpe = row['sharpe'] or 'none written'
        print(f'{verb}: trial {row["trial"]}, {row["book"]}, Sharpe {sharpe}')

    total = len(rows) + len(fresh)
    print(f'{len(rows)} trials before, {total} after')

    if options.write and fresh:
        _append_trials(
            path,
            fresh,
        )

    return 0


def attempt(
    options: argparse.Namespace,
) -> int:
    """
    Tag the saved version of an attempt and move its outputs aside, leaving clean folders to run in.
    """
    root = options.strategy
    number = options.number
    name = options.name
    target = _experiment_folder(
        root,
        number,
    )
    tag = f'experiment-{number}-{name}'
    archive = root / 'Data' / 'Curator' / '_history' / f'experiment_{number}_{name}'
    _check_attempt(
        root,
        target,
        name,
        tag,
        archive,
    )
    moves = _planned_moves(
        target,
        archive,
    )
    tag_verb = 'tag' if options.write else 'would tag'
    move_verb = 'move' if options.write else 'would move'
    print(f'{tag_verb}: {tag}, the version saved now')

    for source, destination in moves.items():
        shown_source = source.relative_to(root)
        shown_destination = destination.relative_to(root)
        print(f'{move_verb}: {shown_source} -> {shown_destination}')

    if not moves:
        print('the output folders are empty already')

    if not options.write:

        return 0

    tagged = _git(
        root,
        'tag',
        '-a',
        tag,
        '-m',
        f'Experiment {number}: {name}, as it stood',
    )

    if tagged.returncode:
        message = f'the tag could not be made, and nothing was moved: {tagged.stderr.strip()}'

        raise Refusal(message)

    for source, destination in moves.items():
        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        shutil.move(
            source,
            destination,
        )

    return 0


def compare(
    options: argparse.Namespace,
) -> int:
    """
    Compare two folders' `.csv` files byte for byte: 0 when they are the same, else 1.

    A workbook holds the time it was written, so workbooks are only counted.
    """
    first = _digests(
        options.first,
        '.csv',
    )
    second = _digests(
        options.second,
        '.csv',
    )

    if not first or not second:
        message = 'one of the folders has no .csv file: nothing was compared'

        raise Refusal(message)

    in_both = first.keys() & second.keys()
    missing_from_second = first.keys() - second.keys()
    missing_from_first = second.keys() - first.keys()
    only_first = sorted(missing_from_second)
    only_second = sorted(missing_from_first)
    different = sorted(
        name
        for name
        in in_both
        if first[name] != second[name]
    )
    findings = {
        'only in the first': only_first,
        'only in the second': only_second,
        'different': different,
    }

    for title, names in findings.items():
        for name in names:
            print(f'{title}: {name}')

    first_books = _digests(
        options.first,
        '.xlsx',
    )
    second_books = _digests(
        options.second,
        '.xlsx',
    )
    workbooks = len(first_books) + len(second_books)
    same = len(in_both) - len(different)
    alone = len(only_first) + len(only_second)
    summary = ' '.join([
        f'{same} .csv files the same, byte for byte; {len(different)} different;',
        f'{alone} in one folder only; {workbooks} workbooks not compared',
    ])
    print(summary)
    exit_code = 1 if different or alone else 0

    return exit_code


def find_blanks_folder() -> pathlib.Path:
    """
    The folder that holds every blank: this skill's `references/`, or else experiment-lifecycle's.
    """
    folders = [
        OWN_BLANKS_FOLDER,
        SHARED_BLANKS_FOLDER,
    ]

    for folder in folders:
        holds_all = all(
            (folder / blank).is_file()
            for blank
            in BLANKS
        )

        if holds_all:

            return folder

    looked_in = ' or '.join(
        str(folder)
        for folder
        in folders
    )
    message = f'the blanks {", ".join(BLANKS)} are not all in {looked_in}. Update the KaxaNuk Researcher package'

    raise Refusal(message)


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Parse the command line and run the subcommand it names.
    """
    for console_stream in (sys.stdout, sys.stderr):
        if hasattr(console_stream, 'reconfigure'):
            console_stream.reconfigure(
                encoding='utf-8',
                errors='replace',
            )

    parser = _build_parser()
    options = parser.parse_args(arguments)

    try:
        exit_code = options.action(options)
    except Refusal as refusal:
        print(
            refusal,
            file=sys.stderr,
        )

        return 1

    return exit_code


def mentions(
    options: argparse.Namespace,
) -> int:
    """
    List every line of the documents and code that states a count, so each is read and none guessed.
    """
    root = options.strategy

    if not root.is_dir():
        message = f'{root} is not a folder'

        raise Refusal(message)

    stated = re.compile(rf'(?<![\d.,]){options.count}(?!\d|[.,]\d)')
    lines = [
        line
        for path
        in _searched_files(root)
        for line
        in _lines_that_state(
            path,
            root,
            stated,
        )
    ]

    for line in lines:
        print(line)

    summary = ' '.join([
        f'{len(lines)} lines hold {options.count}.',
        "A journal's lines and a table's earlier rows are history, and stay.",
        'A count written in words is not found',
    ])
    print(summary)

    return 0


def new(
    options: argparse.Namespace,
) -> int:
    """
    Write an experiment's folder from the blanks, and name the lines a person must rewrite.
    """
    root = options.strategy
    number = options.number
    target = _experiment_folder(
        root,
        number,
    )
    _check_new(
        root,
        number,
        target,
    )
    blanks_folder = find_blanks_folder()
    verb = 'write' if options.write else 'would write'

    for pattern in BLANKS.values():
        print(f'{verb}: {target / pattern.format(number=number)}')

    for folder in OUTPUT_FOLDERS:
        print(f'{verb}: {target / folder / ".gitkeep"}')

    if not options.write:

        return 0

    target.mkdir()

    for blank, pattern in BLANKS.items():
        text = (blanks_folder / blank).read_text(encoding='utf-8')
        numbered = (
            _number_notebook(
                text,
                number,
            )
            if blank == NOTEBOOK_BLANK
            else _number_document(
                text,
                number,
            )
        )
        (target / pattern.format(number=number)).write_text(
            numbered,
            encoding='utf-8',
            newline='\n',
        )

    for folder in OUTPUT_FOLDERS:
        (target / folder).mkdir()
        (target / folder / '.gitkeep').touch()

    notebook = target / BLANKS[NOTEBOOK_BLANK].format(number=number)
    _print_lines_to_rewrite(notebook)

    return 0


def trials(
    options: argparse.Namespace,
) -> int:
    """
    Print how many trials are kept, how many have no Sharpe, and the count of each attempt.
    """
    path = _trials_path(options.strategy)
    rows = _read_trials(path)

    if not rows:
        print(f'no trials kept yet in {path}')

        return 0

    without = sum(
        1
        for row
        in rows
        if not row['sharpe']
    )
    print(f'{len(rows)} trials in {path}; {without} with no Sharpe')
    counts = collections.Counter(
        f'Experiment {row["experiment"]}, {row["attempt"]}'
        for row
        in rows
    )

    for label, count in counts.items():
        print(f'  {label}: {count}')

    return 0


def _append_trials(
    path: pathlib.Path,
    fresh: list[dict],
) -> None:
    """
    Add rows at the end of the trials file, writing its header when it has none yet.

    A last line a hand edit left unfinished is closed first, so no row is joined to it.
    """
    kept = path.read_bytes() if path.is_file() else b''

    with path.open(
        'a',
        encoding='utf-8',
        newline='',
    ) as stream:
        writer = csv.DictWriter(
            stream,
            TRIAL_COLUMNS,
            lineterminator='\n',
        )

        if not kept:
            writer.writeheader()
        elif not kept.endswith(b'\n'):
            stream.write('\n')

        writer.writerows(fresh)


def _build_parser() -> argparse.ArgumentParser:
    """
    The command line: one subcommand each, with its folders and options.
    """
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = parser.add_subparsers(
        dest='command',
        required=True,
    )
    parsers = {}
    actions = {
        'new': new,
        'attempt': attempt,
        'trials': trials,
        'add': add,
        'mentions': mentions,
        'compare': compare,
    }

    for name, action in actions.items():
        parsers[name] = commands.add_parser(name)
        parsers[name].set_defaults(action=action)

    for name in STRATEGY_COMMANDS:
        parsers[name].add_argument(
            'strategy',
            type=pathlib.Path,
        )

    for name in NUMBERED_COMMANDS:
        parsers[name].add_argument(
            'number',
            type=int,
        )
        parsers[name].add_argument(
            '--write',
            action='store_true',
        )

    parsers['attempt'].add_argument(
        '--name',
        required=True,
    )
    parsers['add'].add_argument(
        '--attempt',
        required=True,
    )
    parsers['add'].add_argument(
        '--from',
        dest='source',
        type=pathlib.Path,
        required=True,
    )
    parsers['add'].add_argument(
        '--row',
        help='only the rows whose label holds these words, such as the cost row the gate reads',
    )
    parsers['mentions'].add_argument(
        'count',
        type=int,
    )
    parsers['compare'].add_argument(
        'first',
        type=pathlib.Path,
    )
    parsers['compare'].add_argument(
        'second',
        type=pathlib.Path,
    )

    return parser


def _check_attempt(
    root: pathlib.Path,
    target: pathlib.Path,
    name: str,
    tag: str,
    archive: pathlib.Path,
) -> None:
    """
    Refuse an attempt that cannot be tagged and set aside whole.
    """
    if not target.is_dir():
        message = f'{target} does not exist'

        raise Refusal(message)

    if ATTEMPT_NAME.fullmatch(name) is None:
        bad_name = 'the name is lowercase words joined by hyphens, such as recent-high'

        raise Refusal(bad_name)

    status = _git(
        root,
        'status',
        '--porcelain',
    )

    if status.returncode:
        no_versions = f'{root} keeps no saved versions, so an attempt cannot be tagged'

        raise Refusal(no_versions)

    changed = status.stdout.strip()

    if changed:
        unsaved = f'something is not saved yet; save it first, so the tag holds the attempt as it stood:\n{changed}'

        raise Refusal(unsaved)

    existing = _git(
        root,
        'rev-parse',
        '-q',
        '--verify',
        f'refs/tags/{tag}',
    )

    if existing.returncode == 0:
        tag_taken = f'the tag {tag} exists already'

        raise Refusal(tag_taken)

    if archive.exists():
        archive_taken = f'{archive} exists already'

        raise Refusal(archive_taken)

    ignored = _git(
        root,
        'check-ignore',
        '-q',
        str(archive / 'x.csv'),
    )

    if ignored.returncode:
        not_ignored = ' '.join([
            'Data/Curator/_history/ is not in .gitignore, so the old outputs would be saved as a version.',
            'Add that line first',
        ])

        raise Refusal(not_ignored)


def _check_new(
    root: pathlib.Path,
    number: int,
    target: pathlib.Path,
) -> None:
    """
    Refuse a new experiment outside a strategy, over one that is there, or past the next number.
    """
    if not (root / 'Experiments').is_dir():
        message = f'{root} has no Experiments/ folder: it is not a strategy made from the template'

        raise Refusal(message)

    if target.exists():
        target_taken = f'{target} exists already: nothing was touched. Experiment 1 comes with the template'

        raise Refusal(target_taken)

    previous = _experiment_folder(
        root,
        number - 1,
    )

    if number > 1 and not previous.is_dir():
        number_skipped = f'Experiment {number - 1} does not exist yet: the next one is not {number}'

        raise Refusal(number_skipped)


def _digest(
    path: pathlib.Path,
) -> str:
    """
    The SHA-256 of one file's bytes.
    """
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()

    return digest


def _digests(
    folder: pathlib.Path,
    suffix: str,
) -> dict[str, str]:
    """
    The SHA-256 of each file with a suffix under a folder, by its path from it, caches left aside.
    """
    digests = {
        path.relative_to(folder).as_posix():
            _digest(path)
        for path
        in sorted(folder.rglob('*'))
        if path.is_file()
        and path.suffix == suffix
        and 'cache' not in path.relative_to(folder).parts
    }

    return digests


def _experiment_folder(
    root: pathlib.Path,
    number: int,
) -> pathlib.Path:
    """
    Where a strategy keeps one experiment.
    """
    folder = root / 'Experiments' / f'Experiment_{number}'

    return folder


def _first_experiment_paragraph(
    lines: list[str],
) -> set[int]:
    """
    The positions of the lines in each paragraph that opens by saying what Experiment 1 is.
    """
    positions = set()
    inside = set()

    for position, line in enumerate(lines):
        stripped = line.strip()

        if not stripped:
            inside.clear()
        elif stripped.startswith(FIRST_EXPERIMENT_OPENING):
            inside.add(position)
        elif inside:
            inside.add(position)

        positions.update(inside)

    return positions


def _fresh_trials(
    table: list[dict],
    rows: list[dict],
    options: argparse.Namespace,
    shown: str,
) -> list[dict]:
    """
    The rows to append: one per book of the run's table that is not kept with the same Sharpe.

    A label reads "book, cost row": the words after the comma are a cost row or a window, and add no
    trial.
    """
    columns = list(table[0])
    sharpe_columns = [
        column
        for column
        in columns
        if column.strip().lower() == 'sharpe'
    ]

    if len(sharpe_columns) != 1:
        message = f'one column named Sharpe is needed; {shown} has: {", ".join(columns)}'

        raise Refusal(message)

    chosen = [
        line
        for line
        in table
        if not options.row
        or options.row.lower() in (line[columns[0]] or '').lower()
    ]

    if not chosen:
        no_row = f"no row of {shown} holds '{options.row}'"

        raise Refusal(no_row)

    known = {
        f'{row["experiment"]}|{row["attempt"]}|{row["book"]}|{row["sharpe"]}'
        for row
        in rows
    }
    fresh = []
    seen = set()

    for line in chosen:
        label = (line[columns[0]] or '').strip()
        sharpe = (line[sharpe_columns[0]] or '').strip()
        book = label.split(',')[0].strip()

        if not book:
            continue

        if book in seen:
            print(f'not counted, another row of the same book: {label}')
            continue

        seen.add(book)

        if f'{options.number}|{options.attempt}|{book}|{sharpe}' in known:
            print(f'kept already, the same Sharpe: {label}')
            continue

        fresh.append({
            'trial': len(rows) + len(fresh) + 1,
            'date': datetime.date.today().isoformat(),
            'experiment': options.number,
            'attempt': options.attempt,
            'book': book,
            'sharpe': sharpe,
            'source': f'{shown}: {label}',
        })

    return fresh


def _git(
    root: pathlib.Path,
    *arguments: str,
) -> subprocess.CompletedProcess:
    """
    Run one git command in the strategy and give back what git answered.
    """
    command = [
        'git',
        '-C',
        str(root),
        *arguments,
    ]

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            encoding='utf-8',
            errors='replace',
            check=False,
        )
    except FileNotFoundError as exception:
        message = 'git was not found on this computer; install it first'

        raise Refusal(message) from exception

    return completed


def _lines_that_state(
    path: pathlib.Path,
    root: pathlib.Path,
    stated: re.Pattern,
) -> list[str]:
    """
    The lines of one file that hold the count, each with the file's path and the line's number.
    """
    text = path.read_text(
        encoding='utf-8',
        errors='replace',
    )
    shown = path.relative_to(root).as_posix()
    lines = [
        f'{shown}:{line_number}: {line.strip()[:150]}'
        for line_number, line
        in enumerate(
            text.splitlines(),
            1,
        )
        if stated.search(line)
    ]

    return lines


def _number_document(
    text: str,
    number: int,
) -> str:
    """
    A blank document for Experiment N: its own file names and title numbered, Experiment 1's kept.
    """
    named = DOCUMENT_OWN_NAME.sub(
        rf'\g<stem>_{number}',
        text,
    )
    numbered = named.replace(
        'Experiment N',
        f'Experiment {number}',
    )

    return numbered


def _number_notebook(
    text: str,
    number: int,
) -> str:
    """
    The notebook blank, which is Experiment 1's, for Experiment N.

    Its title and every name of its own take the number; the paragraph on what Experiment 1 is stays
    word for word.
    """
    lines = text.split('\n')
    kept = _first_experiment_paragraph(lines)
    numbered_lines = [
        line if position in kept else _number_notebook_line(
            line,
            number,
        )
        for position, line
        in enumerate(lines)
    ]
    numbered = '\n'.join(numbered_lines)

    return numbered


def _number_notebook_line(
    line: str,
    number: int,
) -> str:
    """
    One line of the notebook blank, numbered.
    """
    titled = FIRST_EXPERIMENT_TITLE.sub(
        rf'\g<indent># Experiment {number}',
        line,
    )
    numbered = NOTEBOOK_OWN_NAME.sub(
        rf'\g<stem>\g<joint>{number}',
        titled,
    )

    return numbered


def _planned_moves(
    target: pathlib.Path,
    archive: pathlib.Path,
) -> dict[pathlib.Path, pathlib.Path]:
    """
    Each output of an experiment and where it goes, every `.gitkeep` staying.
    """
    moves = {
        item: archive / part / item.name
        for part
        in OUTPUT_FOLDERS
        if (target / part).is_dir()
        for item
        in sorted((target / part).iterdir())
        if item.name != '.gitkeep'
    }

    return moves


def _print_lines_to_rewrite(
    notebook: pathlib.Path,
) -> None:
    """
    Name each line of a new notebook that still speaks of Experiment 1, for a person to rewrite.
    """
    lines = notebook.read_text(encoding='utf-8').split('\n')
    paragraph = _first_experiment_paragraph(lines)

    for position, line in enumerate(lines):
        if position in paragraph or FIRST_EXPERIMENT_MENTION.search(line):
            text = line.strip()[:110]
            print(f'to rewrite by hand, it speaks of Experiment 1: {notebook.name}:{position + 1}: {text}')


def _read_table(
    source: pathlib.Path,
) -> list[dict]:
    """
    The rows of the table a run wrote.
    """
    with source.open(
        encoding='utf-8-sig',
        newline='',
    ) as stream:
        table = list(csv.DictReader(stream))

    if not table:
        message = f'{source} has no rows'

        raise Refusal(message)

    return table


def _read_trials(
    path: pathlib.Path,
) -> list[dict]:
    """
    The trials kept so far, none when the file is not there yet.
    """
    if not path.is_file():

        return []

    with path.open(
        encoding='utf-8-sig',
        newline='',
    ) as stream:
        rows = list(csv.DictReader(stream))

    return rows


def _searched_files(
    root: pathlib.Path,
) -> list[pathlib.Path]:
    """
    The Markdown and Python files of a strategy, hidden folders and those not searched left aside.
    """
    files = [
        path
        for path
        in sorted(root.rglob('*'))
        if path.suffix in {'.md', '.py'}
        and path.is_file()
        and not any(
            part in FOLDERS_NOT_SEARCHED or part.startswith(('.', '__'))
            for part
            in path.relative_to(root).parts[:-1]
        )
    ]

    return files


def _trials_path(
    root: pathlib.Path,
) -> pathlib.Path:
    """
    Where a strategy keeps its list of trials.
    """
    path = root / 'Experiments' / 'trials.csv'

    return path


if __name__ == '__main__':
    sys.exit(main())
