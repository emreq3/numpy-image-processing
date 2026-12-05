# Integration validation record

Executed locally on 5 December 2026. This records actual checks, not remote CI status.

| Check | Outcome |
|---|---|
| Original archive inventory | All 35 files inspected; original hashes recorded |
| Original PPTX and PDF | 37 slides/pages each; every slide rendered and visually inspected |
| Primary Python environment | Python 3.12.14, NumPy 2.3.5; 27/27 unit tests passed |
| Clean virtual environment | Python 3.12.14, NumPy 2.5.5, Pillow 12.3.0; 27/27 tests passed |
| Clean workflow | Full `main.py` generation from `/tmp`, outside checkout CWD, succeeded |
| Independent tasks | Each numbered `demo.py` succeeded from `/tmp` in clean venv |
| Canonical image | Byte-identical to archived high-resolution input; RGB (1536,1084,3) uint8 |
| Results | Ten PNGs validated against independent transformations of shared input |
| Five blur experiments | k=3,7,15,31,61 outputs exactly equal archived PNG pixels |
| Original math | All 9 small and 25 large matrix window totals independently recalculated; RGB totals verified |
| Benchmark | All 9 method/kernel pairs checked for equivalence before timing, then measured five times |
| Final presentation | 43 slides, matching PDF exported from PPTX; every slide visually reviewed |
| Other presentations | Each contains only a zero-byte `.gitkeep` |

The seven original Box Blur tests are preserved with only their import changed.
Six additional Box Blur tests, eight Brightness tests and six Negative tests bring
the total to 27. One newly written boundary test initially contained incorrect
expected values; direct enumeration gave sums 795,1050,1320,1560, and expectations
were corrected to 88,116,146,173 after division by 9. No implementation was changed
to satisfy the erroneous expectation. The final complete suite passed.

The original `main.py`'s `kedi.png` actually exists in this archive; the defect is
its dependence on the shell working directory and mismatch with the shared
canonical input, rather than a universally missing source file. The mathematical
negative operation `255 - img` was already correct and is retained.

Current benchmark and historical measurements are separate files under
`03_box_blur/results/`. Full environment metadata accompanies current results.
Windows/macOS execution is covered by the CI configuration but was not run
locally. No image/software license is inferred; the existing repository was public.
