"""
Look a published work up in OpenAlex, by DOI or by title, and list what it cites and what cites it.

    uv run --no-project python -I find_paper.py "Common risk factors in the returns on stocks and bonds"
    uv run --no-project python -I find_paper.py 10.1016/0304-405X(93)90023-5
    uv run --no-project python -I find_paper.py TITLE_OR_DOI --references     the works it cites
    uv run --no-project python -I find_paper.py TITLE_OR_DOI --cited-by 10    most cited works citing it

It sends one thing out: the DOI or the title given, and, for the two lists, the identifiers OpenAlex
answered with. No key, no e-mail, no file of the library. It identifies itself with Python's own
default user agent. The metadata is CC0 (OpenAlex).

A title returns up to five candidates, the first being OpenAlex's best match: check the authors and
the year before calling a work found. The two lists follow the first match.

Exit codes: 0 found · 1 nothing found · 2 the service refused or could not be reached, never
retried; also a command line it cannot read.
It needs only the standard library, and writes nothing.
"""
import argparse
import http.client
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

__all__ = [
    'main',
]

API = 'https://api.openalex.org/works'
BATCH_SIZE = 50
FIELDS = ','.join([
    'id',
    'doi',
    'title',
    'publication_year',
    'authorships',
    'primary_location',
    'cited_by_count',
    'referenced_works',
    'open_access',
])


class ServiceRefused(Exception):
    """
    OpenAlex refused, or could not be reached; the run stops without trying again.
    """


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Find the work, print the candidates, and the lists asked for.
    """
    _configure_console()
    parsed = _build_parser().parse_args(arguments)

    try:
        exit_code = _report(parsed)
    except ServiceRefused as refusal:
        print(refusal, file=sys.stderr)

        return 2

    return exit_code


def _build_parser() -> argparse.ArgumentParser:
    """
    The command line: the DOI or title, and the lists wanted.
    """
    parser = argparse.ArgumentParser(
        prog='find_paper.py',
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        'query',
        help='a DOI or a title',
    )
    parser.add_argument(
        '--references',
        action='store_true',
        help='list the works the first match cites',
    )
    parser.add_argument(
        '--cited-by',
        type=int,
        metavar='N',
        help='list the N most cited works citing the first match, 50 at most',
    )

    return parser


def _configure_console() -> None:
    """
    Print UTF-8 whatever the console's code page, `python -I` included.
    """
    for console_stream in (sys.stdout, sys.stderr):
        try:
            console_stream.reconfigure(
                encoding='utf-8',
                errors='replace',
            )
        except (AttributeError, ValueError):
            pass


def _find(
    query: str,
) -> list[dict]:
    """
    The work a DOI names, or up to five works a title matches.
    """
    lowered = query.lower()

    if lowered.startswith('10.') or 'doi.org/' in lowered:
        doi = re.split(
            r'doi\.org/',
            query,
            flags=re.IGNORECASE,
        )[-1]
        quoted_doi = urllib.parse.quote(
            doi,
            safe='/',
        )
        work = _get(f'{API}/doi:{quoted_doi}?select={FIELDS}')
        named = [work] if work else []

        return named

    quoted_title = urllib.parse.quote(query)
    found = _get(f'{API}?search={quoted_title}&per-page=5&select={FIELDS}')
    matches = (found or {}).get('results', [])

    return matches


def _get(
    url: str,
) -> dict | None:
    """
    What OpenAlex answers to one request; None for a work it does not hold.
    """
    try:
        with urllib.request.urlopen(url, timeout=20) as response:
            answer = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:

            return None

        refused = f'OpenAlex answered {error.code}: not retried. Try later, or look the work up by hand.'

        raise ServiceRefused(refused) from error
    except (
        OSError,
        ValueError,
        http.client.HTTPException,
    ) as error:
        reason = getattr(
            error,
            'reason',
            error,
        )
        unreachable = f'OpenAlex could not be reached: {reason}'

        raise ServiceRefused(unreachable) from error

    return answer


def _line(
    work: dict,
) -> str:
    """
    One work as one line: year, authors, title, venue, DOI, citations and any open copy.
    """
    authors = [
        authorship['author']['display_name']
        for authorship
        in work.get('authorships', [])
    ]
    more = ' et al.' if len(authors) > 4 else ''
    names = ', '.join(authors[:4]) + more
    location = work.get('primary_location') or {}
    source = location.get('source') or {}
    venue = source.get('display_name') or 'no venue given'
    address = work.get('doi') or 'no DOI'
    doi = address.replace('https://doi.org/', '')
    access = work.get('open_access') or {}
    without_copy = ' No open copy listed.' if access else ''
    opened = f' Open copy: {access["oa_url"]}' if access.get('oa_url') else without_copy
    parts = [
        f'{work.get("publication_year")}  {names}.',
        f'{work.get("title")}.',
        f'{venue}.',
        f'DOI {doi}.',
        f'Cited by {work.get("cited_by_count")}.{opened}',
    ]
    line = ' '.join(parts)

    return line


def _print_cited_by(
    identifier: str,
    wanted: int,
) -> None:
    """
    The most cited works citing one work, between 1 and 50 of them.
    """
    bounded = min(wanted, BATCH_SIZE)
    count = max(1, bounded)
    batch = _get(f'{API}?filter=cites:{identifier}&sort=cited_by_count:desc&per-page={count}&select={FIELDS}')
    print(f'\nThe {count} most cited works citing it:')

    for work in (batch or {}).get('results', []):
        print(f'  - {_line(work)}')


def _print_references(
    work: dict,
) -> None:
    """
    The works one work cites, asked for fifty at a time, each batch listed oldest first.
    """
    cited = [
        address.rsplit('/', 1)[-1]
        for address
        in work.get('referenced_works', [])
    ]
    print(f'\nIt cites {len(cited)} works OpenAlex knows:')

    starts = range(
        0,
        len(cited),
        BATCH_SIZE,
    )

    for start in starts:
        joined = '|'.join(cited[start:start + BATCH_SIZE])
        batch = _get(f'{API}?filter=openalex:{joined}&per-page={BATCH_SIZE}&select={FIELDS}')
        results = (batch or {}).get('results', [])

        for reference in sorted(results, key=_year):
            print(f'  - {_line(reference)}')


def _report(
    parsed: argparse.Namespace,
) -> int:
    """
    Print what was found and what was asked about it.
    """
    works = _find(parsed.query)

    if not works:
        print('Nothing found in OpenAlex. That is not proof the work does not exist.')

        return 1

    for number, work in enumerate(works, 1):
        print(f'{number}. {_line(work)}')

    first = works[0]

    if parsed.references:
        _print_references(first)

    if parsed.cited_by:
        _print_cited_by(
            first['id'].rsplit('/', 1)[-1],
            parsed.cited_by,
        )

    return 0


def _year(
    work: dict,
) -> int:
    """
    The year a work is sorted by, 0 when it has none.
    """
    year = work.get('publication_year') or 0

    return year


if __name__ == '__main__':
    sys.exit(main())
