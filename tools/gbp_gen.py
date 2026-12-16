# Googleビジネスプロフィール投稿の画像（1200x900）を作る。gbp-2612-04.png と同じ型。
# 使い方: python3 tools/gbp_gen.py  → ルートに gbp-XXXX-NN.png を書き出す
from PIL import Image, ImageDraw, ImageFont
import os
SERIF = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SANS = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
JP = 0  # ttc内の日本語フェイス番号は下で探す

def face(path, size):
    for i in range(10):
        f = ImageFont.truetype(path, size, index=i)
        if 'JP' in f.getname()[0]:
            return f
    return ImageFont.truetype(path, size)

BG = (242, 235, 227); CIRCLE = (232, 223, 213); PILL = (139, 90, 43)
INK = (74, 64, 56); SUB = (107, 93, 82); FOOT = (139, 106, 80)

def make(out, pill, title, sub):
    W, H = 1200, 900
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    d.ellipse((820, -160, 1340, 360), fill=CIRCLE)
    d.ellipse((-150, 710, 210, 1070), fill=CIRCLE)
    x = 180
    fp = face(SANS, 30)
    pw = d.textlength(pill, font=fp) + 52
    d.rounded_rectangle((x, 214, x + pw, 278), 32, fill=PILL)
    d.text((x + 26, 246), pill, font=fp, fill=(255, 255, 255), anchor='lm')
    ft = face(SERIF, 64)
    lines = title.split('\n')
    y = 330
    for ln in lines:
        d.text((x, y), ln, font=ft, fill=INK)
        y += 90
    y += 20
    d.rectangle((x, y, x + 120, y + 4), fill=PILL)
    d.text((x, y + 40), sub, font=face(SANS, 32), fill=SUB)
    fb = face(SERIF, 40)
    d.text((x, 806), 'Cogao堂', font=fb, fill=INK, anchor='lm')
    bw = d.textlength('Cogao堂', font=fb)
    d.text((x + bw + 20, 806), 'エラ張りの小顔矯正｜池袋C6出口 徒歩4分', font=face(SANS, 28), fill=FOOT, anchor='lm')
    # 右端に文字がはみ出していないか
    widest = max(d.textlength(l, font=ft) for l in lines)
    assert x + widest < W - 60, (out, widest)
    im.save(out)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = [
    ('gbp-2612-05.png', 'セルフチェック', '横顔の写真で、\nエラが気になったら', '噛みしめのクセを、3つのサインで確かめる'),
    ('gbp-2612-06.png', 'よくあるご質問', 'はじめての方から、\nよく聞かれること', '痛み・服装・通い方・お支払い'),
    ('gbp-2612-07.png', '年末のごあいさつ', '今年も、ありがとう\nございました', '新年は1月2日（土）から営業予定です'),
    ('gbp-2701-01.png', '新年のセルフケア', '今年の小さな習慣に、\n「歯を離す」を', '気づいたときだけで大丈夫です'),
]
if __name__ == '__main__':
    for p in POSTS:
        make(os.path.join(ROOT, p[0]), *p[1:])
        print('ok', p[0])
