import pickle

import pytest
from babelfish.language import Language
from babelfish.region import REGIONS, Region


def test_regions():
    assert '419' in REGIONS
    assert REGIONS['419'] == 'Latin America and the Caribbean'


def test_eq():
    assert Region('419') == Region('419')


def test_eq_subclass():
    class Custom(Region):
        pass

    assert Custom('419') == Region('419')
    assert Region('419') == Custom('419')
    assert Custom('419') != Region('150')
    assert {Custom('419'), Region('419')} == {Region('419')}


def test_ne():
    assert Region('419') != Region('150')


def test_name():
    assert Region('150').name == 'Europe'


def test_str():
    assert str(Region('419')) == '419'


def test_wrong():
    with pytest.raises(ValueError):
        Region('999')


def test_pickle():
    assert pickle.loads(pickle.dumps(Region('419'))) == Region('419')


def test_language_region():
    assert Language('spa', region='419').region == Region('419')
    assert Language('spa', region=Region('419')).region == Region('419')
    assert Language('spa').region is None


def test_language_region_in_str():
    assert str(Language('spa', region='419')) == 'es-419'
