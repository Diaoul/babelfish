import pickle

import pytest
from babelfish.script import SCRIPT_MATRIX, SCRIPTS, Script


def test_wrong_script():
    with pytest.raises(ValueError):
        Script('Qwerty')


def test_eq():
    assert Script('Latn') == Script('Latn')


def test_eq_subclass():
    class Custom(Script):
        pass

    assert Custom('Latn') == Script('Latn')
    assert Script('Latn') == Custom('Latn')
    assert Custom('Latn') != Script('Cyrl')
    assert {Custom('Latn'), Script('Latn')} == {Script('Latn')}


def test_ne():
    assert Script('Cyrl') != Script('Latn')


def test_hash_eq():
    assert hash(Script('Hira')) == hash(Script('Hira'))


def test_pickle():
    assert pickle.loads(pickle.dumps(Script('Latn'))) == Script('Latn')


def test_scripts():
    assert len(SCRIPTS) == len(SCRIPT_MATRIX) > 200
    assert Script('Adlm').name == 'Adlam'


def test_script_matrix():
    latin = next(row for row in SCRIPT_MATRIX if row.code == 'Latn')
    assert (latin.number, latin.unicode_version, latin.date) == ('215', '1.1', '2004-05-01')
