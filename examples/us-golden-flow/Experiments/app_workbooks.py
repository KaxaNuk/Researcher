"""
Price the books a reader compares once more, one run each, so the Backtest Engine writes its
results workbook into `Backtest/` for the KaxaNuk app to import.

In plain words: the notebook prices its books in the engine's batch mode, which returns tables and
writes no workbook; the app reads a backtest only from a single run's workbook, imported with
*Backtest -> Parameters -> Import results*.  This re-prices the weight files the notebook writes
where the app lists them, each named for what the book is -- `HEADLINE_BOOKS` names them per
experiment -- at the one cost row the gate reads, with the notebook's settings, and adds no book
and no number: the workbooks hold the figures `summary.csv` holds.  Each workbook is
renamed after its cost row, so it reads apart from an earlier version's in the app.

Every experiment so far prices its books with Experiment 1's settings, so one script serves them
all, named by the experiment's folder.  Runs after that experiment's notebook, from the repository
root:

    uv run python Experiments/app_workbooks.py Experiment_1
    uv run python Experiments/app_workbooks.py Experiment_2
"""

import datetime
import os
import pathlib
import sys
import tempfile

__all__ = [
    'main',
]

CASH_RESERVE = 0.01
# The one cost row, the owner's decision of 2026-12-14 (`JOURNAL_2.md`): dollars a share on the
# unadjusted close, slippage in it.
COMMISSION_DOLLARS_PER_SHARE = 0.0075
COST_ROW = 'per_share_0075'
# The books each notebook writes where the app lists them, by the names the owner gave them on
# 2026-12-10, four an experiment on the owner's word of 2026-12-14.
HEADLINE_BOOKS = {
    'Experiment_1': (
        'golden_cross_50_200',
        'no_cross',
        'equal_weight',
        'no_sector_cap',
    ),
    'Experiment_2': (
        'golden_cross_recent_high',
        'golden_cross_50_200',
        'no_signal',
        'equal_weight',
    ),
}
# Every book fills at the close, its commission and share count on the unadjusted one.
COMMISSION_PRICE_COLUMN = 'm_close'
EXECUTION_PRICE_COLUMN = 'c_close_dividend_and_split_adjusted'
INITIAL_CAPITAL = 1_000_000
EXPERIMENTS_DIRECTORY = pathlib.Path(__file__).parent
REPOSITORY_ROOT = EXPERIMENTS_DIRECTORY.parent
WINDOW_END = datetime.date.fromisoformat('2026-10-31')
WINDOW_START = datetime.date.fromisoformat('1999-12-31')
WORKBOOK_SUFFIX = '_backtest_results.xlsx'


def main() -> int:
    """
    Price each headline book at the one cost row in a single run; 0 when every run succeeds.

    The experiment is the one argument, its folder's name under `Experiments/`, because a workbook
    written into the wrong experiment's `Backtest/` is imported by the app as that experiment's.
    """
    if len(sys.argv) != 2:
        usage_message = 'name the experiment folder, e.g. Experiment_2'

        raise SystemExit(usage_message)

    experiment_directory = EXPERIMENTS_DIRECTORY / sys.argv[1]

    if sys.argv[1] not in HEADLINE_BOOKS:
        unknown_message = f'{sys.argv[1]} names no books here; add them to HEADLINE_BOOKS'

        raise SystemExit(unknown_message)

    if not (experiment_directory / 'Portfolio').is_dir():
        missing_message = f'{experiment_directory} has no Portfolio/ folder: run its notebook first'

        raise SystemExit(missing_message)

    sys.path.insert(
        0,
        str(REPOSITORY_ROOT / 'Experiments'),
    )
    import kaxanuk.backtest_engine

    import backtest_engine

    kaxanuk.backtest_engine.load_config_env(backtest_engine.ENVIRONMENT_PATH)
    failed = []

    for portfolio_name in HEADLINE_BOOKS[sys.argv[1]]:
        configuration = backtest_engine.build_configuration(
            experiment_directory,
            WINDOW_START,
            WINDOW_END,
            INITIAL_CAPITAL,
            0.0,
            'basis_points',
            0.0,
            CASH_RESERVE,
            portfolio_name,
            execution_price_column=EXECUTION_PRICE_COLUMN,
            commission_price_column=COMMISSION_PRICE_COLUMN,
            commission_model='per_share',
            commission_dollars_per_share=COMMISSION_DOLLARS_PER_SHARE,
        )
        before = set(_workbooks(experiment_directory))
        succeeded = _run_in_scratch(
            backtest_engine,
            configuration,
            experiment_directory,
        )
        after = set(_workbooks(experiment_directory))
        written = sorted(after - before)

        if succeeded and len(written) == 1:
            renamed = _rename_after_row(
                written[0],
                portfolio_name,
            )
            print(f'{portfolio_name}, {COST_ROW}: {renamed.name}')
        else:
            print(f'{portfolio_name}, {COST_ROW}: failed')
            failed.append(portfolio_name)

    return 0 if not failed else 1


def _rename_after_row(
    workbook: pathlib.Path,
    portfolio_name: str,
) -> pathlib.Path:
    """
    The engine's workbook, renamed with its cost row after the book's name.
    """
    stamp = workbook.name.removeprefix(f'{portfolio_name}_').removesuffix(WORKBOOK_SUFFIX)
    target = workbook.with_name(f'{portfolio_name}_{COST_ROW}_{stamp}{WORKBOOK_SUFFIX}')

    return workbook.rename(target)


def _run_in_scratch(
    backtest_engine: object,
    configuration: object,
    experiment_directory: pathlib.Path,
) -> bool:
    """
    One run in a folder of its own, because the engine draws its charts into a fixed file name.
    """
    home = pathlib.Path.cwd()

    with tempfile.TemporaryDirectory() as scratch:
        os.chdir(scratch)

        try:
            result = backtest_engine.run_backtest(
                experiment_directory,
                configuration,
            )
        finally:
            os.chdir(home)

    return bool(result.success)


def _workbooks(experiment_directory: pathlib.Path) -> list[pathlib.Path]:
    """
    The engine's workbooks in `Backtest/`, top level only, as the app lists them.
    """
    directory = experiment_directory / 'Backtest'

    return sorted(directory.glob(f'*{WORKBOOK_SUFFIX}'))


if __name__ == '__main__':
    sys.exit(main())
