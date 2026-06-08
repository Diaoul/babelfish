#!/usr/bin/env python3
# Copyright (c) 2013 the BabelFish authors. All rights reserved.
# Use of this source code is governed by the 3-clause BSD license
# that can be found in the LICENSE file.
#
"""Refresh the bundled ISO 639-3 tables from SIL and update the test counts.

Downloads the current SIL code tables, rewrites the bundled data files in
their existing on-disk format (same header, CRLF line endings, no trailing
newline) so the diff is limited to real data changes, then patches the
hard-coded count/set assertions in the test suite to match the new data.

Run by ``.github/workflows/update-iso-data.yml`` on a schedule; it is a no-op
(no file changes) when SIL has not published anything new.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'babelfish' / 'data'
TESTS = ROOT / 'tests'

# A descriptive User-Agent is required: SIL returns 403 to the default urllib one.
USER_AGENT = 'babelfish-data-updater (+https://github.com/Diaoul/babelfish)'

SIL_BASE = 'https://iso639-3.sil.org/sites/iso639-3/files/downloads/'

#: Bundled file -> (SIL filename, number of tab-separated columns)
SOURCES = {
    'iso-639-3.tab': ('iso-639-3.tab', 8),
    'iso-639-3_Name_Index.tab': ('iso-639-3_Name_Index.tab', 3),
}


def fetch(filename: str) -> str:
    """Download a SIL download-area file as text."""
    request = urllib.request.Request(SIL_BASE + filename, headers={'User-Agent': USER_AGENT})  # noqa: S310
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (trusted SIL host)
        return response.read().decode('utf-8')


def regenerate(path: Path, sil_filename: str, columns: int) -> bool:
    """Rewrite ``path`` from the current SIL file, preserving the on-disk format.

    Returns ``True`` if the file content changed.
    """
    existing = path.read_bytes()
    existing_header = existing.decode('utf-8').split('\n', 1)[0].rstrip('\r')

    raw = fetch(sil_filename)
    rows = [line for line in raw.replace('\r\n', '\n').replace('\r', '\n').split('\n') if line]
    if not rows:
        msg = f'{sil_filename}: empty download'
        raise SystemExit(msg)
    data_rows = rows[1:]  # drop the SIL header; keep our own
    for number, row in enumerate(data_rows, start=2):
        if row.count('\t') + 1 != columns:
            msg = f'{sil_filename}: line {number} has {row.count(chr(9)) + 1} columns, expected {columns}: {row!r}'
            raise SystemExit(msg)

    new = '\r\n'.join([existing_header, *data_rows]).encode('utf-8')
    if new == existing:
        return False
    path.write_bytes(new)
    return True


#: Computes the values the test suite hard-codes, from the freshly written data.
COMPUTE = """
import json
from babelfish.language import LANGUAGES, language_converters as lc
print(json.dumps({
    'languages': len(LANGUAGES),
    'alpha2': len(lc['alpha2'].codes),
    'alpha3b': len(lc['alpha3b'].codes),
    'alpha3t': len(lc['alpha3t'].codes),
    'name': len(lc['name'].codes),
    'opensubtitles': len(lc['opensubtitles'].codes),
    'type': sorted(lc['type'].codes),
    'scope': sorted(lc['scope'].codes),
}))
"""


def actual_values() -> dict:
    """Load the regenerated data in a fresh interpreter and report the counts."""
    output = subprocess.check_output([sys.executable, '-c', COMPUTE], cwd=ROOT)  # noqa: S603
    return json.loads(output)


def _replace(path: Path, pattern: str, replacement: str) -> None:
    text = path.read_text(encoding='utf-8')
    path.write_text(re.sub(pattern, replacement, text), encoding='utf-8')


def _replace_set(path: Path, prefix: str, values: list[str]) -> None:
    """Rewrite a ``<prefix> == {...}`` set literal only if the set changed."""
    text = path.read_text(encoding='utf-8')
    match = re.search(re.escape(prefix) + r'\{([^}]*)\}', text)
    if not match:
        return
    current = {item.strip().strip("'\"") for item in match.group(1).split(',') if item.strip()}
    if current == set(values):
        return
    literal = '{' + ', '.join(f"'{value}'" for value in values) + '}'
    path.write_text(text.replace(match.group(0), prefix + literal), encoding='utf-8')


def update_tests(values: dict) -> None:
    """Patch the hard-coded assertions so they match the regenerated data."""
    test_language = TESTS / 'test_language.py'
    test_converters = TESTS / 'test_converters.py'

    _replace(test_language, r'(len\(LANGUAGES\) == )\d+', rf"\g<1>{values['languages']}")
    for key in ('alpha2', 'alpha3b', 'alpha3t', 'name', 'opensubtitles'):
        _replace(
            test_converters,
            rf"(len\(language_converters\['{key}'\]\.codes\) == )\d+",
            rf'\g<1>{values[key]}',
        )
    _replace_set(test_converters, "language_converters['type'].codes == ", values['type'])
    _replace_set(test_converters, "language_converters['scope'].codes == ", values['scope'])


def main() -> int:
    changed = []
    for bundled_name, (sil_filename, columns) in SOURCES.items():
        path = DATA / bundled_name
        if not path.exists():
            # Only refresh files the package already ships.
            continue
        if regenerate(path, sil_filename, columns):
            changed.append(bundled_name)

    if not changed:
        print('ISO 639-3 data already up to date.')
        return 0

    update_tests(actual_values())
    print('Updated:', ', '.join(changed))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
