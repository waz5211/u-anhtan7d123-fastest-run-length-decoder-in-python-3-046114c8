"""Fastest run-length decoder.

Reads the single ``/input/<id>.in`` file, which holds one line of
run-length pairs (a lowercase letter followed by a positive decimal
count, e.g. ``a3b2c1``), and writes the decoded string plus one LF to
``/output/<id>.out``.

Speed notes (entries are ranked by least CPU time):

* No ``re`` import: loading it costs more CPU than decoding a small
  input, and a regex scan is slower than the ``str.translate`` passes
  below on large inputs too.
* Two C-level ``str.translate`` passes split the line apart: deleting
  the digits leaves the letters in order, and turning the letters into
  spaces lets ``str.split`` cut out the count strings.
* Counts repeat a lot (only a few hundred distinct values in a
  100,000-pair line), so they are parsed once and cached in a dict;
  ``map`` with the dict's ``__getitem__`` converts every count in C,
  and ``__missing__`` parses and stores each new count on first sight.
* ``map(mul, letters, counts)`` repeats each letter its count of times
  in C, and one ``join`` assembles the answer.  ``mul`` is taken from
  ``_operator``, the C module behind ``operator``, to avoid importing
  the pure-Python ``operator`` wrapper on every timed run.
"""

from os import listdir, makedirs
from _operator import mul

# Translate tables, keyed by code point.
_DELETE_DIGITS = dict.fromkeys(range(48, 58))  # '0'-'9' -> deleted
_DELETE_DIGITS[10] = None  # trailing LF -> deleted
_DELETE_DIGITS[13] = None  # tolerate a CR before it
_LETTER_TO_SPACE = dict.fromkeys(range(97, 123), 32)  # 'a'-'z' -> ' '


class _CountCache(dict):
    """Maps a count string to its int value, parsing each once."""

    def __missing__(self, text):
        value = int(text)
        self[text] = value
        return value


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        line = handle.read().decode()

    cache = _CountCache()
    decoded = "".join(
        map(
            mul,
            line.translate(_DELETE_DIGITS),
            map(cache.__getitem__, line.translate(_LETTER_TO_SPACE).split()),
        )
    )

    stem = name.rsplit(".", 1)[0] if "." in name else name
    try:
        out = open("/output/" + stem + ".out", "wb")
    except FileNotFoundError:
        makedirs("/output", exist_ok=True)
        out = open("/output/" + stem + ".out", "wb")
    with out:
        out.write(decoded.encode())
        out.write(b"\n")


main()
