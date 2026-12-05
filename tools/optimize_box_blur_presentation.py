from pathlib import Path
from io import BytesIO
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from PIL import Image
r=Path(__file__).resolve().parents[1]
p=r/'docs/original_box_blur/Pikselden_Evrisime_Box_Blur.pptx'
prs=Presentation(p)
original=list(prs.slides)
C={'ink':'17313F','teal':'007E80','muted':'5D6A70','bg':'F7F7F2','pale':'DCEFED','navy':'122B40','white':'FFFFFF'}
def tx(slide,text,x,y,w,h,size=22,color='ink',bold=False,font='DejaVu Sans'):
 sh=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf=sh.text_frame;tf.clear();tf.word_wrap=True
 tf.margin_left=tf.margin_right=Inches(.04);tf.margin_top=tf.margin_bottom=Inches(.02)
 for i,line in enumerate(text.split('\n')):
  para=tf.paragraphs[0] if i==0 else tf.add_paragraph();para.text=line;para.font.name=font;para.font.size=Pt(size);para.font.bold=bold;para.font.color.rgb=RGBColor.from_string(C.get(color,color));para.space_after=Pt(9)
 return sh

def rect(s,x,y,w,h,color):
 sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(C.get(color,color));sh.line.fill.background();return sh

def new(title,subtitle,tag='11 / NUMPY UYGULAMASI'):
 s=prs.slides.add_slide(prs.slide_layouts[0]);s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor.from_string(C['bg'])
 rect(s,0,0,13.333,.10,'teal');tx(s,tag,.55,.32,12,.3,11,'teal',True);tx(s,title,.55,.81,12.2,.7,29,'ink',True);tx(s,subtitle,.55,1.57,12.2,.55,15,'muted')
 rect(s,.55,6.65,12.2,.015,'pale');tx(s,'EKİP 5  /  NUMPY İLE GÖRÜNTÜ İŞLEME',.55,6.85,10,.3,9,'muted')
 return s

def code(s,content,x=.65,y=2.35,w=8.1,h=3.85,size=18):
 rect(s,x,y,w,h,'navy');return tx(s,content,x+.16,y+.14,w-.32,h-.28,size,'white',font='DejaVu Sans Mono')

def replace(slide,old,newtext):
 for sh in slide.shapes:
  if sh.has_text_frame:
   for para in sh.text_frame.paragraphs:
    for run in para.runs:
     if old in run.text: run.text=run.text.replace(old,newtext)

def footer(slide,text):
 # Bottom takeaway band is part of the original design.
 for sh in slide.shapes:
  if sh.has_text_frame and sh.top>Inches(6.25) and sh.top<Inches(6.85) and sh.width>Inches(8) and sh.text.strip():
   sh.text_frame.paragraphs[0].text=text
   for run in sh.text_frame.paragraphs[0].runs:
    run.font.size=Pt(14);run.font.bold=True;run.font.name='DejaVu Sans';run.font.color.rgb=RGBColor.from_string(C['teal'])

# Preserve every original slide and editable matrix; correct only specific claims/layout.
replace(original[26],'Yüklenen 8929.jpg dosyası doğrudan okunarak doğrulandı.','images/cat_original.jpg dosyası doğrudan okunarak doğrulandı.')
replace(original[31],'np.float32','np.int64');replace(original[31],'total / k**2','total // (k*k)')
footer(original[31],'k² ofset döngüsü kalır; int64 toplam ve tek // işlemi ile kesin tamsayı çıktı.')
footer(original[7],'Simetrik Box Blur: evrişim = çapraz korelasyon. Asimetrik kernellere genellenmez.')
footer(original[12],'Edge padding sıfır eklemez; sınır pikselleri de filtrelenir ve değişebilir.')
footer(original[16],'Ortalamalar → aşağı yuvarlama (// 9) → uint8. Ara aşamada bölme yapılmaz.')
footer(original[23],'Tablo yaklaşık ortalamaları gösterir; dosyaya yazılan değerler aşağı yuvarlanır.')
for idx in [14,15,20,21]:
 for old,newtext in [('= 27,78','≈ 27,78'),('= 34,44','≈ 34,44'),('= 16,67','≈ 16,67'),('= 72,22','≈ 72,22')]:replace(original[idx],old,newtext)
# Replace the original mixed-run code caption with a clean editable monospace box.
for sh in list(original[30].shapes):
 if sh.has_text_frame and 'np.pad(' in sh.text:
  x,y,w,h=[v/914400 for v in (sh.left,sh.top,sh.width,sh.height)]
  original[30].shapes._spTree.remove(sh._element)
  tx(original[30], 'np.pad(img, ((1,1),(1,1),(0,0)), mode="edge")', x,y,w,h,16,'teal',font='DejaVu Sans Mono')
# Shorten titles that were close to the right margin; normalize fonts for portability.
replace(original[9],'3 × 3 görüntünün merkezini formüle koy','Merkez pikseli formüle koy: (1,1)')
replace(original[29],'Üç gerçek matris, üç ayrı convolution','Üç kanal, üç bağımsız Box Blur')
# Fix dense original code to a readable, editable equivalent (same algorithm).
for sh in list(original[31].shapes):
 if sh.has_text_frame and 'H, W, C = img.shape' in sh.text:
  sh.text_frame.clear();sh.text_frame.word_wrap=False
  content='H, W = img.shape[:2]\np = k // 2\nP = np.pad(img, ((p,p),(p,p),(0,0)),\n           mode="edge")\ntotal = np.zeros(img.shape, dtype=np.int64)\nfor i in range(k):\n    for j in range(k):\n        total += P[i:i+H, j:j+W]\nreturn (total // (k*k)).astype(np.uint8)'
  for i,line in enumerate(content.splitlines()):
   para=sh.text_frame.paragraphs[0] if i==0 else sh.text_frame.add_paragraph();para.text=line;para.font.name='DejaVu Sans Mono';para.font.size=Pt(15);para.font.color.rgb=RGBColor.from_string(C['white']);para.space_after=Pt(5)
# Use actual regenerated outputs in full-image original result slides.
for idx,ks in [(32,[1,3,7,15]),(33,[1,15,31,61])]:
 pics=[sh for sh in original[idx].shapes if sh.shape_type==13]
 assert len(pics)==4
 for sh,k in zip(pics,ks):
  path=r/'images/cat_original.jpg' if k==1 else r/f'03_box_blur/results/box_blur_{k:02}.png'
  x,y,w,h=sh.left,sh.top,sh.width,sh.height
  original[idx].shapes._spTree.remove(sh._element)
  buf=BytesIO()
  with Image.open(path) as im: im.save(buf,format='PNG')
  buf.seek(0)
  original[idx].shapes.add_picture(buf,x,y,w,h)
# Replace eye zoom with explicitly reproducible common center crop, keeping slide purpose.
s=original[34]
for sh in list(s.shapes):
 if sh.top>Inches(1.9) and sh.top<Inches(6.6):s.shapes._spTree.remove(sh._element)
replace(s,'Yakın plan: kedinin göz bölgesi','Yakın plan: aynı merkez bölgesi')
replace(s,'Tüm paneller aynı koordinat aralığından alınmıştır.','Satır [638:898], sütun [412:672]; her panel aynı 260 × 260 bölgeyi gösterir.')
for i,k in enumerate([1,3,7,15,31,61]):
 x=.65+(i%3)*4.22;y=2.35+(i//3)*1.95
 path=r/'images/cat_original.jpg' if k==1 else r/f'03_box_blur/results/box_blur_{k:02}.png'
 with Image.open(path) as im:
  crop=im.crop((412,638,672,898)); buf=BytesIO();crop.save(buf,format='PNG');buf.seek(0)
  s.shapes.add_picture(buf,Inches(x),Inches(y),Inches(1.72),Inches(1.72))
 tx(s,'Orijinal' if k==1 else f'{k} × {k}',x+1.85,y+.35,2,.5,22,'teal',True)
 tx(s,'Filtre yok' if k==1 else f'{k*k} örnek',x+1.85,y+.95,2,.5,15,'muted')

reference=new('Referans: her pikselin komşuluğunu topla','Öğretici iki dış döngü: x satır, y sütun; kanallar bağımsız.')
code(reference,'P = _prepare(img, k)\nH, W = img.shape[:2]\nout = np.empty_like(img)\nfor x in range(H):\n    for y in range(W):\n        window = P[x:x+k, y:y+k]\n        total = window.sum(axis=(0, 1),\n                           dtype=np.int64)\n        out[x, y] = total // (k*k)',size=16)
tx(reference,'Her pencere\nk × k komşu\n\nTek bölme\nToplam // k²\n\nRGB\nKanal ekseni toplanmaz',9.1,2.5,3.5,3.8,20)
separable=new('Box kernel neden ayrılabilir?','İki tek boyutlu toplam, aynı iki boyutlu komşuluk toplamını verir.')
tx(separable,'K = (1/k) 1ₖ  ·  (1/k) 1ₖᵀ',.8,2.45,11.8,.7,30,'teal',True)
tx(separable,'Dış çarpım: k × 1 sütun ile 1 × k satır → k × k kernel.\nBu, Hadamard çarpımından farklı bir işlemdir.\n\nÖnce her satırda k değer toplanır, sonra k satır toplamı birleştirilir.\nΣᵢ Σⱼ P[x+i, y+j, c] = Σᵢ (Σⱼ P[x+i, y+j, c])\n\nYatay aşamada yuvarlama yoktur; sonuç yalnızca bir kez k²’ye bölünür.',.8,3.35,11.8,2.9,21)
prefix=new('Önek toplamları: kayan pencere farkı','Önce yatay (axis=1), sonra dikey (axis=0) tam sayı toplamı.')
code(prefix,'S[0] = 0\nS[t] = a[0] + ... + a[t-1]\nwindow(t) = S[t+k] - S[t]\n\nP = _prepare(img, k)\nrows = _window_sum(P, k, axis=1)\ntotal = _window_sum(rows, k, axis=0)\nout = (total // (k*k)).astype(np.uint8)',size=17)
tx(prefix,'Örnek: [10,20,30,40]\nS = [0,10,30,60,100]\n\nk=3 için:\n60 − 0 = 60\n100 − 10 = 90\n\nnp.cumsum(..., dtype=int64)',9.05,2.5,3.65,3.6,19)
complexity=new('Zaman ve ek bellek maliyeti','Hp = H+k−1, Wp = W+k−1; C renk kanalı sayısıdır.')
tx(complexity,'Referans ve slicing',.8,2.45,11,.5,23,'teal',True)
tx(complexity,'Zaman: O(HWCk² + HpWpC)\nEk bellek: O(HpWpC + HWC)\nSlicing piksel döngüsünü kaldırır; k² ofset döngüsünü korur.',.8,3,11.5,1.35,21)
tx(complexity,'Önek toplam yöntemi',.8,4.55,11,.5,23,'teal',True)
tx(complexity,'Zaman ve ek bellek: O(HpWpC)\nYatay/dikey int64 önekleri ve geçici fark dizileri oluşturulur.\nSabit veya küçük k için yaklaşık O(HWC); k’den bütünüyle bağımsız değildir.',.8,5.05,11.5,1.4,21)
bench=json.loads((r/'03_box_blur/results/benchmark.json').read_text());values={(v['kernel'],v['method']):v['median_ms'] for v in bench['results']}
s=new('Ölçülen süreler: teoriden deneye','Güncel çalışma: 128 × 128 × 3 uint8; seed=42; 5 tekrar, medyan (ms).','13 / PERFORMANS')
rows=[['Kernel','Referans','Slicing','Önek toplam','Ref / önek']]
for k in (3,7,15):
 ref=values[k,'box_blur_reference'];fast=values[k,'box_blur_fast'];rows.append([f'{k} × {k}',f'{ref:.3f}',f'{values[k,"box_blur"]:.3f}',f'{fast:.3f}',f'{ref/fast:.1f}×'])
table=s.shapes.add_table(4,5,Inches(.8),Inches(2.45),Inches(11.7),Inches(2)).table
for i,row in enumerate(rows):
 for j,text in enumerate(row):
  cell=table.cell(i,j);cell.text=text;cell.fill.solid();cell.fill.fore_color.rgb=RGBColor.from_string(C['teal'] if i==0 else C['pale'] if i%2 else C['white'])
  for para in cell.text_frame.paragraphs:para.font.name='DejaVu Sans';para.font.size=Pt(18);para.font.bold=i==0;para.font.color.rgb=RGBColor.from_string(C['white'] if i==0 else C['ink'])
tx(s,f'Python {bench["python"]} · NumPy {bench["numpy"]} · Linux x86_64\nAMD EPYC 9V74 · 5 Aralık 2026\nHer yöntemden önce sayısal eşitlik doğrulandı.\n3 × 3 için slicing daha hızlıdır; önek toplam her zaman en hızlı değildir.\nTarihsel ölçümler ayrı dosyadadır; bu tabloda yalnızca güncel çalışma kullanılır.',.8,4.65,11.8,1.7,16)
benchmark_slide = s
validation=new('Sayısal doğrulama: aynı filtre, aynı sonuç','Özgün yedi test korunarak Box Blur kapsamı genişletildi.','13 / DOĞRULAMA')
tx(validation,'13 Box Blur testi geçti',.8,2.45,11.5,.6,30,'teal',True)
validation_body = tx(validation,'• Elle hesaplanan 3 × 3 matris ve sınır komşulukları\n• Gri/RGB, bağımsız kanallar, sabit/tek piksel görüntü\n• k=1, büyük k, geçersiz boyut ve kernel değerleri\n• Şekil, uint8, değer aralığı ve girdinin değişmemesi\n• Üç algoritma arasında bit düzeyinde tam eşitlik\n• Ara yuvarlama yok; NumPy tamsayısı kernel desteği\n\nBeş tam çözünürlüklü çıktı, arşivdeki görüntülerle piksel piksel aynıdır.',.8,3.25,11.5,3.1,18)
for para in validation_body.text_frame.paragraphs: para.space_after = Pt(5)
# Insert only the six missing technical topics, preserving all original slides/order.
ordered=[]
for i,s in enumerate(original):
 if i==31:ordered.append(reference)
 ordered.append(s)
 if i==31:ordered += [separable,prefix,complexity]
 if i==35:ordered += [benchmark_slide, validation]
# Explicit benchmark reference: the slide added immediately before validation.
assert len(ordered)==43 and len(set(id(s) for s in ordered))==43
ids=prs.slides._sldIdLst
byrid={rid:el for el in list(ids) for rid in [el.rId]}
for el in list(ids):ids.remove(el)
for s in ordered:
 rid=next(rid for rid in byrid if prs.part.related_slide(rid) is s)
 ids.append(byrid[rid])
for n,s in enumerate(prs.slides,1):
 # Existing footer page number stays in its original box; new pages get one.
 found=False
 for sh in s.shapes:
  if sh.has_text_frame:
   if sh.top>Inches(6.8) and sh.left>Inches(12) and sh.text.strip().isdigit():
    replace(s,sh.text,f'{n:02d}');found=True
   for para in sh.text_frame.paragraphs:
    for run in para.runs:
     if run.font.name in ('Aptos','Aptos Display','Calibri','Arial'):run.font.name='DejaVu Sans'
 if not found:tx(s,f'{n:02d}',12.48,6.85,.4,.3,10,'teal',True)
prs.core_properties.title='Pikselden Evrişime — NumPy Box Blur'
prs.core_properties.subject='Box Blur matematiği, üç NumPy algoritması ve doğrulanmış deneyler'
prs.core_properties.author='Emre Yücel'
prs.save(r/'03_box_blur/presentation/Pikselden_Evrisime_Box_Blur.pptx')
print('Saved',len(prs.slides),'slides')
