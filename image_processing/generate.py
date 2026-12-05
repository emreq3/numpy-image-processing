"""Result generation; Pillow is used only for I/O and comparison layout."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common.io_utils import save_image
from .brightness import adjust_brightness
from .negative import negative
from .box_blur import box_blur_fast


def generate_brightness(img, root):
    out = root / "01_brightness/results"
    save_image(img, out / "original.png")
    save_image(adjust_brightness(img, 50), out / "brightness_plus50.png")
    save_image(adjust_brightness(img, -50), out / "brightness_minus50.png")
    # INTENTIONALLY INCORRECT: educational uint8 modular wraparound example.
    save_image(img + np.uint8(50), out / "overflow_example.png")


def generate_negative(img, root):
    save_image(negative(img), root / "02_negative/results/negative.png")


def generate_blur(img, root):
    out = root / "03_box_blur/results"
    out.mkdir(parents=True, exist_ok=True)
    variants = [(1, img)]
    for k in (3, 7, 15, 31, 61):
        filtered = box_blur_fast(img, k)
        Image.fromarray(filtered).save(out/f'box_blur_{k:02d}.png')
        variants.append((k, filtered))
    # Pillow yalnızca dosya I/O ve karşılaştırmalı görsel sunumu için kullanılır.
    H, W = img.shape[:2]
    # Aynı koordinatlar: görüntünün merkez çevresinden yakın plan.
    h, w = min(260, H), min(260, W)
    x, y = (H-h)//2, (W-w)//2
    for zoom in (False, True):
        tile_w = 340
        tile_h = 340 if zoom else round(tile_w*H/W)
        canvas = Image.new('RGB', (3*tile_w+80, 2*(tile_h+45)+60), '#f4f6f7')
        draw = ImageDraw.Draw(canvas)
        try:
            font = ImageFont.truetype('DejaVuSans.ttf', 20)
        except OSError:
            font = ImageFont.load_default()
        for idx, (k, arr) in enumerate(variants):
            crop = arr[x:x+h,y:y+w] if zoom else arr
            view = Image.fromarray(crop).resize((tile_w,tile_h), Image.Resampling.NEAREST if zoom else Image.Resampling.BILINEAR)
            left, top = 20+(idx%3)*(tile_w+20), 15+(idx//3)*(tile_h+45)
            draw.text((left,top), 'Original' if k==1 else f'Box Blur {k} x {k}', fill='#18333b',font=font)
            canvas.paste(view,(left,top+28))
        canvas.save(out/('comparison_zoom.jpg' if zoom else 'comparison.jpg'), quality=95)
