# 🐠 BabelFish

[![CI](https://github.com/subliminal-org/babelfish/actions/workflows/ci.yaml/badge.svg)](https://github.com/subliminal-org/babelfish/actions/workflows/ci.yaml)
[![PyPI](https://img.shields.io/pypi/v/babelfish)](https://pypi.org/project/babelfish/)
[![Python](https://img.shields.io/pypi/pyversions/babelfish)](https://pypi.org/project/babelfish/)
[![License](https://img.shields.io/pypi/l/babelfish)](https://github.com/subliminal-org/babelfish/blob/main/LICENSE)

Is it `fr`, `fra`, `fre` or `French`? BabelFish is a Python library that turns any of them into the same
language, and back into whichever code you need.

```python
>>> from babelfish import Language
>>> Language.fromalpha2('fr') == Language.fromalpha3b('fre') == Language.fromname('French')
True
>>> Language.fromietf('pt-BR').name
'Portuguese'
```

## ✨ Features

- 🗣️ **Languages** - ISO 639-3, with an optional country or region, and script
- 🌍 **Countries and regions** - ISO 3166-1, and UN M.49 regions such as Latin America
- ✍️ **Scripts** - ISO 15924
- 🔄 **Converters** - Between ISO 639 codes, IETF tags and English names
- 🧩 **Extensible** - Add your own codes with a few lines, or from another package
- 🔒 **Immutable** - Languages compare by value and work as dictionary keys
- 🪶 **Lightweight** - Fully typed, with no dependencies

## 📦 Installation

```sh
uv add babelfish
# or
pip install babelfish
```

## 🚀 Usage

### 🗣️ Languages

Create a language from its 3-letter ISO 639-3 code, with a country, a region or a script if it needs one:

```python
>>> from babelfish import Country, Language, Region, Script
>>> Language('eng')
<Language [en]>
>>> Language('por', 'BR')
<Language [pt-BR]>
>>> Language('zho', 'TW', 'Hant')
<Language [zh-Hant-TW]>
>>> Language('spa', region='419')
<Language [es-419]>
```

Or from any other code, with `from` followed by the converter's name:

```python
>>> Language.fromietf('pt-BR')
<Language [pt-BR]>
>>> Language.fromname('french')
<Language [fr]>
>>> Language.fromalpha3b('ger')
<Language [de]>
```

Then read it in any form:

```python
>>> language = Language('por', 'BR')
>>> str(language)
'pt-BR'
>>> language.alpha2
'pt'
>>> language.name
'Portuguese'
>>> language.country
<Country [BR]>
```

Some languages are part of a larger one, their macrolanguage, which may have an ISO 639-2 code when they have none:

```python
>>> mandarin = Language.fromietf('cmn-Hans')
>>> mandarin.macrolanguage
<Language [zh-Hans]>
>>> mandarin.macrolanguage.alpha3b
'chi'
>>> Language('fra').macrolanguage is None
True
```

Languages, countries, regions and scripts can't be modified, and are never equal to text. Compare two objects, or use
`str()`:

```python
>>> Language('eng') == Language.fromalpha2('en')
True
>>> Language('eng') == 'en'
False
>>> str(Language('eng')) == 'en'
True
```

### 🌍 Countries, regions and scripts

```python
>>> Country('GB').name
'United Kingdom'
>>> Country.fromname('United Kingdom')
<Country [GB]>
>>> Region('419').name
'Latin America and the Caribbean'
>>> Script('Hira').name
'Hiragana'
```

### 🤷 Unknown codes

An invalid code raises a `ValueError`, unless you give a fallback. The undetermined language, `und`, is falsy:

```python
>>> language = Language('xxx', unknown='und')
>>> language
<Language [und]>
>>> bool(language)
False
```

A converter that can't find a match raises a `LanguageReverseError`, which is also a `ValueError`, or a
`LanguageConvertError`. Both are subclasses of `babelfish.Error`:

```python
>>> import babelfish
>>> try:
...     Language.fromalpha2('xx')
... except babelfish.LanguageReverseError:
...     print('No such language')
No such language
```

## 🔄 Converters

| Converter | `Language('fra')` | Create from it |
| :-------- | :---------------- | :------------: |
| `alpha2` (ISO 639-1) | `fr` | ✅ |
| `alpha3b` (ISO 639-2/B) | `fre` | ✅ |
| `alpha3t` (ISO 639-2/T) | `fra` | ✅ |
| `name` | `French` | ✅ |
| `opensubtitles` (deprecated, removed in 0.8.0) | `fre` | ✅ |
| `scope` | `individual` | ❌ |
| `type` | `living` | ❌ |

IETF tags ([BCP 47](https://www.rfc-editor.org/info/bcp47)) are built in rather than a converter: use
`Language.fromietf()` to read one and `str()` to write one. It reads a language, a script, and a country or a region,
such as `zh-Hant-TW` or `es-419`. A deprecated code gives its replacement, such as `he` for `iw`. Any other tag raises a
`ValueError`:

- extended languages, variants, extensions and private use, such as `zh-yue`, `de-1996` or `en-u-ca-gregory`
- groups of languages and private-use languages, such as `ber` or `qaa`
- deprecated codes without a single replacement, such as `en-AN`
- two-letter regions that are not an ISO 3166-1 country, such as `en-EU`

### 🧩 Write your own

Map ISO 639-3 codes to yours, and register the converter under the name you want:

```python
>>> class EmojiConverter(babelfish.LanguageEquivalenceConverter):
...     SYMBOLS = {'fra': '🥖', 'ita': '🍕'}
>>> babelfish.language_converters['emoji'] = EmojiConverter()
>>> Language('fra').emoji
'🥖'
>>> Language.fromemoji('🍕')
<Language [it]>
```

For more control, such as using the country or the region, subclass `LanguageReverseConverter` instead.

To provide a converter from your own package, declare an entry point and BabelFish finds it by itself:

```toml
[project.entry-points."babelfish.language_converters"]
emoji = "mypackage.converters:EmojiConverter"
```

## 💡 Used by

- [subliminal](https://github.com/subliminal-org/subliminal) - Subtitles, faster than your thoughts
- [GuessIt](https://github.com/guessit-io/guessit) - Extract information from video file names
- [KnowIt](https://github.com/ratoaq2/knowit) - Extract metadata from media files

## 🤝 Contributing

Read the [contributing guidelines](https://github.com/subliminal-org/.github/blob/main/CONTRIBUTING.md) first. With
[uv](https://docs.astral.sh/uv/) installed:

```sh
uv run pytest --cov      # run the tests, README examples included
uv run ruff format       # format the code
uv run ruff check --fix  # lint, and fix what can be fixed
uv run ty check          # check types
```

Changes in each version are in the [changelog](https://github.com/subliminal-org/babelfish/blob/main/CHANGELOG.md).

## 📚 Data sources

| Data | Source |
| :--- | :----- |
| Languages (ISO 639) | [iso639-3.sil.org](https://iso639-3.sil.org) |
| Scripts (ISO 15924) | [unicode.org/iso15924](https://www.unicode.org/iso15924/) |
| Countries (ISO 3166-1) and regions (UN M.49) | [IANA Language Subtag Registry](https://www.iana.org/assignments/language-subtag-registry) |

Codes and names are kept up to date with these sources, so any release can add, rename or retire some.

## 📄 License

[BSD 3-Clause](https://github.com/subliminal-org/babelfish/blob/main/LICENSE) © the BabelFish authors and contributors.
The data has its own terms, see the [notice](https://github.com/subliminal-org/babelfish/blob/main/NOTICE).
