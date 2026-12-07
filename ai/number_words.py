"""Recognize written cardinal numbers and convert them to numeric values."""

import re

_SMALL = dict(zip(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(),
    range(21), strict=True,
))
_TENS = dict(zip("thirty forty fifty sixty seventy eighty ninety".split(), range(30, 100, 10), strict=True))
_SCALES = {"hundred": 100, "thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
_WORDS = (*_SMALL, *_TENS, *_SCALES)
_TOKEN = "(?:" + "|".join(_WORDS) + ")"
WORD_NUMBER = re.compile(rf"\b{_TOKEN}(?:[\s-]+(?:and[\s-]+)?{_TOKEN})*\b", re.I)


def word_value(phrase):
    total = group = 0
    for word in re.findall(r"[a-z]+", phrase.lower()):
        if word == "and":
            continue
        if word == "hundred":
            group = (group or 1) * 100
        elif word in _SCALES:
            total += (group or 1) * _SCALES[word]
            group = 0
        else:
            group += _SMALL[word] if word in _SMALL else _TENS[word]
    return total + group


def word_tokens(text):
    """Yield written cardinals, skipping scale words attached to printed digits."""
    for match in WORD_NUMBER.finditer(text):
        words = match.group().lower().split()
        if len(words) == 1 and words[0] in _SCALES and re.search(r"\d\s*$", text[:match.start()]):
            continue
        yield match, word_value(match.group())
