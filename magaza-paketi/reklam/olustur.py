"""Estetik Cerrah · oyun hissi veren Meta reklam görselleri (1080x1920): gerçek oyun ekranı + oyun bildirimleri."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
W, H = 1080, 1920
D = '/home/claude/ec_ads/'
WHITE, MINT, PINK, GOLD = (255, 255, 255), (122, 230, 205), (255, 122, 168), (255, 206, 84)
T1, T2 = (16, 92, 96), (4, 28, 32)

# (oyun ekranı, başlık, alt yazı, rozetler[(metin, renk, yıldız?, x, y, açı)], çıktı)
ADS = [
    (2, ['Ameliyatı', 'sen yap!'], 'Estetik cerrah simülasyon oyunu',
     [('HARİKA İŞ!', GOLD, True, 40, 980, -6), ('+$124.500', MINT, False, 690, 1240, 5)], 'oyun-reklam-1-ameliyat.jpg'),
    (4, ['Hastaneni', 'büyüt!'], 'Küçük poliklinikten dünyanın en iyi hastanesine',
     [('YENİ HASTA GELDİ!', PINK, False, 30, 900, -5), ('İTİBAR', GOLD, True, 640, 1290, 6)], 'oyun-reklam-2-hastane.jpg'),
    (7, ['Ünlü cerrah ol,', 'hayatını yaşa!'], 'Aşk, lüks ve kariyer tek oyunda',
     [('İLİŞKİ +14', PINK, False, 40, 960, -6), ('+$1.500', MINT, False, 720, 1250, 6)], 'oyun-reklam-3-hayat.jpg'),
]


def bg(screen):
    g = Image.new('RGB', (1, H))
    for y in range(H):
        t = y / H
        g.putpixel((0, y), tuple(int(T1[i] * (1 - t) + T2[i] * t) for i in range(3)))
    g = g.resize((W, H))
    # oyun ekranının bulanık hali arka planda, hafif
    b = screen.resize((W, int(screen.size[1] * W / screen.size[0]))).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(28))
    return Image.blend(g, b, 0.28)


def star(d, cx, cy, r, fill):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def badge(text, color, stars):
    f = ImageFont.truetype(FB, 46)
    tw = int(ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(text, font=f))
    w = tw + 64 + (5 * 46 + 10 if stars else 0)
    h = 104
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, w + 20, h + 28), 30, fill=(0, 0, 0, 140))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 30, fill=(8, 40, 44, 245), outline=color, width=5)
    x = 52
    d.text((x, 20 + h / 2), text, font=f, fill=color, anchor='lm')
    if stars:
        sx = x + tw + 34
        for k in range(5):
            star(d, sx + k * 46, 20 + h / 2, 20, GOLD)
    return im


def phone(screen, w):
    sw = w
    sh = int(screen.size[1] * sw / screen.size[0])
    sh = min(sh, int(sw * 2.05))
    sc = screen.resize((sw, int(screen.size[1] * sw / screen.size[0])), Image.LANCZOS).crop((0, 0, sw, sh))
    b = 18
    ph = Image.new('RGBA', (sw + 2 * b + 60, sh + 2 * b + 60), (0, 0, 0, 0))
    s = Image.new('RGBA', ph.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((30, 46, sw + 2 * b + 30, sh + 2 * b + 46), 70, fill=(0, 0, 0, 170))
    ph = Image.alpha_composite(ph, s.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle((30, 30, sw + 2 * b + 30, sh + 2 * b + 30), 70, fill=(14, 14, 16, 255), outline=(90, 110, 112, 255), width=4)
    m = Image.new('L', (sw, sh), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, sw, sh), 54, fill=255)
    ph.paste(sc, (30 + b, 30 + b), m)
    return ph


def make(n, lines, sub, badges, out):
    screen = Image.open(f'{D}orig/{n}.jpg').convert('RGB').crop((158, 520, 1132, 2796))
    im = bg(screen).convert('RGBA')
    d = ImageDraw.Draw(im)
    # üst etiket: MOBİL OYUN
    ft = ImageFont.truetype(FB, 40)
    tag = 'MOBİL OYUN • ÜCRETSİZ'
    tw = d.textlength(tag, font=ft)
    d.rounded_rectangle(((W - tw) / 2 - 34, 70, (W + tw) / 2 + 34, 146), 38, fill=PINK)
    d.text((W / 2, 108), tag, font=ft, fill=WHITE, anchor='mm')
    y = 180
    for k, ln in enumerate(lines):
        size = 132
        while d.textlength(ln, font=ImageFont.truetype(FB, size)) > W - 100:
            size -= 4
        f = ImageFont.truetype(FB, size)
        d.text((W / 2, y), ln, font=f, fill=MINT if k == 1 else WHITE, anchor='ma')
        y += int(size * 1.12)
    fs = ImageFont.truetype(FM, 44)
    while d.textlength(sub, font=fs) > W - 120:
        fs = ImageFont.truetype(FM, fs.size - 2)
    d.text((W / 2, y + 10), sub, font=fs, fill=WHITE, anchor='ma')
    # telefon, hafif eğik
    ph = phone(screen, 560).rotate(-4, resample=Image.BICUBIC, expand=True)
    top = y + 90
    im.alpha_composite(ph, ((W - ph.size[0]) // 2, top))
    for text, color, stars, bx, by, ang in badges:
        b = badge(text, color, stars).rotate(ang, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(b, (min(bx, W - b.size[0] + 10), by))
    # alt bant
    bh = 190
    d = ImageDraw.Draw(im)
    d.rectangle((0, H - bh, W, H), fill=(4, 26, 30, 235))
    d.text((W / 2, H - bh / 2 - 22), 'Estetik Cerrah Simülatörü', font=ImageFont.truetype(FB, 56), fill=WHITE, anchor='mm')
    d.text((W / 2, H - bh / 2 + 42), 'Hemen indir, ücretsiz oyna', font=ImageFont.truetype(FM, 38), fill=MINT, anchor='mm')
    im.convert('RGB').save(D + out, quality=92)


for a in ADS:
    make(*a)
ims = [Image.open(D + a[4]) for a in ADS]
s = 0.3
c = Image.new('RGB', (int(W * s) * 3 + 20, int(H * s)), 'white')
for i, x in enumerate(ims):
    c.paste(x.resize((int(W * s), int(H * s))), (i * (int(W * s) + 10), 0))
c.save(D + 'estetik-oyun-reklamlari-onizleme.jpg', quality=88)
print('ok')
