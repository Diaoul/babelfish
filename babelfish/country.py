from __future__ import annotations

from dataclasses import dataclass
from functools import partial
from importlib.resources import files
from typing import TYPE_CHECKING, ClassVar, NamedTuple

from .converters import ConverterManager, CountryReverseConverter

if TYPE_CHECKING:
    from collections.abc import Callable


class IsoCountry(NamedTuple):
    name: str
    alpha2: str
    other_names: tuple[str, ...]


COUNTRIES: dict[str, str] = {}
COUNTRY_MATRIX: list[IsoCountry] = []


with files('babelfish').joinpath('data/iso-3166-1.txt').open('rb') as f:
    f.readline()
    for raw_line in f:
        alpha2, name, other_names = raw_line.decode('utf-8').rstrip('\n').split(';')
        iso_country = IsoCountry(name, alpha2, tuple(filter(None, other_names.split('|'))))
        COUNTRIES[iso_country.alpha2] = iso_country.name
        COUNTRY_MATRIX.append(iso_country)


class CountryConverterManager(ConverterManager[CountryReverseConverter]):
    entry_point: ClassVar[str] = 'babelfish.country_converters'
    internal_converters: ClassVar[list[str]] = ['name = babelfish.converters.countryname:CountryNameConverter']


country_converters = CountryConverterManager()


class CountryMeta(type):
    """Make `Country.fromname(code)` call `Country.fromcode(code, 'name')`, for any converter."""

    fromcode: Callable[..., Country]

    def __getattr__(cls, name: str) -> Callable[[str], Country]:
        if name.startswith('from') and country_converters.can_reverse(name[4:]):
            return partial(cls.fromcode, converter=name[4:])
        return type.__getattribute__(cls, name)


@dataclass(frozen=True)
class Country(metaclass=CountryMeta):
    """A country, from its ISO 3166-1 alpha-2 code."""

    country: str

    def __post_init__(self) -> None:
        if self.country not in COUNTRIES:
            msg = f'{self.country!r} is not a valid country'
            raise ValueError(msg)

    @classmethod
    def fromcode(cls, code: str, converter: str) -> Country:
        return cls(country_converters[converter].reverse(code))

    @property
    def alpha2(self) -> str:
        return self.country

    def __getattr__(self, name: str) -> str:
        if name.startswith('_'):
            raise AttributeError

        try:
            return country_converters[name].convert(self.alpha2)
        except KeyError as err:
            raise AttributeError(name) from err

    # A dataclass would only be equal to an instance of its exact class, not of a subclass
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Country):
            return NotImplemented
        return self.country == other.country

    def __repr__(self) -> str:
        return f'<Country [{self}]>'

    def __str__(self) -> str:
        return self.alpha2
