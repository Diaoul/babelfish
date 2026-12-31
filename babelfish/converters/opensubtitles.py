from __future__ import annotations

import sys
import warnings

from babelfish.exceptions import LanguageReverseError
from babelfish.language import language_converters

from . import CaseInsensitiveDict, LanguageCodes, LanguageReverseConverter


def caller_stacklevel() -> int:
    # Python hides a DeprecationWarning unless it points to the code of the user's script
    frame = sys._getframe(1)
    level = 1
    while frame.f_back is not None and frame.f_globals.get('__name__', '').partition('.')[0] == 'babelfish':
        frame = frame.f_back
        level += 1
    return level


class OpenSubtitlesConverter(LanguageReverseConverter):
    codes: set[str]
    to_opensubtitles: dict[tuple[str, str | None], str]
    from_opensubtitles: CaseInsensitiveDict[LanguageCodes]

    def __init__(self) -> None:
        warnings.warn(
            'The opensubtitles converter is deprecated and will be removed in babelfish 0.8.0',
            DeprecationWarning,
            stacklevel=caller_stacklevel(),
        )
        self.alpha3b_converter = language_converters['alpha3b']
        self.alpha2_converter = language_converters['alpha2']
        self.to_opensubtitles = {
            ('por', 'BR'): 'pob',
            ('gre', None): 'ell',
            ('srp', None): 'scc',
            ('srp', 'ME'): 'mne',
            ('chi', 'TW'): 'zht',
            ('spa', '419'): 'spl',
        }
        self.from_opensubtitles = CaseInsensitiveDict(
            {
                'pob': ('por', 'BR', None),
                'pb': ('por', 'BR', None),
                'ell': ('ell', None, None),
                'scc': ('srp', None, None),
                'mne': ('srp', 'ME', None),
                'zht': ('zho', 'TW', None),
                'spl': ('spa', None, None, '419'),
            },
        )
        self.codes = self.alpha2_converter.codes | self.alpha3b_converter.codes | set(self.from_opensubtitles.keys())

    def convert(
        self,
        alpha3: str,
        country: str | None = None,
        script: str | None = None,
        region: str | None = None,
    ) -> str:
        alpha3b = self.alpha3b_converter.convert(alpha3, country, script)
        return self.to_opensubtitles.get((alpha3b, country or region), alpha3b)

    def reverse(self, code: str) -> LanguageCodes:
        if code in self.from_opensubtitles:
            return self.from_opensubtitles[code]
        for conv in [self.alpha3b_converter, self.alpha2_converter]:
            try:
                return conv.reverse(code)
            except LanguageReverseError:
                pass
        raise LanguageReverseError(code)
