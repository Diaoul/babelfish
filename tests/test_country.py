import pickle

import pytest
from babelfish.country import Country, country_converters
from babelfish.exceptions import CountryReverseError


def test_eq():
    assert Country('US') == Country('US')


def test_ne():
    assert Country('GB') != Country('US')


def test_hash_eq_incorrect():
    # Not true anymore
    assert hash(Country('US')) != hash('US')


def test_hasattr_name():
    assert hasattr(Country('US'), 'name')


def test_hasattr_alpha2():
    assert hasattr(Country('US'), 'alpha2')


def test_wrong():
    with pytest.raises(ValueError):
        Country('ZZ')


def test_pickle():
    assert pickle.loads(pickle.dumps(Country('GB'))) == Country('GB')


def test_converter_demonym():
    # Forward: alpha2 -> English demonym (issue #38).
    assert Country('FR').demonym == 'French'
    assert Country('JP').demonym == 'Japanese'
    assert Country('GB').demonym == 'British'
    # Reverse: demonym -> alpha2, case-insensitive.
    assert Country.fromdemonym('French') == Country('FR')
    assert Country.fromdemonym('french') == Country('FR')
    assert Country.fromcode('Japanese', 'demonym') == Country('JP')
    # Demonyms shared by several countries resolve to the chosen primary.
    assert Country.fromdemonym('American') == Country('US')
    assert Country.fromdemonym('Dutch') == Country('NL')
    assert Country.fromdemonym('Indian') == Country('IN')
    assert Country.fromdemonym('Norwegian') == Country('NO')
    with pytest.raises(CountryReverseError):
        Country.fromdemonym('Zzzzz')
    assert len(country_converters['demonym'].codes) == 239
