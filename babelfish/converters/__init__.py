from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping, MutableMapping
from importlib.metadata import EntryPoint, entry_points
from typing import Any, ClassVar, Generic, TypeVar, cast

from babelfish.exceptions import LanguageConvertError, LanguageReverseError

V = TypeVar('V')


# Adapted from https://github.com/psf/requests/blob/main/src/requests/structures.py
class CaseInsensitiveDict(Generic[V], MutableMapping[str, V]):
    """A case-insensitive dict that remembers the case of the last key set."""

    _store: dict[str, tuple[str, V]]

    def __init__(self, data: Mapping[str, V] | Iterable[tuple[str, V]] | None = None, **kwargs: V) -> None:
        self._store = {}
        if data is None:
            data = {}
        self.update(data, **kwargs)

    def __setitem__(self, key: str, value: V) -> None:
        self._store[key.lower()] = (key, value)

    def __getitem__(self, key: str) -> V:
        return self._store[key.lower()][1]

    def __delitem__(self, key: str) -> None:
        del self._store[key.lower()]

    def __iter__(self) -> Iterator[str]:
        return (casedkey for casedkey, _ in self._store.values())

    def __len__(self) -> int:
        return len(self._store)

    def lower_items(self) -> Iterator[tuple[str, V]]:
        return ((lowerkey, keyval[1]) for (lowerkey, keyval) in self._store.items())

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Mapping):
            other = CaseInsensitiveDict(other)
        else:
            return NotImplemented
        return dict(self.lower_items()) == dict(other.lower_items())

    def copy(self) -> CaseInsensitiveDict[V]:
        return CaseInsensitiveDict(self._store.values())

    def __repr__(self) -> str:
        return f'{self.__class__.__name__}({dict(self.items())!r})'


# The alpha3, country and script codes, optionally followed by the region code
LanguageCodes = tuple[str, str | None, str | None] | tuple[str, str | None, str | None, str | None]


class LanguageConverter:
    def convert(self, alpha3: str, country: str | None = None, script: str | None = None) -> str:
        """Raise `LanguageConvertError` when there is no match.

        A converter that also has a `region` parameter receives the UN M.49 region code, if any.
        """
        raise NotImplementedError


class LanguageReverseConverter(LanguageConverter):
    codes: set[str]

    def reverse(self, code: str) -> LanguageCodes:
        """Raise `LanguageReverseError` when there is no match."""
        raise NotImplementedError


class LanguageEquivalenceConverter(LanguageReverseConverter):
    """A converter defined by `SYMBOLS`, which maps alpha3 codes to custom codes."""

    CASE_SENSITIVE: ClassVar[bool] = False
    SYMBOLS: ClassVar[dict[str, str]] = {}

    codes: set[str]
    to_symbol: dict[str, str]
    from_symbol: dict[str, tuple[str, str | None, str | None]] | CaseInsensitiveDict[tuple[str, str | None, str | None]]

    def __init__(self) -> None:
        self.codes = set()
        self.to_symbol = {}
        if self.CASE_SENSITIVE:
            self.from_symbol = {}
        else:
            self.from_symbol = CaseInsensitiveDict()

        for alpha3, symbol in self.SYMBOLS.items():
            self.to_symbol[alpha3] = symbol
            self.from_symbol[symbol] = (alpha3, None, None)
            self.codes.add(symbol)

    def convert(self, alpha3: str, country: str | None = None, script: str | None = None) -> str:
        try:
            return self.to_symbol[alpha3]
        except KeyError as err:
            raise LanguageConvertError(alpha3, country, script) from err

    def reverse(self, code: str) -> tuple[str, str | None, str | None]:
        try:
            return self.from_symbol[code]
        except KeyError as err:
            raise LanguageReverseError(code) from err


class CountryConverter:
    def convert(self, alpha2: str) -> str:
        """Raise `CountryConvertError` when there is no match."""
        raise NotImplementedError


class CountryReverseConverter(CountryConverter):
    codes: set[str]

    def reverse(self, code: str) -> str:
        """Raise `CountryReverseError` when there is no match."""
        raise NotImplementedError


C = TypeVar('C', bound=CountryReverseConverter | LanguageReverseConverter)


def parse_entry_point(entry_point: str) -> EntryPoint:
    name, value = entry_point.split('=')
    return EntryPoint(name.strip(), value.strip(), '')


class ConverterManager(Generic[C]):
    """Converters by name, loaded on first access: `in` and iteration only see the loaded ones."""

    entry_point: ClassVar[str] = ''
    internal_converters: ClassVar[list[str]] = []

    registered_converters: list[str]
    converters: dict[str, C]

    def __init__(self) -> None:
        self.registered_converters = []
        self.converters = {}

    def __getitem__(self, name: str) -> C:
        if name not in self.converters:
            entry_point = self.find_entry_point(name)
            if entry_point is None:
                raise KeyError(name)
            self.converters[name] = entry_point.load()()
        return self.converters[name]

    def find_entry_point(self, name: str) -> EntryPoint | None:
        for entry_point in entry_points(group=self.entry_point):
            if entry_point.name == name:
                return entry_point
        for entry_point in map(parse_entry_point, self.registered_converters + self.internal_converters):
            if entry_point.name == name:
                return entry_point
        return None

    def can_reverse(self, name: str) -> bool:
        exists = name in self.converters or self.find_entry_point(name) is not None
        return exists and hasattr(self[name], 'reverse')

    def __setitem__(self, name: str, converter: C | LanguageConverter | CountryConverter) -> None:
        # A converter may have no reverse, like scope
        self.converters[name] = cast('C', converter)

    def __delitem__(self, name: str) -> None:
        del self.converters[name]

    def __iter__(self) -> Iterator[str]:
        return iter(self.converters)

    def register(self, entry_point: str) -> None:
        """Register a converter written as `name = module:Class`."""
        if entry_point in self.registered_converters:
            msg = 'Already registered'
            raise ValueError(msg)
        self.registered_converters.insert(0, entry_point)

    def unregister(self, entry_point: str) -> None:
        self.registered_converters.remove(entry_point)

    def __contains__(self, name: str) -> bool:
        return name in self.converters
