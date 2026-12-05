# Box Blur presentation audit

Audited 5 December 2026. Only the Box Blur presentation was edited. The Brightness
and Negative presentation directories each contain only a zero-byte `.gitkeep`.

## Source inspection and preservation

The 37-slide original PowerPoint and corresponding 37-page PDF were inspected.
The PowerPoint was independently exported with LibreOffice (`soffice`) to PDF;
**every slide of both sources was rendered and visually reviewed**, not just its
text. Original PowerPoint and PDF bytes are retained in `original_box_blur/`.

The original 16:9 design, educational sequence, editable pixel matrices, kernel
and padding diagrams, mathematical depth, channel views and cat image examples
were preserved. All 37 original slides remain in relative order. Six focused
technical slides were inserted; the final deck contains **43 slides**.

## Findings and corrections

| Original slide(s) | Finding | Final treatment |
|---|---|---|
| 6–7 | Hadamard product and subsequent summation correctly distinguished from matrix multiplication | Preserved; no numerical correction needed |
| 8–11 | Convolution indices and the 450/9=50 worked example are correct for the symmetric box kernel | Preserved; explicitly state convolution/cross-correlation equality does not generalize to asymmetric kernels |
| 12–14 | Edge replication examples are correct; the boundary-value implication needed explicit emphasis | State that boundary pixels are still filtered and may change; no artificial zero neighbors |
| 15–17 | 250/9, 310/9 and the nine-window totals are correct | Use approximation signs for truncated decimals and explicitly identify final floor division |
| 18–24 | 5×5 example, 150/9, 650/9 and all 25 displayed averages are correct | Independently recalculated and preserved; clarify that displayed averages precede floor quantization |
| 25–26, 29–31 | RGB channel matrices, sums 1266/550/469, center [140,60,50] and output [140,61,52] are correct | Verified against the supplied canonical image; retained |
| 27 | Refers to `8929.jpg`, absent from the archive | Replace with `images/cat_original.jpg`; retain actual shape (1536,1084,3) |
| 31 | Original mixed-run padding code caption had awkward character spacing | Replace with editable monospace text |
| 32 | Slide uses `float32` accumulation and `/`, unlike the actual `int64` and `//` source | Align code with exact integer implementation; retain k² offset loops and avoid a loop-free claim |
| 33–35 | Correct filtering experiments; zoom coordinates were not explicit and differed from the script's center crop | Embed regenerated outputs and use the same documented 260×260 center crop in every zoom panel |
| Missing topics | Reference code, separability, prefix sums, time/memory analysis, benchmark and validation | Add six concise technical slides; no unrelated algorithms |

No arithmetic error was found in the original worked matrix or RGB examples.
The important scientific correction is the discrepancy between presentation code
and implementation, together with clearer quantization and terminology. We do
not attribute claims or mistakes to individuals without evidence.

## Added technical material

Final slides 32, 34–36, 41–42 cover:

- Reference neighborhood sum with independent RGB channels.
- Kernel separability as an outer product; no intermediate rounding.
- Horizontal then vertical `int64` cumulative sums and window differences.
- Padding-aware time and auxiliary-memory complexity; no k-independent claim.
- Actual current benchmark medians and recalculated reference/fast speedup ratios.
- Thirteen executed Box Blur tests and exact archived-output agreement.

The benchmark uses one clearly identified dataset: seed 42, 128×128×3 uint8,
five repetitions, median milliseconds, Python 3.12.14 / NumPy 2.3.5 on Linux,
AMD EPYC 9V74. Original historical numbers are retained separately and not mixed
into the current table. Slicing is faster for 3×3 in the measured current run.
Speedups are computed from unrounded timings before display (48.4×, 58.6×, 104.6×).

## Visual validation and export

All final slides were rendered and visually inspected for clipping, overlap,
Turkish characters, symbols, equations, code readability, image proportions and
captions. During review, duplicate takeaway text, surviving old zoom pictures and
a validation-slide footer collision were corrected, followed by re-export and
review. The last caption-only correction was checked on slide 31; raster comparison
confirmed the other 42 pages were unchanged from the fully reviewed export.

The final PDF is exported directly from the final editable PowerPoint using
LibreOffice, not constructed as a separate presentation. Both contain 43 matching
pages/slides. Text, code, shapes, matrices and the benchmark table are editable;
original formula diagrams retained as pictures are not editable equations.
Appearance was validated using LibreOffice/PDF here; rendering in Microsoft
PowerPoint on another operating system has not been independently tested.

## Rebuilding this Box Blur deck

Runtime processing still needs only NumPy/Pillow. Presentation rebuilding is
optional and requires `python-pptx`, LibreOffice and DejaVu fonts:

```bash
python -m pip install -r requirements-presentation.txt
python main.py
python 03_box_blur/benchmark.py
python tools/optimize_box_blur_presentation.py
soffice --headless --convert-to pdf --outdir 03_box_blur/presentation 03_box_blur/presentation/Pikselden_Evrisime_Box_Blur.pptx
```

Run from the repository root; verify the new measured date/platform labels if
rebuilding on a different machine, then render and review the exported deck again.
Neither this tool nor these instructions create any other task's presentation.
