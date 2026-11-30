import numpy as np, sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from scipy import ndimage
def cutout(path):
    im = Image.open(path).convert('RGBA'); a = np.asarray(im).astype(int)
    white = (a[..., :3].min(-1) > 235)
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.8)))
    out = np.asarray(im).copy(); out[..., 3] = alpha
    o = Image.fromarray(out); return o.crop(o.getbbox())
back = cutout('images/6.png'); front = cutout('images/7.png')
def build(W, H, out):
    bg = Image.new('RGBA', (W, H), (244, 241, 236, 255))
    # soft radial light
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    d.ellipse((W*0.1, H*0.05, W*0.9, H*0.95), fill=255); g = g.filter(ImageFilter.GaussianBlur(W*0.12))
    bg = Image.composite(Image.new('RGBA', (W, H), (252, 250, 247, 255)), bg, g)
    # fit both the height and the width (shirts overlap by 12% of the back shirt's width)
    ratio_b, ratio_f = back.width / back.height, front.width / front.height
    sh = int(min(H * 0.80, W * 0.92 / (ratio_b * 0.88 + ratio_f)))
    b = back.resize((round(back.width * sh / back.height), sh), Image.LANCZOS)
    f = front.resize((round(front.width * sh / front.height), sh), Image.LANCZOS)
    gap = int(W * 0.03)
    total = b.width + f.width - int(b.width * 0.12)
    x0 = (W - total) // 2; y0 = int((H - sh - H * 0.06 - H * 0.05) / 2)
    pos_b = (x0, y0); pos_f = (x0 + b.width - int(b.width * 0.12), y0 + int(H * 0.06))
    def shadow(img, pos):
        s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m = img.split()[3].point(lambda v: int(v * 0.35))
        s.paste((0, 0, 0, 255), (pos[0] + 18, pos[1] + 24), m); return s.filter(ImageFilter.GaussianBlur(28))
    bg.alpha_composite(shadow(b, pos_b)); bg.alpha_composite(b, pos_b)
    bg.alpha_composite(shadow(f, pos_f)); bg.alpha_composite(f, pos_f)
    # labels
    d = ImageDraw.Draw(bg)
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(H * 0.028))
    except Exception: font = ImageFont.load_default()
    for txt, cx, y in [('BACK', pos_b[0] + b.width * 0.44, pos_b[1] + sh + int(H*0.015)), ('FRONT', pos_f[0] + f.width * 0.5, pos_f[1] + sh + int(H*0.015))]:
        if y + H*0.04 > H: y = H - H*0.05
        w = d.textlength(txt, font=font); d.text((cx - w/2, y), txt, fill=(120, 108, 90), font=font, spacing=4)
    bg.convert('RGB').save(out, quality=95)
build(2400, 1800, '/home/user/Falasha/walking-trophy-tee/listing-photos/walking-trophy-front-and-back_4x3.jpg')
build(2000, 2000, '/home/user/Falasha/walking-trophy-tee/listing-photos/walking-trophy-front-and-back_square.jpg')
print('ok')
