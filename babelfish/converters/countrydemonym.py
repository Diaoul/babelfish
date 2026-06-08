# Copyright (c) 2013 the BabelFish authors. All rights reserved.
# Use of this source code is governed by the 3-clause BSD license
# that can be found in the LICENSE file.
#
from __future__ import annotations

from typing import ClassVar

from babelfish.compat import resource_stream
from babelfish.exceptions import CountryConvertError, CountryReverseError

from . import CaseInsensitiveDict, CountryReverseConverter


class CountryDemonymConverter(CountryReverseConverter):
    """Convert between ISO 3166-1 alpha2 country codes and English demonyms.

    Demonyms are not part of any ISO standard; the data is derived from the
    `mledoze/countries <https://github.com/mledoze/countries>`_ dataset.

    """

    #: Demonyms shared by more than one country. Reverse lookups resolve to the
    #: chosen primary (by population / common usage); adjust as needed.
    AMBIGUOUS_PRIMARY: ClassVar[dict[str, str]] = {
        'American': 'US',  # not MP (Northern Mariana Islands)
        'Channel Islander': 'JE',  # not GG (Guernsey)
        'Congolese': 'CD',  # not CG (Congo)
        'Dominican': 'DO',  # not DM (Dominica)
        'Dutch': 'NL',  # not BQ (Bonaire, Sint Eustatius and Saba)
        'French': 'FR',  # not TF (French Southern Territories)
        'Indian': 'IN',  # not IO (British Indian Ocean Territory)
        'Norwegian': 'NO',  # not SJ (Svalbard and Jan Mayen)
        'Virgin Islander': 'VI',  # not VG (British Virgin Islands)
    }

    codes: set[str]
    to_demonym: dict[str, str]
    from_demonym: CaseInsensitiveDict[str]

    def __init__(self) -> None:
        self.codes = set()
        self.to_demonym = {}
        self.from_demonym = CaseInsensitiveDict()
        with resource_stream('babelfish', 'data/countrydemonym.txt') as f:
            f.readline()
            for line in f:
                alpha2, demonym = line.decode('utf-8').rstrip('\r\n').split(';')
                self.codes.add(demonym)
                self.to_demonym[alpha2] = demonym
                self.from_demonym.setdefault(demonym, alpha2)
        # Pin the reverse mapping for demonyms shared by several countries.
        for demonym, alpha2 in self.AMBIGUOUS_PRIMARY.items():
            if demonym in self.from_demonym:
                self.from_demonym[demonym] = alpha2

    def convert(self, alpha2: str) -> str:
        if alpha2 not in self.to_demonym:
            raise CountryConvertError(alpha2)
        return self.to_demonym[alpha2]

    def reverse(self, code: str) -> str:
        if code not in self.from_demonym:
            raise CountryReverseError(code)
        return self.from_demonym[code]
