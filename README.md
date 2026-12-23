# Fastest Run-Length Decoder in Python 3.13

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/waz5211/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/rank.svg)](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/waz5211/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/reward.svg)](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

A minimal, speed-first Python program for the make.fun bounty
[Fastest Run-Length Decoder in Python 3.13](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8).
It reads one line of run-length pairs — a lowercase letter followed by a
positive decimal count, e.g. `a3b2c1` — and writes the decoded string
(`aaabbc`) followed by a single newline. Correct entries are ranked by
least CPU time, so the program is built to do as little Python-level work
per pair as possible.

## Approach

Everything per-pair runs in C; there is no Python loop over the pairs and
no `re` import (loading `re` costs more CPU than decoding a small input):

1. Two `str.translate` passes split the line apart. Deleting the digits
   leaves the letters in order; turning the letters into spaces lets
   `str.split` cut out the count strings.
2. Counts repeat a lot — only a few hundred distinct values in a
   100,000-pair line — so each distinct count is parsed once and cached
   in a dict subclass whose `__missing__` parses and stores new counts.
   `map(cache.__getitem__, counts)` converts every count in C instead of
   calling `int()` 100,000 times.
3. `map(mul, letters, counts)` repeats each letter its count of times in
   C, and a single `join` assembles the answer. `mul` comes from
   `_operator`, the C module behind `operator`, to avoid importing the
   pure-Python `operator` wrapper on every timed run.
4. When every count is a single digit, steps 1–2's split/cache pass is
   skipped: each pair is one letter plus at least one digit, so a body
   of exactly `2 * pairs` characters proves every count has one digit.
   The digit bytes are then isolated with one `bytes.translate` and
   `map(sub, digits, b"0" * pairs)` converts them to ints in C.
   Detection is two `endswith` checks, so mixed-width inputs (both
   large public examples) pay nothing measurable for it.

## Benchmark

Alternatives were timed in-process on the kit's two large public examples
(p1: 72,000 pairs decoding to 523,208 letters; p2: 100,000 pairs decoding
to 1,000,000 letters), best of 15–21 runs, local Python 3.12.3 (the grader
runs Python 3.13):

| Method | p1-practice | p2-large |
| --- | ---: | ---: |
| **This entry (translate + split + count cache + `map(mul)`)** | **6.9 ms** | **8.4 ms** |
| translate + split, list comprehension with `int()` per count | 10.2 ms | 12.7 ms |
| byte-by-byte Python loop | 10.4 ms | 13.3 ms |
| `re.findall` pairs + list comprehension | 18.9 ms | 25.9 ms |

The count cache is the biggest single win (about 30%): `int()` parsing
dominates the plain translate/split method, and caching removes it for
all but the few hundred distinct count values.

A later revision added the single-digit fast path (step 4) after
re-profiling: a full-bytes pipeline, pre-seeding the count cache,
`str.__mul__`, `starmap`, a repeated-string cache, and `os.writev`
were all tried and were neutral or slower, so none were kept. Same
session, interleaved best-of-15: p1 7.3 ms before and after, p2 9.3 ms
before and after (both mixed-width, fast path not taken), and a
synthetic 100,000-pair all-single-digit input 8.4 ms → 7.5 ms
(about 11% faster).

All six public examples in the kit (including the 1,000,000-letter
single-pair case and the 100,000-pair full-size case) reproduce the
reference outputs byte for byte.

## Run

The grader places one input file in `/input` and expects the answer in
`/output` under the same id:

```sh
python3 main.py
# reads  /input/<id>.in   (the only file in /input)
# writes /output/<id>.out (decoded string + one LF; /output is created if missing)
```

Standard library only, single file `main.py`, no network.

## License

MIT — see [LICENSE](LICENSE).
