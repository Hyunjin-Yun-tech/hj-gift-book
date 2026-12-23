"""홈 화면 아이콘 후보 6종 → icons/opt-N.png (512px) + preview.png"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import math
S = 1024  # 크게 그린 뒤 줄여서 부드럽게
F = "C:/Windows/Fonts/"
def font(name, size, idx=0): return ImageFont.truetype(F + name, size, index=idx)
def center_text(d, xy, t, f, fill):
    b = d.textbbox((0, 0), t, font=f); d.text((xy[0] - (b[0] + b[2]) / 2, xy[1] - (b[1] + b[3]) / 2), t, font=f, fill=fill)
def grad(c1, c2):
    im = Image.new("RGB", (S, S)); d = ImageDraw.Draw(im)
    for y in range(S):
        k = y / S; d.line([(0, y), (S, y)], fill=tuple(round(a + (b - a) * k) for a, b in zip(c1, c2)))
    return im
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
out = []

# 1) 축의금 봉투: 흰 봉투 + 붉은 '祝' 띠
im = grad(hexc("#B5523B"), hexc("#8E3A28")); d = ImageDraw.Draw(im)
d.rounded_rectangle([212, 300, 812, 724], 28, fill="#FBF7F0")
d.polygon([(212, 330), (512, 540), (812, 330), (812, 300), (212, 300)], fill="#EFE6D8")
d.line([(212, 330), (512, 540), (812, 330)], fill="#D9CBB6", width=6)
d.rounded_rectangle([452, 300, 572, 724], 0, fill="#C8382A")
center_text(d, (512, 620), "祝", font("batang.ttc", 120, 0), "#FBF7F0")
out.append(("봉투", im))

# 2) 한자 祝: 금색 글씨, 진홍 바탕 (전통 축의금 봉투 느낌)
im = grad(hexc("#A3262A"), hexc("#6E1518")); d = ImageDraw.Draw(im)
d.rounded_rectangle([120, 120, 904, 904], 60, outline="#D9B45A", width=10)
center_text(d, (512, 500), "祝", font("batang.ttc", 560, 0), "#E6C46A")
out.append(("祝 한자", im))

# 3) 반지 두 개
im = grad(hexc("#2B2622"), hexc("#14110F")); d = ImageDraw.Draw(im)
for cx, col in ((420, "#E3C27A"), (604, "#F3F1EC")):
    d.ellipse([cx - 210, 300, cx + 210, 720], outline=col, width=46)
d.polygon([(380, 300), (420, 250), (460, 300), (420, 330)], fill="#CFE8F5")
out.append(("반지", im))

# 4) 지폐 다발 (돈다발 효과와 같은 지폐)
im = grad(hexc("#FBF3DE"), hexc("#F1E2B8")); d = ImageDraw.Draw(im)
for i, (dx, dy, ang) in enumerate([(0, 40, -14), (0, 0, -4), (0, -40, 7)]):
    b = Image.new("RGBA", (640, 300), (0, 0, 0, 0)); g = ImageDraw.Draw(b)
    g.rounded_rectangle([0, 0, 639, 299], 18, fill=("#E9C452" if i != 1 else "#A9D18E"), outline=("#A57F22" if i != 1 else "#5E8C46"), width=10)
    g.rounded_rectangle([24, 24, 615, 275], 10, outline=("#A57F22" if i != 1 else "#5E8C46"), width=4)
    g.ellipse([400, 70, 560, 230], fill=("#C9A23C" if i != 1 else "#7FAF6A"))
    g.text((60, 110), "50000" if i != 1 else "10000", font=font("malgunbd.ttf", 64), fill=("#7A5B12" if i != 1 else "#3E6A2C"))
    b = b.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(b, (512 - b.width // 2 + dx, 512 - b.height // 2 + dy), b)
d = ImageDraw.Draw(im); d.rectangle([462, 300, 562, 724], fill="#B5523B")
out.append(("돈다발", im))

# 5) 하트 속 ₩
im = grad(hexc("#F6E7E2"), hexc("#EBCFC6")); d = ImageDraw.Draw(im)
pts = [(512 + 330 * 16 * math.sin(t) ** 3 / 16, 470 - 330 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [i / 200 * 2 * math.pi for i in range(200)]]
d.polygon(pts, fill="#B5523B")
center_text(d, (512, 470), "₩", font("malgunbd.ttf", 340), "#FFFFFF")
out.append(("하트 ₩", im))

# 6) 우리 사진 (손 흔드는 사진 얼굴 부분)
src = Image.open("../docs/img/loading.jpg").convert("RGB")
w, h = src.size; box = (int(w * .12), int(h * .30), int(w * .62), int(h * .30) + int(w * .50))
im = src.crop(box).resize((S, S), Image.LANCZOS)
out.append(("우리 사진", im))

tiles = []
for i, (label, im) in enumerate(out, 1):
    ic = im.resize((512, 512), Image.LANCZOS); ic.save(f"opt-{i}.png")
    tiles.append((label, ic))

# 미리보기: 폰 홈 화면처럼 둥근 모서리 + 이름
cell, pad = 300, 40
sheet = Image.new("RGB", (pad + 3 * (cell + pad), pad + 2 * (cell + 90)), "#EDEFF2")
d = ImageDraw.Draw(sheet); lf = font("malgunbd.ttf", 30)
mask = Image.new("L", (220, 220), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, 219, 219], 50, fill=255)
for i, (label, ic) in enumerate(tiles):
    x = pad + (i % 3) * (cell + pad) + 40; y = pad + (i // 3) * (cell + 90)
    sheet.paste(ic.resize((220, 220), Image.LANCZOS), (x, y), mask)
    center_text(d, (x + 110, y + 255), f"{i + 1}. {label}", lf, "#1E2024")
sheet.save("preview.png"); print("ok", sheet.size)
