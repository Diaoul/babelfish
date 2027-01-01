"""Replace the bundled data files with the ones their registries publish.

Print a pull request title, then its description, when a file changed.
"""

from __future__ import annotations

import re
import sys
import urllib.request
from functools import cache
from pathlib import Path
from typing import NamedTuple

DATA = Path(__file__).parent.parent / 'babelfish' / 'data'
SIL = 'https://iso639-3.sil.org/sites/iso639-3/files/downloads'
LANGUAGES = 'iso-639-3.tab'
LANGUAGE_NAMES = 'iso-639-3_Name_Index.tab'
MACROLANGUAGES = 'iso-639-3-macrolanguages.tab'
SCRIPTS = 'iso15924.txt'
REGIONS = 'un-m49.txt'
COUNTRIES = 'iso-3166-1.txt'
DEPRECATED_CODES = 'bcp47-deprecated.txt'
REGISTRY = 'https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry'
# The registry does not tell these codes, reserved or for private use, from the assigned ones
NOT_COUNTRIES = {'AA', 'AC', 'CP', 'CQ', 'DG', 'EA', 'EU', 'EZ', 'IC', 'TA', 'UN', 'ZZ'}


class Source(NamedTuple):
    standard: str
    url: str
    separator: str
    columns: int
    code: str
    name_column: int
    code_column: int = 0


SOURCES = {
    LANGUAGES: Source('ISO 639-3', f'{SIL}/{LANGUAGES}', '\t', 8, r'[a-z]{3}', 6),
    LANGUAGE_NAMES: Source('ISO 639-3 names', f'{SIL}/{LANGUAGE_NAMES}', '\t', 3, r'[a-z]{3}', 1),
    MACROLANGUAGES: Source('ISO 639-3 macrolanguages', f'{SIL}/{MACROLANGUAGES}', '\t', 3, r'[a-z]{3}', 0, 1),
    SCRIPTS: Source('ISO 15924', 'https://www.unicode.org/iso15924/iso15924.txt', ';', 7, r'[A-Z][a-z]{3}', 2),
    REGIONS: Source('UN M.49', REGISTRY, ';', 2, r'[0-9]{3}', 1),
    COUNTRIES: Source('ISO 3166-1', REGISTRY, ';', 3, r'[A-Z]{2}', 1),
    DEPRECATED_CODES: Source('BCP 47 deprecated codes', REGISTRY, ';', 2, r'[a-z]{2,3}|[A-Z]{2}', 1),
}


@cache
def download(url: str) -> bytes:
    # SIL answers 403 to urllib's default user agent
    request = urllib.request.Request(url, headers={'User-Agent': 'iso-data-updater'})  # noqa: S310
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310
        return response.read()


def extract_regions(registry: bytes) -> bytes:
    regions = re.findall(r'^Type: region\nSubtag: ([0-9]{3})\nDescription: (.+)$', registry.decode(), re.MULTILINE)
    return '\n'.join(['UN M.49 code;Region name', *map(';'.join, regions), '']).encode()


def extract_countries(registry: bytes) -> bytes:
    lines = ['ISO 3166-1 alpha-2 code;Country name;Other names']
    for record in registry.decode().split('%%\n'):
        code = re.search(r'^Type: region\nSubtag: ([A-Z]{2})$', record, re.MULTILINE)
        if code and code[1] not in NOT_COUNTRIES and '\nDeprecated: ' not in record:
            name, *others = re.findall(r'^Description: (.+)$', record, re.MULTILINE)
            lines.append(f'{code[1]};{name};{"|".join(others)}')
    return '\n'.join([*lines, '']).encode()


def extract_deprecated_codes(registry: bytes) -> bytes:
    lines = ['Deprecated code;Preferred code']
    for record in registry.decode().split('%%\n'):
        code = re.search(r'^Type: (?:language|region)\nSubtag: (.+)$', record, re.MULTILINE)
        preferred = re.search(r'^Preferred-Value: (.+)$', record, re.MULTILINE)
        if code and preferred:
            lines.append(f'{code[1]};{preferred[1]}')
    return '\n'.join([*lines, '']).encode()


def parse(filename: str, content: bytes) -> list[list[str]]:
    source = SOURCES[filename]
    lines = [line for line in content.decode().splitlines() if line.strip() and not line.startswith('#')]
    if filename != SCRIPTS:
        lines = lines[1:]
    rows = [line.split(source.separator) for line in lines]
    if any(len(row) != source.columns or not re.fullmatch(source.code, row[source.code_column]) for row in rows):
        sys.exit(f'{filename}: malformed row')
    return rows


def names(filename: str, rows: list[list[str]]) -> dict[str, str]:
    source = SOURCES[filename]
    if filename == MACROLANGUAGES:
        # The table keeps the retired rows, with another status
        rows = [row for row in rows if row[2] == 'A']
    return {row[source.code_column]: row[source.name_column].strip() for row in rows}


def describe(old: dict[str, str], new: dict[str, str]) -> list[str]:
    changes = {
        'Added': [f'- `{code}` {new[code]}' for code in sorted(new.keys() - old.keys())],
        'Retired': [f'- `{code}` {old[code]}' for code in sorted(old.keys() - new.keys())],
        'Renamed': [
            f'- `{code}` {old[code]} → {new[code]}'
            for code in sorted(old.keys() & new.keys())
            if old[code] != new[code]
        ],
    }
    return [line for heading, lines in changes.items() if lines for line in ('', f'### {heading}', '', *lines)]


def main() -> None:
    changed: dict[str, bytes] = {}
    codes: dict[str, set[str]] = {}
    body: list[str] = []
    for filename, source in SOURCES.items():
        old, new = (DATA / filename).read_bytes(), download(source.url)
        if filename == REGIONS:
            new = extract_regions(new)
        elif filename == COUNTRIES:
            new = extract_countries(new)
        elif filename == DEPRECATED_CODES:
            new = extract_deprecated_codes(new)
        old_rows, new_rows = parse(filename, old), parse(filename, new)
        if len(new_rows) < 0.95 * len(old_rows):
            sys.exit(f'{filename}: only {len(new_rows)} rows, down from {len(old_rows)}')
        old_names, new_names = names(filename, old_rows), names(filename, new_rows)
        codes[filename] = set(new_names)
        if old == new:
            continue
        changed[filename] = new
        body += ['', f'## {source.standard}', '', f'From {source.url}']
        if filename != LANGUAGE_NAMES:
            body += describe(old_names, new_names)

    if codes[LANGUAGES] != codes[LANGUAGE_NAMES]:
        sys.exit('The two ISO 639-3 tables do not list the same languages')

    if not changed:
        return
    for filename, content in changed.items():
        (DATA / filename).write_bytes(content)
    standards = ', '.join(SOURCES[filename].standard for filename in changed if filename != LANGUAGE_NAMES)
    print(f'feat: update the {standards or "ISO 639-3"} data', *body, sep='\n')


if __name__ == '__main__':
    main()
