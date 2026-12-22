"""
Works looked up in OpenAlex, find_paper.py, with the network replaced: what each request holds, what
is listed, and the exit codes. No test reaches the network.
"""
import email.message
import io
import json
import urllib.error
import urllib.parse
import urllib.request

import pytest

import find_paper

__all__ = []


class FakeService:
    """
    Stands in for `urlopen`: each call takes the next canned answer and keeps its URL.
    """

    def __init__(
        self,
        answers: list,
    ) -> None:
        """
        The answers to give, in order: a dict as JSON, or an exception to raise.
        """
        self.answers = list(answers)
        self.urls = []

    def open(
        self,
        url: str,
        timeout: int,
    ) -> io.BytesIO:
        """
        Answer one request.
        """
        self.urls.append(url)
        answer = self.answers.pop(0)

        if isinstance(answer, Exception):

            raise answer

        body = json.dumps(answer).encode('utf-8')

        return io.BytesIO(body)


def query_of(
    url: str,
) -> dict:
    """
    A URL's query, each value once.
    """
    split = urllib.parse.urlsplit(url)

    return dict(urllib.parse.parse_qsl(split.query))


def serve(
    monkeypatch: pytest.MonkeyPatch,
    *answers: object,
) -> FakeService:
    """
    Replace the network with canned answers.
    """
    service = FakeService(answers)
    monkeypatch.setattr(
        urllib.request,
        'urlopen',
        service.open,
    )

    return service


def status(
    code: int,
) -> urllib.error.HTTPError:
    """
    An HTTP refusal.
    """
    error = urllib.error.HTTPError(
        'https://api.openalex.org',
        code,
        'no',
        email.message.Message(),
        None,
    )

    return error


def test_a_doi_is_found_and_only_it_is_sent(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    A DOI address sends the DOI alone, with the fixed fields.
    """
    service = serve(monkeypatch, work(1))

    assert find_paper.main(['https://DOI.org/10.1016/0304-405X(93)90023-5']) == 0

    split = urllib.parse.urlsplit(service.urls[0])

    assert split.netloc == 'api.openalex.org'
    assert urllib.parse.unquote(split.path) == '/works/doi:10.1016/0304-405X(93)90023-5'
    assert query_of(service.urls[0]) == {'select': find_paper.FIELDS}
    assert '1. 2001  Peña 1. Título, 1. no venue given. DOI 10.1/1. Cited by 1. No open copy listed.' in (
        capsys.readouterr().out
    )


@pytest.mark.parametrize(
    'failure',
    [
        status(429),
        urllib.error.URLError('down'),
        TimeoutError('slow'),
    ],
)
def test_a_refusal_exits_2_without_retry(
    monkeypatch: pytest.MonkeyPatch,
    failure: Exception,
) -> None:
    """
    One request only.
    """
    service = serve(monkeypatch, failure)

    assert find_paper.main(['Title']) == 2
    assert len(service.urls) == 1


def test_a_title_lists_candidates(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    A title sends itself and lists each candidate.
    """
    candidates = [
        work(1),
        work(2),
    ]
    service = serve(monkeypatch, {'results': candidates})

    assert find_paper.main(['Riesgo, señales & más']) == 0
    assert query_of(service.urls[0]) == {
        'per-page': '5',
        'search': 'Riesgo, señales & más',
        'select': find_paper.FIELDS,
    }
    assert '2. 2002' in capsys.readouterr().out


def test_cited_by_is_bounded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    The count asked for is held to fifty.
    """
    service = serve(
        monkeypatch,
        work(7),
        {'results': [work(8)]},
    )

    arguments = [
        '10.1/7',
        '--cited-by',
        '900',
    ]

    assert find_paper.main(arguments) == 0
    assert query_of(service.urls[1]) == {
        'filter': 'cites:W7',
        'per-page': '50',
        'select': find_paper.FIELDS,
        'sort': 'cited_by_count:desc',
    }


@pytest.mark.parametrize(
    ('query', 'answer'),
    [
        ('10.1/no', status(404)),
        ('Nada', {'results': []}),
    ],
)
def test_nothing_found_exits_1(
    monkeypatch: pytest.MonkeyPatch,
    query: str,
    answer: object,
) -> None:
    """
    A DOI unknown to the catalogue, or a title with no match.
    """
    serve(monkeypatch, answer)

    assert find_paper.main([query]) == 1


def test_references_are_asked_fifty_at_a_time(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    Sixty references make two requests, holding only identifiers.
    """
    cited = [
        f'https://openalex.org/W{number}'
        for number
        in range(100, 160)
    ]
    service = serve(
        monkeypatch,
        work(1, referenced_works=cited),
        {'results': [work(5), work(3)]},
        {'results': [work(4)]},
    )

    assert find_paper.main(['10.1/1', '--references']) == 0

    batches = [
        _identifiers(url)
        for url
        in service.urls[1:]
    ]

    sizes = [
        len(batch)
        for batch
        in batches
    ]

    assert sizes == [50, 10]

    output = capsys.readouterr().out

    assert 'It cites 60 works' in output
    assert output.index('Título, 3') < output.index('Título, 5')


def work(
    number: int,
    **extra: object,
) -> dict:
    """
    A work as OpenAlex writes one.
    """
    record = {
        'authorships': [{'author': {'display_name': f'Peña {number}'}}],
        'cited_by_count': number,
        'doi': f'https://doi.org/10.1/{number}',
        'id': f'https://openalex.org/W{number}',
        'open_access': {'oa_url': None},
        'primary_location': None,
        'publication_year': 2000 + number % 20,
        'title': f'Título, {number}',
    }
    record.update(extra)

    return record


def _identifiers(
    url: str,
) -> list[str]:
    """
    The identifiers one batch asked for.
    """
    asked = query_of(url)['filter']
    joined = asked.removeprefix('openalex:')

    return joined.split('|')
