import pickle

import pytest
from babelfish.country import COUNTRIES, COUNTRY_MATRIX, Country


def test_eq():
    assert Country('US') == Country('US')


def test_eq_subclass():
    class Custom(Country):
        pass

    assert Custom('GB') == Country('GB')
    assert Country('GB') == Custom('GB')
    assert Custom('GB') != Country('US')
    assert {Custom('GB'), Country('GB')} == {Country('GB')}


def test_ne():
    assert Country('GB') != Country('US')


def test_hash_eq_incorrect():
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


def test_countries():
    assert len(COUNTRIES) == len(COUNTRY_MATRIX) > 240
    for country in COUNTRY_MATRIX:
        assert Country(country.alpha2).name == country.name
        assert Country.fromname(country.name).alpha2 == country.alpha2


@pytest.mark.parametrize('name', ['Türkiye', 'Turkey', 'TURKEY'])
def test_fromname(name):
    assert Country.fromname(name) == Country('TR')


@pytest.mark.parametrize('code', ['EU', 'UN', 'AN'])
def test_not_a_country(code):
    with pytest.raises(ValueError, match='not a valid country'):
        Country(code)
