# Copyright (c) 2013 the BabelFish authors. All rights reserved.
# Use of this source code is governed by the 3-clause BSD license
# that can be found in the LICENSE file.
#
from __future__ import annotations


class Error(Exception):
    pass


class LanguageError(Error, AttributeError):
    """An `AttributeError`, so that `hasattr` is `False` when a converter has no match."""


class LanguageConvertError(LanguageError):
    def __init__(self, alpha3: str, country: str | None = None, script: str | None = None) -> None:
        self.alpha3 = alpha3
        self.country = country
        self.script = script

    def __str__(self) -> str:
        s = self.alpha3
        if self.country is not None:
            s += '-' + self.country
        if self.script is not None:
            s += '-' + self.script
        return s


class LanguageReverseError(LanguageError):
    def __init__(self, code: str) -> None:
        self.code = code

    def __str__(self) -> str:
        return repr(self.code)


class CountryError(Error, AttributeError):
    """An `AttributeError`, so that `hasattr` is `False` when a converter has no match."""


class CountryConvertError(CountryError):
    def __init__(self, alpha2: str) -> None:
        self.alpha2 = alpha2

    def __str__(self) -> str:
        return self.alpha2


class CountryReverseError(CountryError):
    def __init__(self, code: str) -> None:
        self.code = code

    def __str__(self) -> str:
        return repr(self.code)
