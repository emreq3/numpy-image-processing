"""Combine the three supplied decks without changing their source files."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import ast
import hashlib
import json

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation"
SOURCES = {
    "brightness": ROOT / "01_brightness/presentation/Pikselden_Parlakliga_Brightness.pptx",
    "negative": ROOT / "02_negative/presentation/Goruntu_Isleme_Negatif_Filtre_Sunumu.pptx",
    "box_blur": ROOT / "03_box_blur/presentation/Pikselden_Evrisime_Box_Blur.pptx",
}
COLORS = {"bg": "F7F7F2", "ink": "17313F", "teal": "007E80", "muted": "586973",
          "pale": "DCEFED", "navy": "122B40", "white": "FFFFFF", "orange": "C36A24"}
FONT = "DejaVu Sans"
MONO = "DejaVu Sans Mono"
MANIFEST = []
CODE_BLOCKS = []
prs = Presentation(SOURCES["brightness"])
# Keep the source theme; start a separate deck with no source slides attached.
for sid in list(prs.slides._sldIdLst):
    prs.part.drop_rel(sid.rId)
    prs.slides._sldIdLst.remove(sid)


def rgb(color):
    return RGBColor.from_string(COLORS.get(color, color))


def remove(slide, shape):
    slide.shapes._spTree.remove(shape._element)


def rect(slide, x, y, w, h, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)
    shape.line.fill.background()
    return shape


def text(slide, value, x, y, w, h, size=22, color="ink", bold=False, font=FONT, gap=7):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    frame.margin_left = frame.margin_right = Inches(.02)
    frame.margin_top = frame.margin_bottom = Inches(.02)
    for i, line in enumerate(value.split("\n")):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.text = line
        p.font.name = font
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = rgb(color)
        p.space_after = Pt(gap)
    return shape


def blank():
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    for shape in list(slide.shapes):
        remove(slide, shape)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb("bg")
    return slide


def register(slide, source, source_slide, treatment="preserved"):
    MANIFEST.append({"slide": len(prs.slides), "source": source, "source_slide": source_slide, "treatment": treatment})
    slide.notes_slide.notes_text_frame.text = (
        f"Kaynak: {source}; kaynak slayt: {source_slide or 'yeni ortak slayt'}. {treatment}"
    )


def new(title, subtitle, section, source="new", source_slide=None):
    slide = blank()
    rect(slide, 0, 0, 13.333, .1, "teal")
    text(slide, section, .55, .32, 12.1, .3, 11, "teal", True)
    text(slide, title, .55, .83, 12.2, .72, 29, bold=True)
    text(slide, subtitle, .55, 1.58, 12.1, .48, 15, "muted")
    register(slide, source, source_slide, "reformatted for the combined deck")
    return slide


def code(slide, value, x=.7, y=2.35, w=8.4, h=3.9, size=17):
    """One paragraph per code line; no wrapping, fixed line spacing, editable text."""
    rect(slide, x, y, w, h, "navy")
    shape = text(slide, value, x+.18, y+.18, w-.36, h-.36, size, "white", font=MONO, gap=0)
    shape.text_frame.word_wrap = False
    for p in shape.text_frame.paragraphs:
        p.line_spacing = Pt(size * 1.28)
        p.space_before = p.space_after = Pt(0)
    # Fit checks use actual font metrics, in addition to final PDF visual review.
    from PIL import ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", round(size*96/72))
    max_width = max((font.getlength(line) for line in value.splitlines()), default=0)
    assert max_width < (w-.36)*96, (value, max_width, w)
    assert len(value.splitlines())*size*1.28 < (h-.36)*72, value
    CODE_BLOCKS.append({"slide": len(prs.slides), "text": value, "font_pt": size})
    return shape


def picture(slide, path, x, y, w=None, h=None):
    with Image.open(path) as image:
        buf = BytesIO()
        image.convert("RGB").save(buf, format="PNG")
    buf.seek(0)
    return slide.shapes.add_picture(buf, Inches(x), Inches(y),
                                   width=Inches(w) if w else None, height=Inches(h) if h else None)


def clone(source, number, section):
    source_slide = source.slides[number-1]
    slide = blank()
    relation_map = {}
    for rel in source_slide.part.rels.values():
        kind = rel.reltype.rsplit("/", 1)[-1]
        if kind == "image":
            _, relation_map[rel.rId] = slide.part.get_or_add_image_part(BytesIO(rel.target_part.blob))
        elif kind not in ("slideLayout", "notesSlide"):
            raise ValueError(f"Unsupported slide relationship: {kind}")
    for original in source_slide.shapes:
        element = deepcopy(original.element)
        for node in element.iter():
            for key, value in list(node.attrib.items()):
                if key.startswith("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"):
                    node.set(key, relation_map[value])
        slide.shapes._spTree.insert_element_before(element, "p:extLst")
    # Normalize only shared header/footer chrome, keeping original editable diagrams.
    for shape in list(slide.shapes):
        if shape.has_text_frame:
            value = shape.text.strip()
            if ((shape.top < Inches(.5) and value) or
                (shape.top > Inches(6.7) and ("EKİP" in value or value.isdigit()))):
                remove(slide, shape)
        elif shape.top > Inches(6.6) and shape.height < Inches(.06):
            remove(slide, shape)
    text(slide, section, .55, .32, 12.1, .3, 11, "teal", True)
    key = "brightness" if source is brightness else "box_blur"
    register(slide, key, number)
    return slide


def replace(slide, old, replacement):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                if old in run.text:
                    run.text = run.text.replace(old, replacement)


def divider(number, title, detail):
    slide = blank()
    rect(slide, 0, 0, .16, 7.5, "teal")
    text(slide, number, .9, 1.1, 3, .7, 42, "teal", True)
    text(slide, title, .9, 2.15, 11.5, 1.2, 39, bold=True)
    text(slide, detail, .95, 3.65, 10.9, 1.4, 23, "muted")
    register(slide, "new", None, "section divider")
    return slide


brightness = Presentation(SOURCES["brightness"])
box = Presentation(SOURCES["box_blur"])
# Shared title and names with verified Turkish spelling.
slide = blank()
rect(slide, 0, 0, .16, 7.5, "teal")
text(slide, "GEBZE TEKNİK ÜNİVERSİTESİ", .75, .65, 9, .4, 14, "teal", True)
text(slide, "NumPy ile\nGörüntü İşleme", .75, 1.55, 8.3, 1.8, 40, bold=True)
text(slide, "Parlaklık ve karartma • Negatif dönüşüm • Box Blur", .8, 3.65, 8.6, .8, 20, "muted")
text(slide, "Emre Yücel\nİrem Begüm Danacı\nNehir Özdemir", .8, 4.8, 8.4, 1.5, 23, bold=True)
picture(slide, ROOT/'images/cat_original.jpg', 9.7, 1.45, w=2.85)
register(slide, "new", None, "shared title and three team members")
slide = new("Bir görüntü, üç matematiksel işlem", "Tüm sonuçlar aynı orijinal RGB görüntüden bağımsız olarak üretilir.", "SUNUM AKIŞI")
for i, (title, formula, detail) in enumerate([
    ("01  Parlaklık / karartma", "clip(I + Δ, 0, 255)", "Sabit değer ekleme, taşma ve kırpma"),
    ("02  Negatif dönüşüm", "255 − I", "Kanal bazında tersleme ve görüntü formatları"),
    ("03  Box Blur", "⌊komşuluk toplamı / k²⌋", "Kernel, sınır koşulları ve NumPy uygulaması"),
]):
    y=2.5+i*1.24
    rect(slide, .7, y, 11.9, 1.04, "pale")
    text(slide, title, .9, y+.12, 6.2, .38, 21, bold=True)
    text(slide, detail, .9, y+.59, 7.3, .3, 14, "muted")
    text(slide, formula, 8.25, y+.27, 4.1, .6, 20, "teal", True)
# Keep the first deck's image/RGB introduction exactly once.
for number in (2, 3):
    clone(brightness, number, "ORTAK TEMELLER / PİKSEL VE RGB")
slide = clone(brightness, 4, "ORTAK TEMELLER / NUMPY GÖRÜNTÜ DİZİSİ")
replace(slide, "8929.jpg", "cat_original.jpg")
# Rebuild the shared I/O code caption to avoid tiny, wrapped original text.
for shape in list(slide.shapes):
    if shape.has_text_frame and "def load_image" in shape.text:
        remove(slide, shape)
code(slide, 'with Image.open(path) as image:\n    img = np.array(image.convert("RGB"))\n\nImage.fromarray(img).save(output)', 4.65, 4.2, 7.35, 1.8, 17)
# The original bottom claim of perfectly preserved hue is too broad.
divider("01", "Parlaklık ve karartma", "Aynı RGB kanallarına sabit bir Δ değeri ekle; sonucu güvenli aralıkta tut.")
for number in range(5, 13):
    if number == 10:
        slide = new("Güvenli parlaklık: NumPy uygulaması", "int16 ara tür + sınırlı Δ + clip; girdi doğrulaması korunur.", "01 / PARLAKLIK", "brightness", 10)
        snippet = ('def adjust_brightness(img, value):\n'
                   '    validate_image(img)\n'
                   '    if (not isinstance(value, (int, np.integer))\n'
                   '            or isinstance(value, (bool, np.bool_))):\n'
                   '        raise TypeError("Integer required")\n'
                   '    value = max(-255, min(255, int(value)))\n'
                   '    signed = img.astype(np.int16)\n'
                   '    return np.clip(signed + value, 0, 255).astype(np.uint8)')
        ast.parse(snippet)
        code(slide, snippet, .7, 2.4, 11.85, 3.6, 17)
        text(slide, "240 + 50 → 290 → 255    |    20 − 50 → −30 → 0", .8, 6.25, 11.7, .4, 20, "teal", True)
    else:
        slide = clone(brightness, number, "01 / PARLAKLIK VE KARARTMA")
        replace(slide, "8929.jpg", "cat_original.jpg")
        replace(slide, "Her kanal aynı miktarda değiştiği için ana renk tonu korunur, yalnızca ışık şiddeti değişir.",
                "Kanallara aynı Δ eklenir; kanal oranları ve kırpma nedeniyle renk tonu da değişebilir.")
        replace(slide, "Açık mavi piksel renk bozulması olmadan daha parlak maviye (+50) veya koyu maviye (−50) dönüşür.",
                "Doğru kırpma modüler taşmayı önler; +50 işleminde doygun kanallar 255 olur.")
        replace(slide, "Hem uç değerlerde güvenli hem de yüksek çözünürlüklü fotoğraflarda milisaniyeler içinde çalışır.",
                "NumPy broadcasting bütün piksel kanallarını tek dizi işlemiyle günceller.")
# Negative retains the six nonredundant source topics, updated to actual modules/CLI.
divider("02", "Negatif görüntü dönüşümü", "Her kanaldaki yoğunluğu 255’ten çıkar: siyah ↔ beyaz, renk ↔ tamamlayıcı renk.")
slide = new("Modüler akış: hazırlık, işlem, kayıt", "Dosya I/O ve matematiksel işlem ayrı modüllerde tutulur.", "02 / NEGATİF", "negative", 2)
for x, title, body in [
    (.8, "common/io_utils.py", "Dosyayı açar ve RGB’ye dönüştürür.\n\nNumPy dizisini işleme hazırlar.\n\nSonucu PNG olarak kaydeder."),
    (7, "image_processing/negative.py", "Matematiksel dönüşümü uygular:\n255 − img\n\nmain.py işlemi ortak girdiye uygular.\n\nTestler doğruluğu denetler."),
]:
    rect(slide,x,2.55,5.55,3.65,"pale")
    text(slide,title,x+.2,2.8,5.15,.55,20,"teal",True)
    text(slide,body,x+.2,3.55,5.1,2.4,19,gap=5)
slide = new("RGB, RGBA ve gri: tek giriş biçimi", "Girdi biçimi farklı olabilir; üç işlem için ortak temsil H × W × 3 RGB’dir.", "02 / NEGATİF", "negative", 4)
text(slide, "RGB → üç kanal korunur\n\nRGBA → alpha kanalı bırakılır\n(arka planla birleştirme yapılmaz)\n\nGri → aynı yoğunluk üç kanala kopyalanır", .8,2.6,5.1,3.7,21)
code(slide, 'def load_image(path):\n    with Image.open(path) as image:\n        rgb = image.convert("RGB")\n        return np.array(rgb)',6.15,2.6,6.35,2.5,17)
text(slide, "Pillow: dosya I/O ve biçim dönüşümü.\nNumPy: matematiksel işlem.",6.3,5.5,6,1,19,"muted")
slide = new("Negatif filtrenin matematiği", "Her piksel ve her kanal için aynı dönüşüm: I_negatif = 255 − I.", "02 / NEGATİF", "negative", 5)
code(slide, 'def negative(img):\n    validate_image(img)\n    return 255 - img\n\n# [100, 150, 200]\n#      ↓\n# [155, 105, 55]',.8,2.55,7.25,3.45,23)
text(slide,"0 → 255\n255 → 0\n100 → 155\n200 → 55\n\n[255,0,0] → [0,255,255]",8.5,2.7,4.2,3.4,23,"teal",True)
text(slide,"İki kez negatif: 255 − (255 − I) = I",.85,6.25,11.6,.5,23,bold=True)
slide = new("Otomatik test: dönüşümü sayılarla doğrula", "Özgün çoklu test fikri, deterministik birim testleriyle sürdürülür.", "02 / NEGATİF", "negative", 6)
code(slide, 'a = np.array([[0, 255, 100, 200]],\n             dtype=np.uint8)\nexpected = [[255, 0, 155, 55]]\nnp.testing.assert_array_equal(\n    negative(a), expected)\nnp.testing.assert_array_equal(\n    negative(negative(a)), a)',.8,2.6,8.7,3.5,19)
text(slide,"6 negatif testi\n\nSiyah / beyaz\nAra değerler\nBağımsız kanallar\nŞekil ve tür\nGirdi değişmezliği\nÇift negatif",9.8,2.6,2.8,3.9,19)
slide = new("Canlı demo: dosyayı seç ve çalıştır", "Kaynak kodu değiştirmeden, --input ile farklı bir yerel görsel seçilebilir.", "02 / NEGATİF", "negative", 7)
text(slide,"1. Görseli images/ içine koy.\n2. Negatif görevi ve girdi yolunu seç.\n3. Oluşan PNG’yi kontrol et.",.85,2.55,11.6,1.6,24)
code(slide,'python main.py --task negative \\\n  --input images/cat_original.jpg \\\n  --output demo-results',.85,4.45,11.6,1.6,21)
text(slide,"Çıktı: demo-results/02_negative/results/negative.png",.9,6.35,11.5,.4,17,"muted")
slide = new("Negatif sonuç: aynı girdi, ters yoğunluk", "Boyut ve uint8 türü korunur; RGB kanalları birbirine karıştırılmaz.", "02 / NEGATİF", "negative", 8)
picture(slide,ROOT/'images/cat_original.jpg',2.05,2.45,h=3.6)
picture(slide,ROOT/'02_negative/results/negative.png',8.1,2.45,h=3.6)
text(slide,"ORİJİNAL",2,6.2,3.2,.4,19,"teal",True)
text(slide,"255 − I",8.1,6.2,3.2,.4,19,"teal",True)
divider("03", "Box Blur: pikselden evrişime", "Eşit ağırlıklı komşuluk ortalaması; matematikten NumPy ile uygulamaya.")
# Remove repeated pixel/color definitions and shared image-dimension introduction.
EXCLUDED_BOX = {1, 2, 3, 25, 27, 28, 34, 35, 36, 41, 42}
BOX_CODE_PARTS = []
for number in range(4,44):
    if number in EXCLUDED_BOX:
        continue
    if number in (32, 33):
        if number == 32:
            slide = new("Box Blur kodu — 1/2: fonksiyon ve hazırlık",
                        "Girdi koşulu: img RGB uint8 dizisi, k pozitif tek tam sayı olmalıdır.",
                        "03 / BOX BLUR — NUMPY", "box_blur", number)
            snippet = ('def box_blur(img, k=3):\n'
                       '    k = int(k)\n'
                       '    H, W = img.shape[:2]\n'
                       '    p = k // 2\n'
                       '    padded = np.pad(\n'
                       '        img, ((p,p), (p,p), (0,0)),\n'
                       '        mode="edge"\n'
                       '    )\n'
                       '    total = np.zeros(\n'
                       '        img.shape, dtype=np.int64\n'
                       '    )')
            code(slide, snippet, .65, 2.2, 7.25, 4.4, 18)
            explanations = [
                ("1. Fonksiyon ve boyutlar",
                 "img: H × W × 3 RGB görüntü.\nk: pencere genişliği; 3 → 3×3.\nH ve W: satır ve sütun sayısı."),
                ("2. p ve np.pad",
                 "p=k//2; k=3 için her kenara 1 piksel.\nedge: en yakın kenarı kopyalar.\n(0,0): renk kanalı eklenmez."),
                ("3. total ve int64",
                 "Girdiyle aynı boyutta sıfır dizisi.\nKomşuluk toplamları burada birikir.\nint64, uint8 taşmasını önler."),
            ]
            speaker_notes = (
                "Fonksiyon img görüntüsünü ve k pencere genişliğini alır. k=3 varsayılandır. "
                "img.shape[:2], yüksekliği ve genişliği seçer; üçüncü eksen renk kanallarıdır. "
                "p=k//2, tek boyutlu pencerenin yarıçapıdır. np.pad ilk iki eksene p kadar "
                "kenar kopyası ekler. Üçüncü eksendeki (0,0), kanalların padding almadığını "
                "gösterir. total, görüntüyle aynı şekle sahip sıfır dizisidir; int64 seçimi "
                "birden çok uint8 piksel toplanırken taşmayı önler. Bu öğretici kod geçerli "
                "RGB uint8 girdi ve pozitif tek k varsayar; depo kodu bunları ayrıca doğrular."
            )
        else:
            slide = new("Box Blur kodu — 2/2: toplama ve çıktı",
                        "Önceki slayttaki fonksiyonun devamı; girintiler aynı fonksiyona aittir.",
                        "03 / BOX BLUR — NUMPY", "box_blur", number)
            snippet = ('    for i in range(k):\n'
                       '        for j in range(k):\n'
                       '            shifted = padded[i:i+H, j:j+W]\n'
                       '            total += shifted\n'
                       '\n'
                       '    average = total // (k * k)\n'
                       '    return average.astype(np.uint8)')
            code(slide, snippet, .65, 2.2, 7.25, 3.55, 18)
            text(slide, "Bir pikselde toplam 450 ise:\n450 // 9 = 50 → çıktı pikseli 50", .8, 6.0, 7.0, .75, 20, "teal", True, gap=4)
            explanations = [
                ("1. i ve j: komşu konumları",
                 "k=3 için i,j = 0, 1, 2.\nİki döngü, 3×3=9 kaydırmayı gezer.\nRenk kanalları birbirine karışmaz."),
                ("2. Dilimle ve biriktir",
                 "Her shifted dilimi H × W × 3’tür.\nHer pikselin bir komşusunu seçer.\ntotal += shifted, bu değerleri toplar."),
                ("3. //, astype ve return",
                 "k*k=9: komşu sayısına böl.\n//: kesirli kısmı aşağı yuvarla.\nuint8’e çevir; yeni diziyi döndür."),
            ]
            speaker_notes = (
                "i ve j tek bir çıktı pikselinin konumunu değil, kernel içindeki kaymayı "
                "seçer. k=3 olduğunda her biri 0,1,2 olur ve dokuz ofset elde edilir. "
                "padded[i:i+H,j:j+W], tüm görüntü için H×W×3 boyutlu kaydırılmış bir "
                "görünümdür; renk ekseni aynen kalır. Dilimin bir çıktı konumundaki değeri, "
                "o konumun komşularından biridir. total += shifted dokuz dilimi üst üste "
                "toplayarak her pikselin komşuluk toplamını oluşturur. Sonra k*k ile "
                "bölünür. //, pozitif toplamların kesir kısmını aşağı yuvarlar; örneğin "
                "451//9 da 50 olur. astype(np.uint8), sonucu görüntünün piksel türüne "
                "döndürür. return, yeni diziyi çağıran koda verir. Bu kodda k² ofset döngüsü "
                "vardır; bütün pikselleri tek tek dolaşan bir Python döngüsü yoktur."
            )
        for row, (title, body) in enumerate(explanations):
            y = 2.2 + row * 1.48
            rect(slide, 8.15, y, 4.5, 1.43, "pale")
            text(slide, title, 8.32, y+.10, 4.16, .34, 18, "teal", True, gap=0)
            text(slide, body, 8.32, y+.46, 4.16, .9, 15.5, gap=2)
        slide.notes_slide.notes_text_frame.text += "\n\n" + speaker_notes
        BOX_CODE_PARTS.append(snippet)
    else:
        slide=clone(box,number,"03 / BOX BLUR")
        if number==31:
            for shape in list(slide.shapes):
                if shape.has_text_frame and 'np.pad(' in shape.text:
                    remove(slide,shape)
            text(slide, "k=3 → p=1; yalnızca satır ve sütun kenarları genişletilir.",
                 .95, 5.45, 11.4, .5, 20, "teal", True)
# The two slides form one complete, syntactically valid RGB teaching function.
assert len(BOX_CODE_PARTS) == 2
ast.parse("\n".join(BOX_CODE_PARTS))
slide = new("Üç işlem, ortak bir NumPy temeli", "Piksel tanımından güvenli aritmetiğe ve yerel ortalamaya.", "GENEL SONUÇ")
for i,(title,body) in enumerate([
    ("Parlaklık / karartma", "Sabit ekle → işaretli ara tür → clip"),
    ("Negatif", "255’ten çıkar → kanalları bağımsız koru"),
    ("Box Blur", "Komşuluğu topla → k²’ye böl → aynı boyutta kaydet"),
]):
    text(slide,title,.85,2.55+i*1.05,4.1,.45,24,"teal",True)
    text(slide,body,5.1,2.6+i*1.05,7.2,.65,20)
text(slide,"Emre Yücel  •  İrem Begüm Danacı  •  Nehir Özdemir",.85,5.95,11.8,.5,21,bold=True)
text(slide,"Teşekkürler — Sorularınız?",.85,6.5,11.8,.4,19,"muted")
# One continuous page sequence and footer throughout the merged deck.
for n,slide in enumerate(prs.slides,1):
    rect(slide,.55,7.01,12.25,.012,"pale")
    text(slide,"NUMPY İLE GÖRÜNTÜ İŞLEME  /  GEBZE TEKNİK ÜNİVERSİTESİ",.55,7.13,11.3,.22,8,"muted",gap=0)
    text(slide,f'{n:02d} / {len(prs.slides):02d}',12.1,7.1,.75,.28,9,"teal",True,gap=0)
prs.core_properties.title="NumPy ile Görüntü İşleme — Genel Sunum"
prs.core_properties.subject="Parlaklık, negatif dönüşüm ve Box Blur"
prs.core_properties.author="Emre Yücel; İrem Begüm Danacı; Nehir Özdemir"
OUT.mkdir(exist_ok=True)
prs.save(OUT/'NumPy_Goruntu_Isleme_Genel_Sunum.pptx')
manifest={"slide_count":len(prs.slides),"sources":{k:{"path":str(p.relative_to(ROOT)),"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for k,p in SOURCES.items()},"excluded_source_slides":{"brightness":[1],"negative":[1,3],"box_blur":sorted(EXCLUDED_BOX)},"slides":MANIFEST,"code_blocks":CODE_BLOCKS}
(OUT/'merge_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print(f'Saved {len(prs.slides)} slides to {OUT}')
