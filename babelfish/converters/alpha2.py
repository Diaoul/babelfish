from __future__ import annotations

from typing import ClassVar

from babelfish.language import LANGUAGE_MATRIX

from . import LanguageEquivalenceConverter


class Alpha2Converter(LanguageEquivalenceConverter):
    CASE_SENSITIVE: ClassVar[bool] = True
    SYMBOLS: ClassVar[dict[str, str]] = {}

    for iso_language in LANGUAGE_MATRIX:
        if iso_language.alpha2:
            SYMBOLS[iso_language.alpha3] = iso_language.alpha2
