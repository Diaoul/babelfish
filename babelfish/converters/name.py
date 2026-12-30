from __future__ import annotations

from importlib.resources import files
from typing import ClassVar

from babelfish.language import LANGUAGE_MATRIX

from . import LanguageEquivalenceConverter


class NameConverter(LanguageEquivalenceConverter):
    CASE_SENSITIVE: ClassVar[bool] = False
    SYMBOLS: ClassVar[dict[str, str]] = {}

    for iso_language in LANGUAGE_MATRIX:
        if iso_language.name:
            SYMBOLS[iso_language.alpha3] = iso_language.name

    # Names that users expect to resolve but that no ISO 639-3 source lists
    COMMON_NAMES: ClassVar[dict[str, list[str]]] = {
        'ell': ['Greek'],  # SIL only lists 'Modern Greek (1453-)'
    }

    def __init__(self) -> None:
        super().__init__()

        # Print names only work in reverse: 'Pashto' resolves to 'pus', whose name stays 'Pushto'
        with files('babelfish').joinpath('data/iso-639-3_Name_Index.tab').open('rb') as f:
            f.readline()
            for line in f:
                alpha3, print_name, _inverted_name = line.decode('utf-8').rstrip('\r\n').split('\t')
                self._add_name(alpha3, print_name)

        for alpha3, names in self.COMMON_NAMES.items():
            for name in names:
                self._add_name(alpha3, name)

    def _add_name(self, alpha3: str, name: str) -> None:
        if name and name not in self.from_symbol:
            self.from_symbol[name] = (alpha3, None, None)
            self.codes.add(name)
