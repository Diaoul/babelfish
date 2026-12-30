import doctest
from pathlib import Path

README = Path(__file__).parent.parent / 'README.md'


def test_readme():
    # doctest would read a closing fence as expected output
    text = README.read_text(encoding='utf-8').replace('```', '')
    examples = doctest.DocTestParser().get_doctest(text, {}, README.name, str(README), 0)
    results = doctest.DocTestRunner().run(examples)
    assert results.attempted > 0
    assert results.failed == 0
