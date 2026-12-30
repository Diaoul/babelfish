# Copyright (c) 2013 the BabelFish authors. All rights reserved.
# Use of this source code is governed by the 3-clause BSD license
# that can be found in the LICENSE file.
#
from __future__ import annotations

from collections import namedtuple
from dataclasses import dataclass

from .compat import resource_stream

IsoRegion = namedtuple('IsoRegion', ['code', 'name'])

REGIONS: dict[str, str] = {}
REGION_MATRIX: list[IsoRegion] = []


with resource_stream('babelfish', 'data/un-m49.txt') as f:
    f.readline()
    for raw_line in f:
        region = IsoRegion(*raw_line.decode('utf-8').rstrip('\r\n').split(';'))
        REGIONS[region.code] = region.name
        REGION_MATRIX.append(region)


@dataclass(frozen=True)
class Region:
    """A region larger than a country, from its UN M.49 code."""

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
        return REGIONS[self.code]

    def __repr__(self) -> str:
        return f'<Region [{self}]>'

    def __str__(self) -> str:
        return self.code
