from __future__ import annotations

from dataclasses import dataclass
from functools import partial
from importlib.resources import files
from inspect import signature
from typing import TYPE_CHECKING, ClassVar, NamedTuple

from .converters import ConverterManager, LanguageReverseConverter
from .country import Country
from .exceptions import LanguageConvertError
from .region import Region
from .script import Script

if TYPE_CHECKING:
    from collections.abc import Callable


class IsoLanguage(NamedTuple):
    alpha3: str
    alpha3b: str
    alpha3t: str
    alpha2: str
    scope: str
    type: str
    name: str
    comment: str


LANGUAGES: set[str] = set()
LANGUAGE_MATRIX: list[IsoLanguage] = []


with files('babelfish').joinpath('data/iso-639-3.tab').open('rb') as f:
    f.readline()
    for line in f:
        iso_language = IsoLanguage(*line.decode('utf-8').rstrip('\r\n').split('\t'))
        LANGUAGES.add(iso_language.alpha3)
        LANGUAGE_MATRIX.append(iso_language)


MACROLANGUAGES: dict[str, str] = {}


with files('babelfish').joinpath('data/iso-639-3-macrolanguages.tab').open('rb') as f:
    f.readline()
    for line in f:
        macrolanguage, individual, status = line.decode('utf-8').rstrip('\r\n').split('\t')
        # The table keeps the languages that ISO 639-3 retired
        if status == 'A':
            MACROLANGUAGES[individual] = macrolanguage


DEPRECATED_CODES: dict[str, str] = {}


with files('babelfish').joinpath('data/bcp47-deprecated.txt').open('rb') as f:
    f.readline()
    for line in f:
        code, replacement = line.decode('utf-8').rstrip('\r\n').split(';')
        DEPRECATED_CODES[code] = replacement


class LanguageConverterManager(ConverterManager[LanguageReverseConverter]):
    entry_point: ClassVar[str] = 'babelfish.language_converters'
    internal_converters: ClassVar[list[str]] = [
        'alpha2 = babelfish.converters.alpha2:Alpha2Converter',
        'alpha3b = babelfish.converters.alpha3b:Alpha3BConverter',
        'alpha3t = babelfish.converters.alpha3t:Alpha3TConverter',
        'name = babelfish.converters.name:NameConverter',
        'scope = babelfish.converters.scope:ScopeConverter',
        'type = babelfish.converters.type:LanguageTypeConverter',
        'opensubtitles = babelfish.converters.opensubtitles:OpenSubtitlesConverter',
    ]


language_converters = LanguageConverterManager()


def to_country(country: str | Country | None) -> Country | None:
    if isinstance(country, Country):
        return country
    if country is None:
        return None
    return Country(country)


def to_script(script: str | Script | None) -> Script | None:
    if isinstance(script, Script):
        return script
    if script is None:
        return None
    return Script(script)


def to_region(region: str | Region | None) -> Region | None:
    if isinstance(region, Region):
        return region
    if region is None:
        return None
    return Region(region)


class LanguageMeta(type):
    """Make `Language.fromname(code)` call `Language.fromcode(code, 'name')`, for any converter."""

    fromcode: Callable[..., Language]

    def __getattr__(cls, name: str) -> Callable[[str], Language]:
        if name.startswith('from') and language_converters.can_reverse(name[4:]):
            return partial(cls.fromcode, converter=name[4:])
        return type.__getattribute__(cls, name)


@dataclass(frozen=True)
class Language(metaclass=LanguageMeta):
    """A language, from its ISO 639-3 code."""

    language: str
    country: Country | None
    script: Script | None
    region: Region | None

    def __init__(
        self,
        language: str,
        country: str | Country | None = None,
        script: str | Script | None = None,
        *,
        region: str | Region | None = None,
        unknown: str | None = None,
    ) -> None:
        if unknown is not None and language not in LANGUAGES:
            language = unknown

        if language not in LANGUAGES:
            msg = f'{language!r} is not a valid language'
            raise ValueError(msg)
        country = to_country(country)
        script = to_script(script)
        region = to_region(region)
        # BCP 47 has a single region subtag, either a country or a UN M.49 code
        if country is not None and region is not None:
            msg = f'A language cannot have both a country and a region: {country!r}, {region!r}'
            raise ValueError(msg)

        object.__setattr__(self, 'language', language)
        object.__setattr__(self, 'country', country)
        object.__setattr__(self, 'script', script)
        object.__setattr__(self, 'region', region)

    @classmethod
    def fromcode(cls, code: str, converter: str) -> Language:
        codes = language_converters[converter].reverse(code)
        return cls(*codes[:3], region=codes[3] if len(codes) > 3 else None)

    @classmethod
    def fromietf(cls, ietf: str) -> Language:
        subtags = ietf.split('-')
        language_subtag = subtags.pop(0).lower()
        language_subtag = DEPRECATED_CODES.get(language_subtag, language_subtag)
        if len(language_subtag) == 2:
            simple_language = cls.fromalpha2(language_subtag)
            language_subtag = simple_language.alpha3

        country_subtag: Country | None = None
        script_subtag: Script | None = None
        region_subtag: Region | None = None
        while subtags:
            subtag = subtags.pop(0)
            # BCP 47 puts the script first (zh-Hans-CN), but fra-FR-Latn stays valid for backwards compatibility
            if len(subtag) == 2 and country_subtag is None:
                country_code = subtag.upper()
                country_subtag = Country(DEPRECATED_CODES.get(country_code, country_code))
            elif len(subtag) == 3 and subtag.isdigit() and region_subtag is None:
                region_subtag = Region(subtag)
            elif len(subtag) == 4 and script_subtag is None:
                script_subtag = Script(subtag.capitalize())
            else:
                msg = f'Wrong IETF format. Unmatched subtags: {[subtag, *subtags]!r}'
                raise ValueError(msg)

        return cls(language_subtag, country_subtag, script_subtag, region=region_subtag)

    @property
    def alpha3(self) -> str:
        return self.language

    @property
    def macrolanguage(self) -> Language | None:
        """The larger language this one is part of, with the same country, script and region."""
        if self.language not in MACROLANGUAGES:
            return None
        return type(self)(MACROLANGUAGES[self.language], self.country, self.script, region=self.region)

    def __getattr__(self, name: str) -> str:
        # Unpickling looks up __setstate__ before the fields exist, which would recurse forever
        if name.startswith('_'):
            raise AttributeError

        try:
            alpha3 = self.alpha3
            country = self.country.alpha2 if self.country is not None else None
            script = self.script.code if self.script is not None else None
            convert = language_converters[name].convert
            # Converters written before regions existed do not have the parameter
            has_region = self.region is not None and 'region' in signature(convert).parameters
            region = {'region': self.region.code} if has_region else {}
            return convert(alpha3, country, script, **region)
        except KeyError as err:
            raise AttributeError(name) from err

    # A dataclass would only be equal to an instance of its exact class, not of a subclass
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Language):
            return NotImplemented
        return (self.language, self.country, self.script, self.region) == (
            other.language,
            other.country,
            other.script,
            other.region,
        )

    def __bool__(self) -> bool:
        return self.language != 'und'

    def __repr__(self) -> str:
        return f'<Language [{self}]>'

    def __str__(self) -> str:
        try:
            s = self.alpha2
        except LanguageConvertError:
            s = self.alpha3
        if self.script is not None:
            s += '-' + str(self.script)
        if self.country is not None:
            s += '-' + str(self.country)
        if self.region is not None:
            s += '-' + str(self.region)
        return s
