# NumPy Image Processing

A fundamental image processing project implementing brightness adjustment, negative image transformation, and box blur from scratch using NumPy.

The goal is to connect RGB arrays, safe integer arithmetic, local averages and
computational cost to working code. The project contains exactly three processing
tasks. Pillow handles image I/O and comparison layout; all transformations use NumPy.

## Project team

**Gebze Technical University**

| Contributor | Department |
|---|---|
| Emre Yücel | Physics |
| İrem Begüm Danacı | Computer Engineering |
| Nehir Özdemir | Electronics Engineering |

Emre Yücel is responsible for the Box Blur section. Brightness and Negative
responsibilities are not assigned here without verified information. The original
team implementations and all seven original Box Blur tests are retained and
refactored; see the [archive inventory](docs/ARCHIVE_INVENTORY.md).

## Shared original RGB image

<img src="images/cat_original.jpg" alt="Original colorful cat image supplied with the project" width="240">

Every operation starts independently from this same input: **1084 × 1536** pixels,
RGB array **(1536, 1084, 3)**, `uint8`.
$I \in \{0,\ldots,255\}^{H \times W \times 3}$.
The high-resolution source bytes are unchanged. The supplied `.jpg` filename
actually contains WebP data; Pillow detects it correctly.
[Image provenance and resolution comparison](docs/IMAGE_PROVENANCE.md).

## 01 — Brightness and darkness

$$I_{new}(x,y,c)=\operatorname{clip}(I(x,y,c)+\beta,0,255).$$

Positive β brightens; negative β darkens. The original `int16` conversion and
`np.clip` are preserved. β is first clamped to `[-255,255]`, which is mathematically
equivalent for `uint8` input and handles even extremely large integer adjustments.
Direct `uint8` addition is retained **only as an intentionally incorrect example**:
240 + 50 = 290, wraparound gives 34, while correct clipping gives 255.

| Brightness +50 | Darkness −50 |
|---|---|
| <img src="01_brightness/results/brightness_plus50.png" alt="Brightness plus 50" width="220"> | <img src="01_brightness/results/brightness_minus50.png" alt="Brightness minus 50" width="220"> |

[Original PNG](01_brightness/results/original.png) ·
[Intentionally incorrect overflow example](01_brightness/results/overflow_example.png).

## 02 — Negative image transformation

$$I_{negative}(x,y,c)=255-I(x,y,c).$$

Every RGB channel is independent: 0→255, 255→0, 100→155 and 200→55.
Applying the operation twice returns the input exactly. The original `negatif_yap`
function name remains available as an alias; the demo now uses the shared input
instead of a working-directory-dependent `kedi.png` path.

<img src="02_negative/results/negative.png" alt="Negative of the shared original" width="240">

## 03 — Box Blur (mean filtering)

For odd positive k, p=k//2, the kernel has k² equal weights of 1/k². With edge-padded
input P and zero-based row x, column y, channel c:

$$B(x,y,c)=\left\lfloor\frac{1}{k^2}\sum_{i=0}^{k-1}\sum_{j=0}^{k-1}P(x+i,y+j,c)\right\rfloor.$$

Three original algorithms compute the **same exact integer output**:

- `box_blur_reference`: pixel-by-pixel neighborhood sums.
- `box_blur`: k² shifted NumPy slices; kernel-offset loops remain.
- `box_blur_fast`: separable horizontal and vertical prefix-sum differences.

All accumulate with `int64`, divide once using integer floor division, then return
`uint8`. There are no ready-made filtering calls. For this symmetric kernel,
convolution and cross-correlation agree; that does not hold for arbitrary kernels.

**Edge padding** repeats the nearest boundary value and pads only spatial axes.
Output dimensions are preserved without introducing zero-valued neighbors.
Boundary pixels are still filtered and can change.

![Five kernel sizes and original at equal scales](03_box_blur/results/comparison.jpg)

[3×3](03_box_blur/results/box_blur_03.png) ·
[7×7](03_box_blur/results/box_blur_07.png) ·
[15×15](03_box_blur/results/box_blur_15.png) ·
[31×31](03_box_blur/results/box_blur_31.png) ·
[61×61](03_box_blur/results/box_blur_61.png) ·
[Consistent center-crop comparison](03_box_blur/results/comparison_zoom.jpg).

Reference and slicing cost approximately O(HWCk²), plus padding. Prefix sums cost
O((H+k−1)(W+k−1)C) time and auxiliary memory, so they are approximately linear in
image size for fixed/small k, but not independent of k.
[Detailed mathematics and worked examples](03_box_blur/MATHEMATICS.md).

## Repository structure

```text
main.py                         Shared CLI, paths anchored to this file
requirements.txt                NumPy and Pillow only
common/io_utils.py              Image I/O; original Turkish aliases preserved
image_processing/               Importable implementations and shared generators
01_brightness/                  demo.py, results/, team presentation
02_negative/                    demo.py, results/, team presentation
03_box_blur/                    demo.py, benchmark.py, MATHEMATICS.md
  results/                      Five PNGs, comparisons, measurements, test report
  presentation/                 Audited editable PowerPoint and matching PDF
tests/                          Brightness, Negative, Box Blur unit tests
docs/                           Inventory, provenance, audit and original slides
.github/workflows/tests.yml     Windows, Linux, macOS test/smoke matrix
```

Implementations live in a valid Python package; numbered directories separate
results and task entry points without fragile numeric-package imports or `sys.path`
mutation. The individual team presentations are retained in their three section directories.
The combined presentation is available under `presentation/`.

## Installation

Python **3.10 or newer** is required. From the repository root:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Usage

Generate all three result sets:

```bash
python main.py
```

Run tasks independently:

```bash
python 01_brightness/demo.py
python 02_negative/demo.py
python 03_box_blur/demo.py
# Equivalent: python main.py --task brightness|negative|box-blur
```

Default input/output paths are anchored to the repository. These scripts also work
when invoked by absolute path from another working directory. Explicit relative
`--input` and `--output` paths resolve against the repository:

```bash
python main.py --task box-blur --input images/cat_original.jpg --output local-results
python 03_box_blur/benchmark.py
```

For Python use from the repository root:

```python
from image_processing import adjust_brightness, negative, box_blur_fast
from common.io_utils import load_image
image = load_image("images/cat_original.jpg")
bright = adjust_brightness(image, 50)
inverted = negative(image)
blurred = box_blur_fast(image, 15)
```

## Testing

```bash
python -m unittest discover -s tests -v
```

**27 tests passed locally**: 8 Brightness, 6 Negative, 13 Box Blur (including all 7
original tests). They cover clipping, extreme β, negative involution, exact blur
equivalence, hand calculations, boundaries, channels, immutability, dtype and shape.
[Actual local test report](03_box_blur/results/test_report.txt).
The GitHub Actions matrix runs the suite and complete image-generation smoke test;
remote CI status must be checked on GitHub rather than inferred from local results.

## Benchmark summary

Current measurements: 128×128×3 `uint8`, seed 42, five repetitions, median milliseconds.
Every method is checked against the reference before timing.

| Kernel | Reference (ms) | Slicing (ms) | Prefix sum (ms) |
|---|---:|---:|---:|
| 3×3 | 42.849 | 0.449 | 0.886 |
| 7×7 | 54.680 | 1.174 | 0.934 |
| 15×15 | 104.555 | 3.983 | 0.999 |

Python 3.12.14, NumPy 2.3.5, AMD EPYC 9V74, Linux x86_64,
5 December 2026. Slicing wins for 3×3 in this run; prefix sums are not always fastest.
[Full current metadata](03_box_blur/results/benchmark.json) ·
[Current text report](03_box_blur/results/benchmark.txt) ·
[Historical measurements](03_box_blur/results/benchmark_historical.txt).
Timing depends on hardware, versions and system load.

## Combined project presentation

The Turkish **55-slide general presentation** combines the three team decks, adds
a shared title with Emre Yücel, İrem Begüm Danacı and Nehir Özdemir, and presents
pixel/RGB basics once before the three operations. Repeated Box Blur color-introduction
slides are omitted. The complete RGB Box Blur teaching function spans two slides with explanations
beside the code and detailed Turkish speaker notes. Separability, complexity,
benchmark and numerical-validation slides are omitted from the general deck.
Code remains editable, uses fixed monospace spacing and was checked in the PDF.

- [General presentation — editable PowerPoint](presentation/NumPy_Goruntu_Isleme_Genel_Sunum.pptx)
- [General presentation — PDF](presentation/NumPy_Goruntu_Isleme_Genel_Sunum.pdf)
- [Merge notes and reproduction](presentation/README.md)
- [Brightness team presentation](01_brightness/presentation/Pikselden_Parlakliga_Brightness.pptx)
- [Negative team presentation](02_negative/presentation/Goruntu_Isleme_Negatif_Filtre_Sunumu.pptx)

## Box Blur presentation

The Turkish presentation retains all 37 original slides, correct mathematical
examples and diagrams, with six focused additions on the reference method,
separability, prefix sums, complexity, current benchmarks and validation.

- [Editable PowerPoint](03_box_blur/presentation/Pikselden_Evrisime_Box_Blur.pptx)
- [Matching PDF](03_box_blur/presentation/Pikselden_Evrisime_Box_Blur.pdf)
- [Scientific and visual audit](docs/PRESENTATION_AUDIT.md)
- [Original PowerPoint](docs/original_box_blur/Pikselden_Evrisime_Box_Blur.pptx)
- [Original PDF](docs/original_box_blur/Pikselden_Evrisime_Box_Blur.pdf)

Brightness and Negative presentations were subsequently supplied by the team. Their
original files are preserved; all three sections are integrated into the general deck.

## Provenance and rights

The original ZIP is the sole source of project code and imagery. No photograph was
downloaded or generated. Image ownership and redistribution rights are unverified;
no software or image license is assigned by this integration.
