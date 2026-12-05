# Shared image provenance

The input comes from `ml-proje-main.zip`, at
`NumPy_Box_Blur_Ekip5/numpy-box-blur/images/cat_original.jpg`.
It is copied **byte-for-byte**, without recompression, to `images/cat_original.jpg`.

- Width × height: **1084 × 1536**; array shape **(1536, 1084, 3)**.
- RGB, `uint8`; 1,665,024 pixels and 4,995,072 channel values.
- SHA-256: `3c3f2fcb3e6de114ecdab127d807275f9df3d2a91dc73c4d98c2f362919467fa`.
- The source has a `.jpg` name but Pillow identifies its actual encoding as **WEBP**.
  The requested canonical name is retained to preserve source bytes. Pillow reads the
  file by content. Only embedded presentation copies are converted to PNG.
- The supplied image depicts a colorful stylized cat; it is the original project
  input, not a newly generated or downloaded replacement.

The Brightness `images/test.jpeg` is 375 × 533; the Negative `kedi.png`
is 567 × 792 RGBA. Visual comparison confirms the same underlying cat composition.
Resizing the high-resolution input to the Brightness dimensions with Pillow
LANCZOS gives RGB mean absolute difference **3.0046** intensity levels and flattened
Pearson correlation **0.998633** (compression/resampling explain differences;
this is evidence of the shared composition, not identical pixels).

All final transformations start independently from the high-resolution RGB input.
All per-operation output images are full-resolution PNG. Comparison images alone
are resized for layout. Zoom coordinates are rows `[638:898]`, columns `[412:672]`
for every panel; no contrast enhancement or selective sharpening is used.

The photograph/image's ownership and redistribution rights have not been verified.
No software or image license has been assigned. The existing target repository was
observed to be public; its visibility has not been changed.
