"""
Time series -- step 3 of 8: how every per-security file is stored, and the one way it is read.

In plain words: every price file is a CSV, read and written with PyArrow in one schema.  It is the
format the KaxaNuk app, the Backtest Engine and a spreadsheet all read, so each folder is the one
copy of its data every reader shares, curated and refined alike.

Runs inside every stage that touches a per-security file: `Data/curator.py`, `Data/refinery.py`,
the universe and analyzer notebooks, and the experiments' seams.  Each imports it from `Data/`, a
folder rather than a package, so each puts `Data/` on the import path first.

What is expected here:

- One schema for every file: the date as `date32`, every other numeric column as `float64`, and a
  text column -- an identifier, a `current_*` classification -- kept as text.  The Data Curator can
  write a provider's prices as decimals whose precision changes from file to file, and its volume
  as integers; read as they come, two files would not stack, and the engine and pandas would each
  read them their own way.  So every file the Curator writes is rewritten in the shared schema
  before anything reads it.  A decimal cast to `float64` is the same number a CSV of it parsed to.
- One place that names a file and its format, `<identifier>.csv`, so no caller says which it reads.
- Read only the columns asked for, checked against the CSV's header first.  A file
  of eighteen columns read for two is the difference between a step that loads a quarter of a
  century in seconds and one that loads it in minutes.  A caller stacking many files stacks them as
  Arrow tables and converts to pandas once.
- Name a missing column in the error, before anything is read.

It produces nothing of its own: it is how `Data/Curator/Time_Series/` and
`Data/Refinery/Time_Series/` are written and read.

It prevents two stages reading the same file two ways, two copies of the same prices in two
formats, and a step that parses every column to use two.
"""
