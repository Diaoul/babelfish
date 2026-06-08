# Copyright (c) 2013 the BabelFish authors. All rights reserved.
# Use of this source code is governed by the 3-clause BSD license
# that can be found in the LICENSE file.
#
from __future__ import annotations

from collections import namedtuple
from dataclasses import dataclass

from .compat import resource_stream

#: The namedtuple used in the :data:`REGION_MATRIX`
IsoRegion = namedtuple('IsoRegion', ['code', 'name'])

#: Region code to region name mapping
REGIONS: dict[str, str] = {}

#: List of UN M.49 regions as namedtuple of code and name
REGION_MATRIX: list[IsoRegion] = []


with resource_stream('babelfish', 'data/un-m49.txt') as f:
    f.readline()
    for raw_line in f:
        region = IsoRegion(*raw_line.decode('utf-8').rstrip('\r\n').split(';'))
        REGIONS[region.code] = region.name
        REGION_MATRIX.append(region)


@dataclass(frozen=True)
class Region:
    """A macro-geographical region.

    A region is represented by a 3-digit UN M.49 code, as used for the numeric
    region subtags of IETF/BCP 47 language tags (e.g. ``419`` for Latin America
    and the Caribbean).

    :param string region: 3-digit UN M.49 region code

    """

    #: UN M.49 3-digit region code
    region: str

    def __post_init__(self) -> None:
        if self.region not in REGIONS:
            msg = f'{self.region!r} is not a valid region'
            raise ValueError(msg)

    @property
    def code(self) -> str:
        return self.region

    @property
    def name(self) -> str:
        """English name of the region."""
        return REGIONS[self.code]

    def __repr__(self) -> str:
        return f'<Region [{self}]>'

    def __str__(self) -> str:
        return self.code
