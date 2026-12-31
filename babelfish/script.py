from __future__ import annotations

from dataclasses import dataclass
from importlib.resources import files
from typing import NamedTuple


class IsoScript(NamedTuple):
    code: str
    number: str
    name: str
    french_name: str
    pva: str
    unicode_version: str
    date: str


SCRIPTS: dict[str, str] = {}
SCRIPT_MATRIX: list[IsoScript] = []


with files('babelfish').joinpath('data/iso15924.txt').open('rb') as f:
    f.readline()
    for raw_line in f:
        line = raw_line.decode('utf-8').strip()
        if not line or line.startswith('#'):
            continue
        script = IsoScript._make(line.split(';'))
        SCRIPT_MATRIX.append(script)
        SCRIPTS[script.code] = script.name


@dataclass(frozen=True)
class Script:
    """A script, from its ISO 15924 code."""

    script: str

    def __post_init__(self) -> None:
        if self.script not in SCRIPTS:
            msg = f'{self.script!r} is not a valid script'
            raise ValueError(msg)

    @property
    def code(self) -> str:
        return self.script

    @property
    def name(self) -> str:
        return SCRIPTS[self.code]

    # A dataclass would only be equal to an instance of its exact class, not of a subclass
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Script):
            return NotImplemented
        return self.script == other.script

    def __repr__(self) -> str:
        return f'<Script [{self}]>'

    def __str__(self) -> str:
        return self.code
