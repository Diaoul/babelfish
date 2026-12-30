# Copyright (c) 2013 the BabelFish authors. All rights reserved.
# Use of this source code is governed by the 3-clause BSD license
# that can be found in the LICENSE file.
#
from __future__ import annotations

from importlib.metadata import EntryPoint as _EntryPoint
from importlib.metadata import EntryPoints, entry_points
from importlib.resources import files
from typing import IO, Any


def resource_stream(pkg: str, path: str) -> IO[bytes]:
    return files(pkg).joinpath(f'{path}').open('rb')


def iter_entry_points(group: str, **kwargs: Any) -> EntryPoints:
    return entry_points().select(group=group, **kwargs)


class EntryPoint(_EntryPoint):
    @staticmethod
    def parse(eps: str) -> EntryPoint:
        return EntryPoint(*map(str.strip, eps.split('=')), None)  # type: ignore[call-arg]

    def resolve(self) -> Any:
        return self.load()
