# Changelog

## [0.7.0](https://github.com/subliminal-org/babelfish/compare/0.6.1...0.7.0) (2027-01-01)


### ⚠ BREAKING CHANGES

* the unknown argument of Language can no longer be positional, use Language('xxx', unknown='und').
* Language.fromfoo and Country.fromfoo raise an AttributeError instead of a KeyError when there is no foo converter.
* languages, countries and scripts are no longer equal to text, use str(language) == 'en' instead of language == 'en'
* languages, countries and scripts are immutable, create a new one instead of changing it
* languages, countries and scripts pickled with 0.6 can't be loaded, clear any cache that holds them
* COUNTRY_MATRIX rows end with other_names, and SCRIPT_MATRIX rows have unicode_version before date
* babelfish.basestr and babelfish.compat are removed
* country names are no longer in capitals and are up to date, such as Eswatini instead of SWAZILAND. The names in the form KOREA, REPUBLIC OF are no longer found.
* str() of a language with a country and a script puts the script first, as in zh-Hans-CN instead of zh-CN-Hans.
* the asw, mrd and shl language codes, retired from ISO 639-3, are no longer valid.
* 152 language codes retired from ISO 639-3 are no longer valid, some languages have a new name, and the ancient language type is now historical.
* Python 3.8, 3.9 and 3.10 are no longer supported.

### Features

* babelfish.basestr and babelfish.compat are removed ([75d25fa](https://github.com/subliminal-org/babelfish/commit/75d25fa3772ddfcb2bcd1b1a5c016e80927f8541))
* COUNTRY_MATRIX rows end with other_names, and SCRIPT_MATRIX rows have unicode_version before date ([75d25fa](https://github.com/subliminal-org/babelfish/commit/75d25fa3772ddfcb2bcd1b1a5c016e80927f8541))
* deprecate the opensubtitles converter ([c2b3804](https://github.com/subliminal-org/babelfish/commit/c2b3804cb37be4f27d61bc65c3fe1cf1d692b45b)), refs [#20](https://github.com/subliminal-org/babelfish/issues/20)
* find languages by their alternate names ([#55](https://github.com/subliminal-org/babelfish/issues/55)) ([262d711](https://github.com/subliminal-org/babelfish/commit/262d711598cce583aa0616ca4188b023024fec8c)), refs [#22](https://github.com/subliminal-org/babelfish/issues/22) [#23](https://github.com/subliminal-org/babelfish/issues/23) [#24](https://github.com/subliminal-org/babelfish/issues/24)
* give the macrolanguage of a language ([#91](https://github.com/subliminal-org/babelfish/issues/91)) ([a5ce753](https://github.com/subliminal-org/babelfish/commit/a5ce7539df217a55aa4e167caad882007d1dc531))
* languages, countries and scripts are immutable, create a new one instead of changing it ([75d25fa](https://github.com/subliminal-org/babelfish/commit/75d25fa3772ddfcb2bcd1b1a5c016e80927f8541))
* languages, countries and scripts are no longer equal to text, use str(language) == 'en' instead of language == 'en' ([75d25fa](https://github.com/subliminal-org/babelfish/commit/75d25fa3772ddfcb2bcd1b1a5c016e80927f8541))
* languages, countries and scripts pickled with 0.6 can't be loaded, clear any cache that holds them ([75d25fa](https://github.com/subliminal-org/babelfish/commit/75d25fa3772ddfcb2bcd1b1a5c016e80927f8541))
* require Python 3.11 and build with uv ([004d870](https://github.com/subliminal-org/babelfish/commit/004d87052e3b93a797c6b67834effd8d598bc51f))
* support regions in converters ([f3eec7c](https://github.com/subliminal-org/babelfish/commit/f3eec7c65c16804c9f1b2f5446a7ec235eb561d3))
* support regions in IETF tags and write them in BCP 47 order ([#57](https://github.com/subliminal-org/babelfish/issues/57)) ([13cdd5f](https://github.com/subliminal-org/babelfish/commit/13cdd5f5491c4beca19a79100ef3415054c83090)), refs [#43](https://github.com/subliminal-org/babelfish/issues/43)
* type the from methods and the data rows ([#78](https://github.com/subliminal-org/babelfish/issues/78)) ([927fcaf](https://github.com/subliminal-org/babelfish/commit/927fcafb6d8fd3b99045b75b5de7eb778896fb3a))
* update the ISO 639-3 data ([#53](https://github.com/subliminal-org/babelfish/issues/53)) ([cbf92be](https://github.com/subliminal-org/babelfish/commit/cbf92bebfe3e9a908075e91f513f963510468058)), refs [#52](https://github.com/subliminal-org/babelfish/issues/52)
* update the ISO 639-3 data ([#63](https://github.com/subliminal-org/babelfish/issues/63)) ([d408427](https://github.com/subliminal-org/babelfish/commit/d408427341f37817e6a81a14ee97dc7c7af4d6b6))
* update the script data and keep all standard data up to date ([#64](https://github.com/subliminal-org/babelfish/issues/64)) ([33f6c15](https://github.com/subliminal-org/babelfish/commit/33f6c15628891d4059b7b3a4a112f9d1368febdf))
* use the country names of the IANA registry ([#65](https://github.com/subliminal-org/babelfish/issues/65)) ([d235339](https://github.com/subliminal-org/babelfish/commit/d23533930f4d895d26cff56106cf1d38c5b16fb2))


### Bug Fixes

* accept the script before the region in IETF tags ([#60](https://github.com/subliminal-org/babelfish/issues/60)) ([abc3c18](https://github.com/subliminal-org/babelfish/commit/abc3c180b413a49bc1c2420a05f631d7355987b9)), refs [#59](https://github.com/subliminal-org/babelfish/issues/59)
* let an instance of a subclass equal the same language again ([#77](https://github.com/subliminal-org/babelfish/issues/77)) ([4eddab6](https://github.com/subliminal-org/babelfish/commit/4eddab6fc3be5ad85a56ab4ad820f19c2b22eebb))
* let code without a module name use the opensubtitles converter ([#86](https://github.com/subliminal-org/babelfish/issues/86)) ([45a71b9](https://github.com/subliminal-org/babelfish/commit/45a71b905b30879fede6cc41030544c758aed6e4))
* raise consistent errors for unknown codes and converters ([#76](https://github.com/subliminal-org/babelfish/issues/76)) ([1d2047c](https://github.com/subliminal-org/babelfish/commit/1d2047c0afe543b2ce0086c909ca2a0dba2f44c1))
* remove the unknown attribute of Language ([#87](https://github.com/subliminal-org/babelfish/issues/87)) ([cb09e33](https://github.com/subliminal-org/babelfish/commit/cb09e33b2b911a49e3bba433a03bdc03357bf4e1))
* show the error of a converter that fails to load ([#85](https://github.com/subliminal-org/babelfish/issues/85)) ([25c29c0](https://github.com/subliminal-org/babelfish/commit/25c29c0e37dd039fe6b58cdc78c86f5869468eab))
* show the opensubtitles deprecation warning in scripts ([#79](https://github.com/subliminal-org/babelfish/issues/79)) ([e38c9c4](https://github.com/subliminal-org/babelfish/commit/e38c9c46d0216497d5e4f3a203697b00b2f9d419))
* strip the line ending of language comments ([#71](https://github.com/subliminal-org/babelfish/issues/71)) ([923f806](https://github.com/subliminal-org/babelfish/commit/923f806ffcfbca7a0210fec99ae76891b89fdcd6))
* take the region and unknown arguments of Language by keyword only ([#75](https://github.com/subliminal-org/babelfish/issues/75)) ([ab00faf](https://github.com/subliminal-org/babelfish/commit/ab00faf512130c6d140c1b8d82629952f5655f66))


### Documentation

* allow Greek as the only hand-made name ([#74](https://github.com/subliminal-org/babelfish/issues/74)) ([e9772c6](https://github.com/subliminal-org/babelfish/commit/e9772c6ef681ea4147b93535e034396f7e58f1bd))
* credit the sources of the data ([#82](https://github.com/subliminal-org/babelfish/issues/82)) ([e2ac457](https://github.com/subliminal-org/babelfish/commit/e2ac4576b065532a53f0feef1118985b0cf25baa))
* describe what the package does ([88be099](https://github.com/subliminal-org/babelfish/commit/88be099255abf01058811b9fc9393db097c85bc1))
* explain how to compare languages ([#80](https://github.com/subliminal-org/babelfish/issues/80)) ([75d25fa](https://github.com/subliminal-org/babelfish/commit/75d25fa3772ddfcb2bcd1b1a5c016e80927f8541))
* fix the copyright line of the license ([b6f1865](https://github.com/subliminal-org/babelfish/commit/b6f1865d8db7b3ccee4b2e2db7f1af35678adee7))
* point the links to subliminal-org ([f9563da](https://github.com/subliminal-org/babelfish/commit/f9563da2abc117405cc906ad392d86faf5154923))
* rework the README ([2ea1be4](https://github.com/subliminal-org/babelfish/commit/2ea1be4d82e56486c8beab5e4f77ba3e340c8382))
* say which IETF tags can be read ([#84](https://github.com/subliminal-org/babelfish/issues/84)) ([241605d](https://github.com/subliminal-org/babelfish/commit/241605d26b48e2a2e076933bffb63cc70798552c))
* simplify docstrings and remove Sphinx leftovers ([#70](https://github.com/subliminal-org/babelfish/issues/70)) ([badf0e0](https://github.com/subliminal-org/babelfish/commit/badf0e0bdaf0760072eb557f00d2880f8f9d3d71))

## 0.6.1
**release date:** 2024-05-09

* Bump dependencies
* Replace pkg_resources with importlib

## 0.6.0
**release date:** 2021-08-09

**WARNING:** Backward incompatible changes

* Use poetry as build system
* Use pytest as test runner
* Move documentation to README
* Use GitHub Actions CI

## 0.5.5
**release date:** 2015-10-31

* Fix hasattr on Country object when called with an invalid attribute

## 0.5.4
**release date:** 2015-01-24

* Fix setuptools deprecation warning

## 0.5.3
**release date:** 2014-06-22

* Better equality semantics for Language, Country, Script

## 0.5.2
**release date:** 2014-05-25

* BabelFish objects (Language, Country, Script) are now picklable
* Added support for Python 3.4

## 0.5.1
**release date:** 2014-01-26

* Add a register method to ConverterManager to register without loading

## 0.5.0
**release date:** 2014-01-25

**WARNING:** Backward incompatible changes

* Simplify converter management with ConverterManager class
* Make babelfish usable in place
* Add Python 2.6 / 3.2 compatibility

## 0.4.0
**release date:** 2013-11-21

**WARNING:** Backward incompatible changes

* Add converter support for Country
* Language/country reverse name detection is now case-insensitive
* Add alpha3t, scope and type converters
* Use lazy loading of converters

## 0.3.0
**release date:** 2013-11-09

* Add support for scripts
* Improve built-in converters
* Add support for ietf

## 0.2.1
**release date:** 2013-11-03

* Fix reading of data files

## 0.2.0
**release date:** 2013-10-31

* Add str method
* More explicit exceptions
* Change repr format to use ascii only

## 0.1.5
**release date:** 2013-10-21

* Add a fromcode method on Language class
* Add a codes attribute on converters

## 0.1.4
**release date:** 2013-10-20

* Fix converters not raising NoConversionError

## 0.1.3
**release date:** 2013-09-29

* Fix source distribution

## 0.1.2
**release date:** 2013-09-29

* Add missing files to source distribution

## 0.1.1
**release date:** 2013-09-28

* Fix python3 support

## 0.1
**release date:** 2013-09-28

* Initial version
