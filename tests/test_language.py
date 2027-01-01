import pickle

import pytest
from babelfish.country import Country
from babelfish.language import LANGUAGE_MATRIX, LANGUAGES, MACROLANGUAGES, Language
from babelfish.script import Script


def test_languages():
    assert len(LANGUAGES) == len(LANGUAGE_MATRIX) > 7000


def test_language_matrix_comment():
    assert not any(row.comment.endswith('\n') for row in LANGUAGE_MATRIX)


def test_montenegrin_cnr():
    # Regression for stale ISO 639-3 data (issue #52): 'cnr' (Montenegrin) was
    # added to ISO 639-3 in 2017 and must resolve as a valid language.
    assert 'cnr' in LANGUAGES
    assert Language('cnr').name == 'Montenegrin'


def test_macrolanguages():
    assert MACROLANGUAGES.keys() <= LANGUAGES
    assert set(MACROLANGUAGES.values()) == {row.alpha3 for row in LANGUAGE_MATRIX if row.scope == 'M'}


@pytest.mark.parametrize(
    ('tag', 'expected'),
    [
        ('cmn-Hans-CN', 'zh-Hans-CN'),
        ('arz-015', 'ar-015'),
        ('nb', 'no'),
    ],
)
def test_macrolanguage(tag, expected):
    assert Language.fromietf(tag).macrolanguage == Language.fromietf(expected)


@pytest.mark.parametrize('language', ['fra', 'zho', 'und'])
def test_no_macrolanguage(language):
    assert Language(language).macrolanguage is None


def test_eq():
    assert Language('eng') == Language('eng')


def test_eq_subclass():
    class Custom(Language):
        pass

    assert Custom('fra', 'FR') == Language('fra', 'FR')
    assert Language('fra', 'FR') == Custom('fra', 'FR')
    assert Custom('fra', 'FR') != Language('fra', 'CA')
    assert {Custom('fra', 'FR'), Language('fra', 'FR')} == {Language('fra', 'FR')}


def test_ne():
    assert Language('eng') != Language('fra')


def test_hasattr_alpha3():
    assert hasattr(Language('fra'), 'alpha3')


def test_hasattr_alpha2():
    assert hasattr(Language('eng'), 'alpha2')


def test_not_hasattr_alpha2():
    assert not hasattr(Language('bej'), 'alpha2')


def test_bool_casting_is_true():
    assert bool(Language('eng'))


def test_bool_casting_und_is_false():
    assert not bool(Language('und'))


def test_wrong():
    with pytest.raises(ValueError):
        Language('xyz')


def test_wrong_as_unknown():
    assert Language('zzzz', unknown='und') == Language('und')


def test_eq_with_country():
    assert Language('eng', 'US') == Language('eng', Country('US'))


def test_ne_with_country():
    assert Language('fra', 'FR') != Language('fra', 'CA')


def test_ne_with_country_and_none():
    assert Language('fra', 'FR') != Language('fra')


def test_eq_with_script():
    assert Language('srp', script='Latn') == Language('srp', script=Script('Latn'))


def test_ne_with_script():
    assert Language('srp', script='Latn') != Language('srp', script='Cyrl')


def test_ne_with_script_and_none():
    assert Language('srp', script='Latn') != Language('srp')


def test_ne_with_region():
    assert Language('spa', region='419') != Language('spa', region='005')


def test_ne_with_region_and_none():
    assert Language('spa', region='419') != Language('spa')


def test_hash_incorrect():
    assert hash(Language('fra')) != hash('fr')
    assert hash(Language('ace')) != hash('ace')
    assert hash(Language('por', 'BR')) != hash('pt-BR')
    assert hash(Language('srp', script='Cyrl')) != hash('sr-Cyrl')
    assert hash(Language('eng', country='US', script='Latn')) != hash('en-US-Latn')


@pytest.mark.parametrize(
    'language', [Language('fra'), Language('eng', 'US'), Language('srp', script='Latn'), Language('eng', 'US', 'Latn')]
)
def test_pickle(language):
    assert pickle.loads(pickle.dumps(language)) == language


def test_str_ietf_format():
    assert str(Language('eng', 'US', 'Latn')) == 'en-Latn-US'
    assert str(Language('fra', 'FR')) == 'fr-FR'
    assert str(Language('srp', script='Cyrl')) == 'sr-Cyrl'
    assert str(Language('bel')) == 'be'


def test_fromietf_with_country_and_script():
    assert Language.fromietf('fra-FR-Latn') == Language('fra', 'FR', 'Latn')


def test_fromietf_with_script_before_country():
    # Canonical BCP 47 order is language-script-region.
    assert Language.fromietf('zh-Hans-CN') == Language('zho', 'CN', 'Hans')
    assert Language.fromietf('sr-Cyrl-RS') == Language('srp', 'RS', 'Cyrl')
    assert Language.fromietf('zh-Hant-TW') == Language('zho', 'TW', 'Hant')


def test_fromietf_with_country_and_no_script():
    assert Language.fromietf('fr-FR') == Language('fra', 'FR')


def test_fromietf_with_script_and_no_country():
    assert Language.fromietf('eng-Latn') == Language('eng', script='Latn')


@pytest.mark.parametrize(
    ('tag', 'expected'),
    [
        ('iw', 'he'),
        ('IW-IL', 'he-IL'),
        ('ajp', 'apc'),
        ('my-BU', 'my-MM'),
        ('in-Latn-tp', 'id-Latn-TL'),
    ],
)
def test_fromietf_deprecated(tag, expected):
    assert str(Language.fromietf(tag)) == expected


@pytest.mark.parametrize('tag', ['en-AN', 'bbz'])
def test_fromietf_deprecated_without_replacement_raises_valueerror(tag):
    with pytest.raises(ValueError):
        Language.fromietf(tag)


def test_deprecated_code_raises_valueerror():
    with pytest.raises(ValueError):
        Language('ajp')


@pytest.mark.parametrize('tag', ['xyz-FR', 'xx-FR', 'xx'])
def test_fromietf_wrong_language_raises_valueerror(tag):
    with pytest.raises(ValueError):
        Language.fromietf(tag)


def test_fromietf_wrong_country_raises_valueerror():
    with pytest.raises(ValueError):
        Language.fromietf('eng-XY')


def test_fromietf_wrong_script_raises_valueerror():
    with pytest.raises(ValueError):
        Language.fromietf('fra-FR-Wxyz')


def test_fromietf_with_region():
    # IETF region subtags may be UN M.49 numeric codes (issue #43).
    assert str(Language.fromietf('es-419')) == 'es-419'
    assert str(Language.fromietf('en-001')) == 'en-001'


def test_fromietf_with_region_and_script():
    assert str(Language.fromietf('es-Latn-419')) == 'es-Latn-419'
    assert Language.fromietf('es-419-Latn') == Language.fromietf('es-Latn-419')


def test_country_and_region_raises_valueerror():
    with pytest.raises(ValueError, match='both a country and a region'):
        Language('spa', 'MX', region='419')
    with pytest.raises(ValueError, match='both a country and a region'):
        Language.fromietf('es-MX-419')


@pytest.mark.parametrize('tag', ['zh-Hans-CN', 'sr-Cyrl-RS', 'es-419', 'es-Latn-419', 'pt-BR', 'sr-Latn', 'yue-HK'])
def test_ietf_round_trip(tag):
    assert str(Language.fromietf(tag)) == tag


def test_fromietf_wrong_region_raises_valueerror():
    with pytest.raises(ValueError):
        Language.fromietf('es-999')
