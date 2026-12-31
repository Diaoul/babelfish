# AGENTS.md

Read the [contributing guidelines](https://github.com/subliminal-org/.github/blob/main/CONTRIBUTING.md)
first: they set which models may write code and what a pull request must disclose.

- Run `uv run ruff format --check`, `uv run ruff check`, `uv run ty check` and `uv run pytest --cov`
  before you finish. README examples are tests.
- Data comes from published standards only (ISO, SIL, IANA). No demonyms or other hand-made
  lists: those belong in a separate package that registers a converter.
  The only exception is `Greek` in `COMMON_NAMES`: don't remove it or add others.
- Don't edit `babelfish/data/` by hand: `scripts/update_data.py` replaces every file there
  except `opensubtitles_languages.txt`.
- Don't add a runtime dependency.
- Don't edit the version or `CHANGELOG.md`: release-please does.
- A change to the API, or to how codes are read and written, that breaks existing code needs `!` in
  the pull request title. A data update never does, even when it retires a code or changes a name.
