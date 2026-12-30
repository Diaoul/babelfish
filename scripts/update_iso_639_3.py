"""Replace the bundled ISO 639-3 tables with the ones SIL publishes.

Print a pull request title, then its description, when a table changed.
"""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

DATA = Path(__file__).parent.parent / 'babelfish' / 'data'
URL = 'https://iso639-3.sil.org/sites/iso639-3/files/downloads'
CODES = 'iso-639-3.tab'
NAMES = 'iso-639-3_Name_Index.tab'
HEADERS = {
    CODES: ['Id', 'Part2b', 'Part2t', 'Part1', 'Scope', 'Language_Type', 'Ref_Name', 'Comment'],
    NAMES: ['Id', 'Print_Name', 'Inverted_Name'],
}

Rows = list[list[str]]


def download(filename: str) -> bytes:
    # SIL answers 403 to urllib's default user agent
    request = urllib.request.Request(f'{URL}/{filename}', headers={'User-Agent': 'iso-639-3-updater'})  # noqa: S310
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310
        return response.read()


def parse(content: bytes) -> Rows:
    return [line.split('\t') for line in content.decode('utf-8').splitlines()]


def check(filename: str, old: Rows, new: Rows) -> None:
    header = HEADERS[filename]
    if not new or new[0] != header:
        sys.exit(f'{filename}: unexpected header')
    if any(len(row) != len(header) or len(row[0]) != 3 for row in new[1:]):
        sys.exit(f'{filename}: malformed row')
    if len(new) < 0.95 * len(old):
        sys.exit(f'{filename}: only {len(new)} rows, down from {len(old)}')


def describe(old: Rows, new: Rows) -> tuple[str, list[str]]:
    old_names = {row[0]: row[6] for row in old[1:]}
    new_names = {row[0]: row[6] for row in new[1:]}
    added = [f'- `{code}` {new_names[code]}' for code in sorted(new_names.keys() - old_names.keys())]
    retired = [f'- `{code}` {old_names[code]}' for code in sorted(old_names.keys() - new_names.keys())]
    renamed = [
        f'- `{code}` {old_names[code]} → {new_names[code]}'
        for code in sorted(old_names.keys() & new_names.keys())
        if old_names[code] != new_names[code]
    ]
    title = f'feat{"!" if retired else ""}: update the ISO 639-3 data'
    body = [f'Update the tables from [SIL]({URL.partition("/sites")[0]}/code_tables/download_tables).']
    for heading, lines in (('Added', added), ('Retired', retired), ('Renamed', renamed)):
        if lines:
            body += ['', f'### {heading}', '', *lines]
    return title, body


def main() -> None:
    tables = {}
    for filename in HEADERS:
        old, new = (DATA / filename).read_bytes(), download(filename)
        check(filename, parse(old), parse(new))
        tables[filename] = (old, new)

    codes, names = ({row[0] for row in parse(new)} for _, new in tables.values())
    if codes != names:
        sys.exit('The two tables do not list the same languages')

    if all(old == new for old, new in tables.values()):
        return
    for filename, (_, new) in tables.items():
        (DATA / filename).write_bytes(new)
    title, body = describe(*map(parse, tables[CODES]))
    print(title, *body, sep='\n')


if __name__ == '__main__':
    main()
