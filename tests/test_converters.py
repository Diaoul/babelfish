# ruff: noqa: B018
from importlib.resources import files
from typing import ClassVar

import pytest
from babelfish import language_converters
from babelfish.converters import LanguageEquivalenceConverter, LanguageReverseConverter
from babelfish.converters.opensubtitles import OpenSubtitlesConverter
from babelfish.exceptions import LanguageConvertError, LanguageReverseError
from babelfish.language import LANGUAGE_MATRIX, Language


def test_converter_alpha2():
    assert Language('eng').alpha2 == 'en'
    assert Language.fromalpha2('en') == Language('eng')
    assert Language.fromcode('en', 'alpha2') == Language('eng')
    with pytest.raises(LanguageReverseError):
        Language.fromalpha2('zz')
    with pytest.raises(LanguageConvertError):
        Language('aaa').alpha2
    for row in LANGUAGE_MATRIX:
        if row.alpha2:
            assert Language.fromalpha2(row.alpha2).alpha3 == row.alpha3


def test_converter_alpha3b():
    assert Language('fra').alpha3b == 'fre'
    assert Language.fromalpha3b('fre') == Language('fra')
    assert Language.fromcode('fre', 'alpha3b') == Language('fra')
    with pytest.raises(LanguageReverseError):
        Language.fromalpha3b('zzz')
    with pytest.raises(LanguageConvertError):
        Language('aaa').alpha3b
    for row in LANGUAGE_MATRIX:
        if row.alpha3b:
            assert Language.fromalpha3b(row.alpha3b).alpha3 == row.alpha3


def test_converter_alpha3t():
    assert Language('fra').alpha3t == 'fra'
    assert Language.fromalpha3t('fra') == Language('fra')
    assert Language.fromcode('fra', 'alpha3t') == Language('fra')
    with pytest.raises(LanguageReverseError):
        Language.fromalpha3t('zzz')
    with pytest.raises(LanguageConvertError):
        Language('aaa').alpha3t
    for row in LANGUAGE_MATRIX:
        if row.alpha3t:
            assert Language.fromalpha3t(row.alpha3t).alpha3 == row.alpha3


def test_converter_name():
    assert Language('eng').name == 'English'
    assert Language.fromname('English') == Language('eng')
    assert Language.fromcode('English', 'name') == Language('eng')
    with pytest.raises(LanguageReverseError):
        Language.fromname('Zzzzzzzzz')


def test_converter_name_alternate_spellings():
    # Alternate ISO 639-3 spellings resolve through fromname (issues #22, #23, #31).
    assert Language.fromname('Pashto') == Language('pus')  # issue #22
    assert Language.fromname('Pushto') == Language('pus')
    assert Language.fromname('Divehi') == Language('div')  # issue #23
    assert Language.fromname('Dhivehi') == Language('div')
    assert Language.fromname('Maldivian') == Language('div')
    assert Language.fromname('Flemish') == Language('nld')  # issue #31
    # Lookups stay case-insensitive.
    assert Language.fromname('pashto') == Language('pus')
    # The forward (display) name is still the canonical ISO 639-3 reference name.
    assert Language('pus').name == 'Pushto'
    assert Language('div').name == 'Dhivehi'
    assert Language('nld').name == 'Dutch'
    for row in LANGUAGE_MATRIX:
        assert Language.fromname(row.name).alpha3 == row.alpha3


def test_converter_name_common_aliases():
    # Colloquial common names not present in any ISO source still resolve (issue #24).
    assert Language.fromname('Greek') == Language('ell')
    assert Language.fromname('greek') == Language('ell')
    # The forward name keeps the disambiguating ISO 639-3 reference name.
    assert Language('ell').name == 'Modern Greek (1453-)'


def test_converter_scope():
    assert language_converters['scope'].codes == {'I', 'S', 'M'}
    assert Language('eng').scope == 'individual'
    assert Language('und').scope == 'special'


def test_converter_type():
    assert language_converters['type'].codes == {'C', 'E', 'H', 'L', 'S'}
    assert Language('eng').type == 'living'
    assert Language('und').type == 'special'


@pytest.mark.parametrize(
    'use',
    [
        lambda: Language('fra').opensubtitles,
        lambda: Language.fromopensubtitles('fre'),
        lambda: Language.fromcode('fre', 'opensubtitles'),
        lambda: language_converters['opensubtitles'],
    ],
)
def test_converter_opensubtitles_deprecated(use):
    language_converters.converters.pop('opensubtitles', None)
    with pytest.warns(DeprecationWarning, match='opensubtitles converter is deprecated') as warnings:
        use()
    assert [warning.filename for warning in warnings] == [__file__]


@pytest.mark.filterwarnings('ignore:The opensubtitles converter:DeprecationWarning')
def test_converter_opensubtitles_from_code_without_name():
    language_converters.converters.pop('opensubtitles', None)
    namespace = {'__builtins__': {}, 'language': Language('fra')}
    assert eval('language.opensubtitles', namespace) == 'fre'


@pytest.mark.filterwarnings('ignore:The opensubtitles converter:DeprecationWarning')
def test_converter_opensubtitles():
    assert Language('fra').opensubtitles == Language('fra').alpha3b
    assert Language('por', 'BR').opensubtitles == 'pob'
    assert Language('zho', 'TW').opensubtitles == 'zht'
    assert Language.fromopensubtitles('fre') == Language('fra')
    assert Language.fromopensubtitles('pob') == Language('por', 'BR')
    assert Language.fromopensubtitles('zht') == Language('zho', 'TW')
    assert Language.fromopensubtitles('pb') == Language('por', 'BR')
    # ISO 639-3 now has a dedicated code for Montenegrin ('cnr', added 2017),
    # but the OpenSubtitles 'mne' code is still mapped to Serbian from
    # Montenegro for backward compatibility.
    assert Language.fromopensubtitles('mne') == Language('srp', 'ME')
    assert Language('spa', region='419').opensubtitles == 'spl'
    assert Language('fra', region='419').opensubtitles == 'fre'
    assert Language.fromopensubtitles('spl') == Language('spa', region='419')
    assert Language.fromcode('pob', 'opensubtitles') == Language('por', 'BR')
    with pytest.raises(LanguageReverseError):
        Language.fromopensubtitles('zzz')
    with pytest.raises(LanguageConvertError):
        Language('aaa').opensubtitles

    # test with all the LANGUAGES from the opensubtitles api
    # downloaded from: https://www.opensubtitles.org/addons/export_languages.php
    with files('babelfish').joinpath('data/opensubtitles_languages.txt').open('rb') as f:
        f.readline()
        for raw_line in f:
            idlang, alpha2, _, upload_enabled, web_enabled = raw_line.decode('utf-8').strip().split('\t')
            if not int(upload_enabled) and not int(web_enabled):
                # do not test LANGUAGES that are too esoteric / not widely available
                continue
            assert Language.fromopensubtitles(idlang).opensubtitles == idlang
            if alpha2:
                assert Language.fromopensubtitles(idlang) == Language.fromopensubtitles(alpha2)


@pytest.mark.filterwarnings('ignore:The opensubtitles converter:DeprecationWarning')
def test_converter_opensubtitles_codes():
    converter = language_converters['opensubtitles']
    assert isinstance(converter, OpenSubtitlesConverter)
    for code in converter.from_opensubtitles:
        assert code in converter.codes


def test_register_converter():
    class TestConverter(LanguageReverseConverter):
        def __init__(self):
            self.to_test = {'fra': 'test1', 'eng': 'test2'}
            self.from_test = {'test1': 'fra', 'test2': 'eng'}

        def convert(self, alpha3, country=None, script=None):
            if alpha3 not in self.to_test:
                raise LanguageConvertError(alpha3, country, script)
            return self.to_test[alpha3]

        def reverse(self, code):
            if code not in self.from_test:
                raise LanguageReverseError(code)
            return (self.from_test[code], None)

    language = Language('fra')
    assert not hasattr(language, 'test')
    language_converters['test'] = TestConverter()
    assert hasattr(language, 'test')
    assert 'test' in language_converters
    assert Language('fra').test == 'test1'
    assert Language.fromtest('test2').alpha3 == 'eng'
    del language_converters['test']
    assert 'test' not in language_converters
    with pytest.raises(AttributeError, match="has no attribute 'fromtest'"):
        Language.fromtest('test1')
    with pytest.raises(AttributeError):
        Language('fra').test


@pytest.mark.parametrize('name', ['fromunknown', 'fromscope', 'fromtype'])
def test_no_reverse_converter(name):
    assert not hasattr(Language, name)
    with pytest.raises(AttributeError, match=f"has no attribute '{name}'"):
        getattr(Language, name)


class BrokenConverter(LanguageReverseConverter):
    def __init__(self):
        raise KeyError('setting')


def test_converter_load_error():
    entry_point = f'broken = {__name__}:BrokenConverter'
    language_converters.register(entry_point)
    try:
        with pytest.raises(KeyError, match='setting'):
            Language.frombroken('fr')
    finally:
        language_converters.unregister(entry_point)


class InstalledConverter(LanguageEquivalenceConverter):
    SYMBOLS: ClassVar[dict[str, str]] = {'fra': 'baguette'}


def test_installed_converter(tmp_path, monkeypatch):
    dist_info = tmp_path / 'example-1.0.dist-info'
    dist_info.mkdir()
    dist_info.joinpath('entry_points.txt').write_text(
        f'[babelfish.language_converters]\ninstalled = {__name__}:InstalledConverter\n'
    )
    monkeypatch.syspath_prepend(tmp_path)
    monkeypatch.setattr(language_converters, 'converters', {})
    assert Language('fra').installed == 'baguette'
    assert Language.frominstalled('baguette') == Language('fra')


def test_converter_with_region():
    class RegionConverter(LanguageReverseConverter):
        def convert(self, alpha3, country=None, script=None, region=None):
            return f'{alpha3}/{region}'

        def reverse(self, code):
            alpha3, region = code.split('/')
            return alpha3, None, None, region

    language_converters['place'] = RegionConverter()
    try:
        assert Language('spa', region='419').place == 'spa/419'
        assert Language.fromplace('spa/419') == Language('spa', region='419')
    finally:
        del language_converters['place']


def test_converter_without_region():
    class OldConverter(LanguageReverseConverter):
        def convert(self, alpha3, country=None, script=None):
            return alpha3

        def reverse(self, code):
            return code, None, None

    language_converters['old'] = OldConverter()
    try:
        assert Language('spa', region='419').old == 'spa'
        assert Language.fromold('spa') == Language('spa')
    finally:
        del language_converters['old']
