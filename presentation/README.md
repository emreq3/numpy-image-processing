# NumPy ile Görüntü İşleme — Genel Sunum

[Editable PowerPoint](NumPy_Goruntu_Isleme_Genel_Sunum.pptx) ·
[Matching PDF](NumPy_Goruntu_Isleme_Genel_Sunum.pdf)

Prepared from the three team presentations on 7 December 2026, at the team's
request. The deck is Turkish, 16:9, and contains **55 slides**. The shared title
credits **Emre Yücel, İrem Begüm Danacı and Nehir Özdemir**. The individual source
PowerPoint/PDF files remain unchanged.

## Flow

| Slides | Content |
|---|---|
| 1–2 | Shared title, team and roadmap |
| 3–5 | Pixel/RGB basics and common image array, explained once |
| 6–14 | Brightness and darkness: arithmetic, overflow, clipping, code, results |
| 15–21 | Negative: modular I/O, formats, arithmetic, tests, demo, result |
| 22–54 | Box Blur: matrices, kernels, padding, RGB filtering, two code slides, experiments |
| 55 | Joint conclusion and team credits |

## Editing decisions

- Replaced the three independent covers with one cover and three short section dividers.
- Removed Box Blur source slides **2, 3, 25, 27, 28**: repeated pixel/RGB
  explanations, the shared image's dimensions and isolated channel-introduction views.
  Kept the RGB filtering formula and actual neighborhood calculation; they explain
  how the filter operates on color channels rather than define color again.
- Removed the repeated RGB introduction from Negative source slide 3.
- Preserved the original Box Blur matrix examples, images and five kernel experiments.
- At the team's request, omitted source slides **34, 35, 36, 41, 42**: kernel
  separability, prefix-sum implementation, time/auxiliary-memory complexity,
  measured runtimes and numerical-validation results. Their standalone source
  presentation and repository implementations remain unchanged.
- Explain the complete RGB teaching function across **two slides (48–49)**,
  with the function's preparation on the first slide and its indented continuation
  on the second. Show parameters, dimensions, padding, accumulator, offset loops,
  slicing, addition, floor division, dtype conversion and return.
- Put three explanatory cards beside each code block and add detailed Turkish
  speaker notes. Include 450 // 9 = 50 as a concrete output-pixel example.
  The function matches the repository's slicing implementation for valid RGB
  uint8 inputs and positive odd k; repository input validation remains a precondition
  rather than filling the teaching slides. Slide 47 contains no extra code block.
- Used editable **DejaVu Sans Mono**, explicit indentation, fixed line spacing,
  disabled word wrapping and measured horizontal/vertical fit. The two code slides
  use line-by-line Turkish explanations and the worked 450 // 9 = 50 example.
- Reflowed Negative's code examples and aligned module paths/demo commands with
  the current repository. The two-module explanation is not a claim of a two-person team.
- Clarified in the merged Brightness section that additive brightness/clipping can
  change channel ratios and hue; preventing wraparound does not guarantee hue preservation.
- Used one continuous footer/page sequence. Notes identify the source slide;
  [merge_manifest.json](merge_manifest.json) provides source hashes and the complete mapping.

## Reproduction

From the repository root, install optional presentation tooling and run:

```bash
python -m pip install -r requirements-presentation.txt
python tools/build_general_presentation.py
soffice --headless --convert-to pdf --outdir presentation presentation/NumPy_Goruntu_Isleme_Genel_Sunum.pptx
```

LibreOffice and DejaVu fonts must be installed. They are optional presentation
build dependencies; runtime image processing still needs only NumPy and Pillow.
The PDF is exported directly from the generated PPTX. Text, code, tables and
original vector shapes remain editable. Some inherited equation diagrams are pictures.

Every final slide was rendered and visually inspected after export. Code fit,
indentation, image relationships, team names, page count, PDF text bounds and
source file preservation were also checked. Microsoft PowerPoint rendering on a
separate Windows machine has not been independently tested.
