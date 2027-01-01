from typing import assert_type

from babelfish import (
    COUNTRY_MATRIX,
    LANGUAGE_MATRIX,
    LANGUAGES,
    Country,
    Language,
    LanguageConverter,
    country_converters,
    language_converters,
)


class OneWayConverter(LanguageConverter):
    def convert(self, alpha3: str, country: str | None = None, script: str | None = None) -> str:
        return alpha3.upper()


def test_types() -> None:
    """`ty check` verifies the types, pytest only that the code runs."""
    assert_type(Language.fromalpha2('fr'), Language)
    assert_type(Language('fra').alpha2, str)
    assert_type(Language('cmn').macrolanguage, Language | None)
    assert_type(Country.fromname('France'), Country)
    assert_type(LANGUAGES, set[str])
    assert_type(LANGUAGE_MATRIX[0].alpha3, str)
    assert_type(COUNTRY_MATRIX[0].other_names, tuple[str, ...])
    assert_type(country_converters['name'].codes, set[str])


def test_one_way_converter() -> None:
    language_converters['upper'] = OneWayConverter()
    try:
        assert Language('fra').upper == 'FRA'
        assert not hasattr(Language, 'fromupper')
    finally:
        del language_converters['upper']
