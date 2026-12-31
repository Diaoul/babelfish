from __future__ import annotations

from collections import namedtuple
from dataclasses import dataclass
from importlib.resources import files

IsoRegion = namedtuple('IsoRegion', ['code', 'name'])

REGIONS: dict[str, str] = {}
REGION_MATRIX: list[IsoRegion] = []


with files('babelfish').joinpath('data/un-m49.txt').open('rb') as f:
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

    # A dataclass would only be equal to an instance of its exact class, not of a subclass
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Region):
            return NotImplemented
        return self.region == other.region

    def __repr__(self) -> str:
        return f'<Region [{self}]>'

    def __str__(self) -> str:
        return self.code
