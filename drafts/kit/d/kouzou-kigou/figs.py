# -*- coding: utf-8 -*-
"""構造計算の記号 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
from mech import Beam
F = []; OT = "#b24d0c"; TF, PF = "#cfeae3", "#ded3ee"      # 引張（緑）・圧縮（紫）の塗り


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def glyph(f, x, y, s, size=60, c="navy", it=True):
    """本の数式で使われる書体（セリフ体）の文字。y=文字の中央"""
    f.raw(f'<text x="{x:.1f}" y="{y + size * 0.33:.1f}" font-size="{size}" font-family="FreeSerif, Times New Roman, serif" font-style="{"italic" if it else "normal"}" fill="{C.get(c, c)}" text-anchor="middle">{s}</text>')


def cyl(f, x, y, w, h, fill=CONC2, c="navy"):
    """円柱（試験体）。(x, y)=底の中央"""
    r = w * 0.17; f.path(f"M {x - w / 2} {y - h} V {y} A {w / 2} {r} 0 0 0 {x + w / 2} {y} V {y - h}", c, 2.2, fill); f.ellipse(x, y - h, w / 2, r, "#eef3f6", c, 2.2)


def person_floor(f, x, y, h=44): [person(f, x + d, y, h) for d in (-30, 0, 30)]


def f01():
    f = Fig("kzg01_girisha", 500, "ギリシャ文字は、部材の中の力や変形を表すときによく使います。", "本や規準によって、同じ量を別の文字で表すこともあります。")
    top = f.panels(["σ シグマ", "τ タウ", "ε イプシロン"], ["t"] * 3, bottom=200, size=22); bot = f.panels(["δ デルタ", "λ ラムダ", "θ シータ"], ["n"] * 3, y=212, size=22)
    for p, n1, n2 in zip(top + bot, ("応力度", "せん断応力度", "ひずみ度", "たわみ・変位", "細長比", "角度・たわみ角"), ("1 mm^2 あたりの力", "ずらす向きの応力度", "伸び縮みの割合", "動いた量", "柱の細長さ", "回った角度")): y = p.y0 + 104; f.t(p.cx - 6, y + 14, n1, 18, "navy", True, "r"); f.t(p.cx + 6, y + 14, n2, 15.5, "slate", a="l")
    a, b, c = top; y = a.y0 + 46; f.rect(a.cx - 96, y - 26, 110, 52, STEEL, "navy", 2.2); [f.arrow(a.cx + 16, y - 21 + 10.5 * i, a.cx + 66, y - 21 + 10.5 * i, "teal", 2.6, 8) for i in range(5)]; f.t(a.cx + 86, y, "σ", 26, "teal", True)
    x = b.cx; f.rect(x - 90, y - 32, 86, 52, STEEL, "navy", 2.2); f.rect(x + 4, y - 20, 86, 52, STEEL, "navy", 2.2); f.arrow(x - 12, y + 14, x - 12, y - 26, "blue", 3, 9); f.arrow(x + 12, y - 14, x + 12, y + 26, "blue", 3, 9); f.t(x + 112, y, "τ", 26, "blue", True)
    x = c.cx - 104; f.rect(x, y - 34, 160, 22, "#f4f7fa", "slate", 1.8); f.rect(x, y + 8, 160, 22, STEEL, "navy", 2.2); f.rect(x + 160, y + 8, 26, 22, TF, "teal", 2.2); f.arrow(x + 190, y + 19, x + 224, y + 19, "orange", 3.4, 10); f.t(x + 170, y - 23, "伸び", 15.5, "teald", True, "l")
    a, b, c = bot; y = a.y0 + 28; bm = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 1)]).solve(); x0, x1 = a.cx - 100, a.cx + 100; f.line(x0, y, x1, y, "slate", 1.6, "6 5"); v = f.beam_defl(bm, x0, x1, y, 36, "navy", 6, None); f.support("pin", x0, y + 3, s=0.8); f.support("roller", x1, y + 3, s=0.8); f.arrow(a.cx, y + 1, a.cx, y + 31, "red", 2.8, 9); f.t(a.cx + 14, y + 13, "δ", 23, "red", True, "l")
    y = b.y0 + 88; f.rect(b.cx - 76, y - 62, 46, 62, STEEL, "navy", 2.2); f.rect(b.cx + 44, y - 84, 12, 84, STEEL, "navy", 2.2); f.hatch(b.cx - 53, y + 1, 70); f.hatch(b.cx + 50, y + 1, 50); f.t(b.cx - 22, y - 30, "λ が小", 16, "slate", a="l"); f.t(b.cx + 68, y - 40, "λ が大", 17, "red", True, "l")
    y = c.y0 + 34; bm = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 1)]).solve(); x0, x1 = c.cx - 104, c.cx + 104; f.line(x0, y, x1, y, "slate", 1.6, "6 5"); f.beam_defl(bm, x0, x1, y, 40, "navy", 6, None); f.support("pin", x0, y + 3, s=0.8); f.support("roller", x1, y + 3, s=0.8); sl = math.degrees(math.atan(bm.th[0] / max(-q for q in bm.v) * 40 / (208 / 6))); angle(f, x0, y, 66, 0, sl, None, "red", 3); f.t(x0 + 82, y + 14, "θ", 22, "red", True); F.append(f)


def f02():
    f = Fig("kzg02_chikara", 452, "外から働く力は P・w、支点の力は R・H・V、部材の中の力は N・Q・M です。", "右の図の矢印は、N・Q・M のプラスの向きの一例です。")
    a, b = f.panels(["梁にかかる力と反力", "切り口に生じる力（応力）"], ["o", "t"], [1.5, 1]); x0, x1, y = a.x0 + 92, a.x1 - 52, 196; L = x1 - x0; X = lambda t: x0 + L * t
    f.udl(X(0), X(0.42), y - 4, 34, "w", size=22); f.t(X(0.21), 98, "等分布荷重〔kN/m〕", 15.5, "slate"); th = math.radians(62); px, py = X(0.7), y - 6; f.arrow(px - 74 * math.cos(th), py - 74 * math.sin(th), px, py, "orange", 4.6); f.t(px - 40, py - 82, "P", 22, "orange", True); f.t(px - 24, py - 82, "集中荷重〔kN〕", 15.5, "slate", a="l"); f.beam(x0, x1, y); ya, yb = f.support("pin", x0, y + 3), f.support("roller", x1, y + 3)
    f.arrow(x0 - 18, y + 8, x0 - 66, y + 8, "teal", 4.2, 12); f.t(x0 - 46, y - 14, "H", 21, "teal", True); f.react(x0, ya, "V", 36, size=21); f.react(x1, yb, "R", 32, size=21); f.t(x0 + 18, ya + 28, "鉛直の反力", 15.5, "slate", a="l"); f.t(x1 - 18, yb + 26, "反力", 15.5, "slate", a="r"); f.t(x0 - 84, y + 40, "水平の", 15, "slate", a="l"); f.t(x0 - 84, y + 60, "反力", 15, "slate", a="l"); f.dim(x0, x1, 336, "L（スパン）〔m〕", ext=322)
    cx, cy, w, h = b.cx, 190, 92, 74; f.rect(cx - w / 2, cy - h / 2, w, h, STEEL, "navy", 2.4)
    for s in (-1, 1):
        x = cx + s * w / 2; f.arrow(x + s * 5, cy, x + s * 58, cy, "purple", 4, 12); u = x + s * 14; f.arrow(u, cy - 30 * s, u, cy + 30 * s, "blue", 4, 11); f.moment(x + s * 30, cy, 50, s < 0, None, "red", 4, span=80, start=(140 if s < 0 else 40))
    f.t(cx + w / 2 + 44, cy + 20, "N", 21, "purple", True); f.t(cx + w / 2 + 14, cy - 46, "Q", 21, "blue", True); f.t(cx + w / 2 + 92, cy - 34, "M", 21, "red", True)
    for i, (s, q, u, c) in enumerate((("N", "軸力", "kN", "purple"), ("Q", "せん断力", "kN", "blue"), ("M", "曲げモーメント", "kN・m", "red"))): y = 282 + i * 26; f.t(b.cx - 108, y, s, 19, c, True, "l"); f.t(b.cx - 80, y, f"{q}〔{u}〕", 16.5, "navy", a="l")
    F.append(f)


def f03():
    f = Fig("kzg03_danmen", 452, "寸法は b・h・t、断面の性能は A・S・I・Z・i で表します。", "図心軸は、断面の重心を通る線です。性能の記号は、単位の mm の右上の数字でも見分けられます。")
    a, b, c = f.panels(["長方形断面", "H形断面", "単位で見分ける"], ["n", "n", "t"], [1, 1.1, 1.15]); cy = 200
    x, w, h = a.cx - 8, 88, 176; f.rect(x - w / 2, cy - h / 2, w, h, "#ecd9b8", "navy", 2.4); f.line(x - 74, cy, x + 74, cy, "red", 1.8, CHAIN); f.dim(x - w / 2, x + w / 2, cy + h / 2 + 24, "b（幅）", ext=cy + h / 2 + 4); f.vdim(x + w / 2 + 40, cy - h / 2, cy + h / 2, "h", ext=x + w / 2 + 5, size=18); f.t(x, cy - 54, "A", 24, "navy", True); f.t(x, cy - 26, "断面積", 15.5, "slate"); f.t(a.x0 + 6, cy + 50, "図心軸", 15.5, "red", a="l"); f.leader(a.x0 + 30, cy + 38, x - 62, cy + 1, "red")
    x, H, B, tw_, tf = b.cx - 4, 176, 104, 14, 20; f.hsec(x, cy, H, B, tw_, tf); f.line(x - 80, cy, x + 80, cy, "red", 1.8, CHAIN); f.dim(x - B / 2, x + B / 2, cy + H / 2 + 24, "B（幅）", ext=cy + H / 2 + 4); f.vdim(x + B / 2 + 42, cy - H / 2, cy + H / 2, "H", ext=x + B / 2 + 5, size=18); f.arrow(x - 40, cy + 34, x - 9, cy + 34, "slate", 1.8, 8); f.arrow(x + 40, cy + 34, x + 9, cy + 34, "slate", 1.8, 8); f.t(x - 46, cy + 34, "t_w", 19, "navy", True, "r")
    y0 = cy - H / 2; f.arrow(x - B / 2 - 14, y0 - 22, x - B / 2 - 14, y0 - 2, "slate", 1.8, 8); f.arrow(x - B / 2 - 14, y0 + tf + 22, x - B / 2 - 14, y0 + tf + 2, "slate", 1.8, 8); f.t(x - B / 2 - 24, y0 + tf / 2, "t_f", 19, "navy", True, "r")
    for i, (u, s, n, k) in enumerate((("mm", "i", "断面二次半径", 1), ("mm^2", "A", "断面積", 2), ("mm^3", "S・Z・Z_p", "断面係数など", 3), ("mm^4", "I", "断面二次モーメント", 4))):
        y = 92 + i * 64; f.rect(c.x0 + 8, y - 22, 62, 44, ("#eef3f8", "#dbe6f0", "#c6d6e5", "#b0c5d9")[i], "navy", 1.8, rx=5); f.t(c.x0 + 39, y, u, 19, "navy", True); f.t(c.x0 + 84, y - 11, s, 19, "red", True, "l"); f.t(c.x0 + 84, y + 12, n, 16, "slate", a="l")
    F.append(f)


def f04():
    f = Fig("kzg04_zairyou", 432, "E・G は材料の変形しにくさ、F・F_c は強さ、f は許す応力度の上限です。", "強さの大小と、変形しにくさは、別の性質です。")
    a, b, c = f.panels(["E・G：変形しにくさ", "F・F_c：強さの基準", "f：許容応力度"], ["n", "n", "t"]); P = axes(f, a.x0 + 62, 268, 176, 150, "ひずみ度 ε", "応力度 σ", (0, 1), (0, 1), size=15.5); f.line(*P(0, 0), *P(0.42, 0.95), "red", 3.6); f.line(*P(0, 0), *P(0.95, 0.42), "blue", 3.6); f.t(P(0.47, 0)[0], P(0, 0.93)[1], "傾き E が大", 16, "red", True, "l"); f.t(P(0.62, 0)[0], P(0, 0.62)[1], "E が小", 16, "blue", True, "l"); f.t(a.cx, 326, "E：伸び縮み　G：ずれ", 16.5, "navy", True)
    x, y = b.x0 + 78, 180; f.rect(x - 20, y - 48, 40, 96, STEEL, "navy", 2.2); f.arrow(x, y - 52, x, y - 92, "teal", 4.4, 12); f.arrow(x, y + 52, x, y + 92, "teal", 4.4, 12); f.t(x + 32, y, "F", 24, "navy", True, "l"); f.t(x, 292, "鋼材の", 16, "slate"); f.t(x, 315, "基準強度", 16, "slate")
    x = b.x1 - 84; cyl(f, x, y + 50, 54, 100); f.arrow(x, y - 102, x, y - 58, "purple", 4.4, 12); f.arrow(x, y + 98, x, y + 60, "purple", 4.4, 12); f.t(x + 36, y, "F_c", 24, "navy", True, "l"); f.t(x, 292, "コンクリートの", 16, "slate"); f.t(x, 315, "設計基準強度", 16, "slate")
    x0, y = c.x0 + 40, 262; f.line(c.x0 + 20, y, c.x1 - 20, y, "slate", 2.4); f.rect(x0, y - 168, 58, 168, "#dbe6f0", "navy", 2.2); f.rect(x0 + 112, y - 112, 58, 112, TF, "teal", 2.2); f.t(x0 + 29, y - 84, "F", 26, "navy", True); f.t(x0 + 141, y - 56, "f", 26, "teal", True); f.line(x0 + 58, y - 168, x0 + 186, y - 168, "slate", 1.5, "5 4"); f.arrow(x0 + 186, y - 166, x0 + 186, y - 114, "red", 2.6, 9); f.t(x0 + 194, y - 140, "余裕", 16.5, "red", True, "l"); f.t(x0 + 29, 284, "強さの基準", 15.5, "slate"); f.t(x0 + 141, 284, "上限（長期の例）", 15.5, "slate"); f.t(c.cx, 326, "F から長期・短期ごとに決める", 16.5, "teald", True); F.append(f)


def f05():
    f = Fig("kzg05_soeji", 412, "本体の文字が「何の量か」、添え字が「どんな種類か」を表します。", "添え字は、おもに英語の頭文字です。"); a, b = f.panels(["記号の組み立て", "σ に付く添え字の例"], ["n", "t"], [1, 2.35])
    glyph(f, a.cx - 14, 172, "σ", 120); f.t(a.cx + 34, 206, "t", 44, "red", True); f.line(a.cx - 42, 118, a.cx - 50, 100, "slate", 1.5); f.t(a.cx - 50, 86, "本体：応力度", 17, "navy", True); f.line(a.cx + 38, 232, a.cx + 42, 262, "slate", 1.5); f.t(a.cx + 14, 278, "添え字：引張（tension）", 16.5, "red", True); f.t(a.cx, 312, "→ 引張応力度", 18.5, "teald", True)
    for i, (s, n, e) in enumerate((("σ_c", "圧縮", "compression"), ("σ_t", "引張", "tension"), ("σ_b", "曲げ", "bending"), ("σ_y", "降伏", "yield"))):
        x = b.x0 + b.w * (i + 0.5) / 4; y = 178; f.t(x, 88, s, 30, "red", True); f.t(x, 278, n, 19, "navy", True); f.t(x, 306, e, 16.5, "slate"); i and f.line(b.x0 + b.w * i / 4, 76, b.x0 + b.w * i / 4, 318, "line", 1.4)
        if i == 0: f.rect(x - 22, y - 30, 44, 60, PF, "purple", 2.2); f.arrow(x, y - 66, x, y - 34, "purple", 4, 11); f.arrow(x, y + 66, x, y + 34, "purple", 4, 11)
        if i == 1: f.rect(x - 22, y - 30, 44, 60, TF, "teal", 2.2); f.arrow(x, y - 34, x, y - 68, "teal", 4, 11); f.arrow(x, y + 34, x, y + 68, "teal", 4, 11)
        if i == 2: f.line(x, y - 56, x, y + 56, "navy", 2.6); f.poly([(x, y - 56), (x - 44, y - 56), (x, y)], PF, "purple", 2.2); f.poly([(x, y + 56), (x + 44, y + 56), (x, y)], TF, "teal", 2.2)
        if i == 3: f.arrow(x - 54, y + 54, x + 58, y + 54, "slate", 2, 8); f.arrow(x - 54, y + 54, x - 54, y - 58, "slate", 2, 8); f.curve([(x - 54, y + 54), (x - 20, y - 26), (x + 48, y - 26)], "red", 3.2); f.circle(x - 20, y - 26, 6, "red", "white", 2); f.t(x - 2, y - 44, "降伏", 15.5, "red", True)
    F.append(f)


def f06():
    f = Fig("kzg06_onaji", 470, "同じ文字でも、使う場面によって意味が変わります。", "式の前後と単位を見ると、どちらの意味かがわかります。"); ps = f.panels(["Z", "γ（ガンマ）", "S", "P"], ["n"] * 4, size=23)
    for p, (t1, u1), (t2, u2) in zip(ps, (("断面係数", "mm^3"), ("せん断ひずみ度", "単位なし"), ("断面一次モーメント", "mm^3"), ("集中荷重", "kN")), (("地震地域係数", "単位なし"), ("単位体積重量", "kN/m^3"), ("積雪荷重", "N/m^2"), ("積載荷重", "N/m^2"))):
        f.line(p.x0 + 8, 224, p.x1 - 8, 224, "line", 1.6); f.t(p.cx, 176, t1, 17.5, "navy", True, maxw=p.w - 8); f.t(p.cx, 202, u1, 17, "red", True); f.t(p.cx, 336, t2, 17.5, "navy", True); f.t(p.cx, 362, u2, 17, "red", True)
    a, b, c, d = ps; y = 116; f.hsec(a.cx, y, 88, 66, 7, 11); f.moment(a.cx, y, 52, True, None, "red", 3, span=70, start=-35)
    f.circle(a.cx, 278, 38, "#e4f0f6", "blue", 2); [f.ellipse(a.cx, 278, r, 38, "none", "blue", 1.2) for r in (13, 27)]; f.line(a.cx - 38, 278, a.cx + 38, 278, "blue", 1.2); f.path(f"M {a.cx + 10} 290 C {a.cx - 6} 270 {a.cx - 2} 252 {a.cx + 10} 252 C {a.cx + 22} 252 {a.cx + 26} 270 {a.cx + 10} 290 Z", "red", 2, "#fbe3dc"); f.circle(a.cx + 10, 264, 4, "red", None)
    x, s = b.cx - 42, 68; f.poly([(x, 152), (x + 18, 152 - s), (x + 18 + s, 152 - s), (x + s, 152)], STEEL, "navy", 2.2); f.rect(x, 152 - s, s, s, "none", "slate", 1.5, dash="5 4"); angle(f, x, 152, 48, 90, 90 - math.degrees(math.atan2(18, s)), None, "red", 3); f.t(x + 28, 152 - 34, "γ", 20, "red", True)
    cx, cy, _, _ = box(f, b.cx - 44, 314, 58, 52, 34); f.t(cx, cy, "1 m^3", 16.5, "navy", True)
    f.rect(c.cx - 26, 74, 52, 84, "#f4f7fa", "navy", 2.2); f.rect(c.cx - 26, 74, 52, 42, F_M, "red", 2.2); f.line(c.cx - 48, 116, c.cx + 48, 116, "slate", 1.6, CHAIN); f.circle(c.cx, 95, 4, "red", None)
    x = c.cx; f.line(x - 40, 318, x - 40, 272, "navy", 5); f.line(x + 40, 318, x + 40, 272, "navy", 5); f.line(x - 44, 270, x + 44, 270, "navy", 5); f.poly([(x - 46, 267), (x - 40, 252), (x - 14, 247), (x + 14, 250), (x + 40, 251), (x + 46, 267)], "#e8f2fa", "blue", 1.8)
    x = d.cx; f.beam(x - 70, x + 70, 134, 6); f.support("pin", x - 70, 137, s=0.7); f.support("roller", x + 70, 137, s=0.7); f.load(x, 131, 44); f.rect(x - 68, 306, 136, 12, CONC2, "navy", 2); person_floor(f, x, 305); F.append(f)


def f07():
    f = Fig("kzg07_nita", 470, "形が似ている文字は、前後の式と単位も合わせて見分けます。", "本の数式で使われる斜めの書体の例です。書体によって形は少し変わります。")
    top = f.panels(["ν と v", "ρ と p", "ω と w"], ["n"] * 3, bottom=196, size=21); bot = f.panels(["I と i と l", "σ と 6", "γ と r"], ["n"] * 3, y=200, size=21)
    D = (((("ν", "ニュー", "ポアソン比"), ("v", "ブイ", "速度など"))), ((("ρ", "ロー", "密度"), ("p", "ピー", "圧力など"))), ((("ω", "オメガ", "円振動数"), ("w", "ダブリュー", "等分布荷重"))), ((("I", "アイ", "断面二次モーメント"), ("i", "小文字のアイ", "断面二次半径"), ("l", "エル", "長さ"))), ((("σ", "シグマ", "応力度"), ("6", "ろく", "数字"))), ((("γ", "ガンマ", "せん断ひずみ度"), ("r", "アール", "半径"))))
    for p, it in zip(top + bot, D):
        n = len(it)
        for i, (g, r, m) in enumerate(it): x = p.x0 + p.w * (i + 0.5) / n; glyph(f, x, p.y0 + 28, g, 62, "navy" if i == 0 else OT if i == 1 else "purple", it=(g != "6")); f.t(x, p.y0 + 76, r, 16, "navy", True, maxw=p.w / n - 4); f.t(x, p.y0 + 99, m, 15, "slate", maxw=p.w / n - 2, minsize=11.5) if n < 3 else f.t(x, p.y0 + 99, ("単位 mm^4", "単位 mm", "長さ")[i], 14.5, "slate"); i and f.line(p.x0 + p.w * i / n, p.y0 + 4, p.x0 + p.w * i / n, p.y0 + 106, "line", 1.3)
    F.append(f)


def f08():
    f = Fig("kzg08_oomoji", 420, "大文字の Σ は「合計」、Δ は「変化した量」を表す記号です。", "小文字の σ は応力度、δ はたわみや変位を表します。"); a, b = f.panels(["Σ と σ（どちらもシグマ）", "Δ と δ（どちらもデルタ）"], ["n", "n"])
    for p in (a, b): f.line(p.cx, 76, p.cx, 330, "line", 1.4)
    x = a.x0 + a.w * 0.25; glyph(f, x, 104, "Σ", 64, "navy", False)
    for i, h in enumerate((30, 46, 38)): f.load(x - 44 + 44 * i, 206, h, f"{(20, 30, 25)[i]}", size=16); 
    f.beam(x - 70, x + 70, 210, 6); f.t(x, 246, "ΣP ＝ 20＋30＋25", 16.5, "navy", True); f.t(x, 272, "＝ 75 kN", 16.5, "navy", True); f.t(x, 310, "全部足す", 18, "teald", True)
    x = a.x0 + a.w * 0.75; glyph(f, x, 104, "σ", 64, "navy"); f.rect(x - 78, 168, 84, 56, STEEL, "navy", 2.2); [f.arrow(x + 8, 174 + 11 * i, x + 54, 174 + 11 * i, "teal", 2.4, 8) for i in range(5)]; f.t(x, 258, "1 mm^2 あたりの力", 16.5, "navy", True); f.t(x, 310, "応力度", 18, "teald", True)
    x = b.x0 + b.w * 0.25; glyph(f, x, 104, "Δ", 64, "navy", False); f.rect(x - 78, 158, 124, 20, "#f4f7fa", "slate", 1.8); f.rect(x - 78, 196, 124, 20, STEEL, "navy", 2.2); f.rect(x + 46, 196, 22, 20, TF, "teal", 2.2); f.line(x + 46, 152, x + 46, 230, "slate", 1.3, "4 3"); f.t(x + 60, 234, "ΔL", 18, "teal", True); f.t(x, 266, "長さの変化", 16.5, "navy", True); f.t(x, 310, "変化した量", 18, "teald", True)
    x = b.x0 + b.w * 0.75; glyph(f, x, 104, "δ", 64, "navy"); bm = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 1)]).solve(); f.line(x - 78, 176, x + 78, 176, "slate", 1.5, "6 5"); f.beam_defl(bm, x - 78, x + 78, 176, 40, "navy", 6, None); f.support("pin", x - 78, 179, s=0.7); f.support("roller", x + 78, 179, s=0.7); f.arrow(x, 177, x, 211, "red", 2.8, 9); f.t(x + 14, 190, "δ", 21, "red", True, "l"); f.t(x, 266, "梁が動いた量", 16.5, "navy", True); f.t(x, 310, "たわみ・変位", 18, "teald", True); F.append(f)


def f09():
    f = Fig("kzg09_shiki", 442, "式は、記号の意味と単位を1つずつ確かめると読めます。", "σ ＝ M/Z なら「シグマ イコール エム割るゼット」と読めます。"); a, b, c = f.panels(["σ ＝ M/Z", "δ ＝ 5wL^4/384EI", "λ ＝ L_k/i"], ["t", "n", "n"], [1.35, 1.1, 1])
    f.eq(a.cx, 176, "σ=\\frac{M}{Z}", 48, "navy"); f.leader(a.x0 + 78, 104, a.cx - 78, 156); f.t(a.x0 + 74, 80, "応力度", 17.5, "teald", True); f.t(a.x0 + 92, 232, "N/mm^2", 17, "red", True); f.line(a.x0 + 92, 219, a.cx - 76, 200, "slate", 1.3)
    f.leader(a.x1 - 92, 96, a.cx + 66, 132); f.t(a.x1 - 92, 80, "曲げモーメント", 17.5, "teald", True); f.t(a.x1 - 60, 126, "N・mm", 17, "red", True); f.leader(a.x1 - 92, 236, a.cx + 56, 210); f.t(a.x1 - 78, 252, "断面係数", 17.5, "teald", True); f.t(a.x1 - 60, 214 - 18, "mm^3", 17, "red", True)
    f.rect(a.x0 + 14, 284, a.w - 28, 46, "#fdf1ee"); f.t(a.cx, 307, "単位：N・mm ÷ mm^3 ＝ N/mm^2", 18, "red", True)
    f.eq(b.cx, 122, "δ=\\frac{5wL^4}{384EI}", 27, "navy")
    for i, (s, n, u) in enumerate((("δ", "たわみ", "mm"), ("w", "等分布荷重", "N/mm"), ("L", "スパン", "mm"), ("E", "ヤング係数", "N/mm^2"), ("I", "断面二次モーメント", "mm^4"))): y = 190 + i * 32; f.t(b.x0 + 14, y, s, 19, "navy", True, "l"); f.t(b.x0 + 38, y, n, 16, "teald", True, "l"); f.t(b.x1 - 6, y, u, 16, "red", True, "r")
    f.eq(c.cx, 122, "λ=\\frac{L_k}{i}", 27, "navy")
    for i, (s, n, u) in enumerate((("λ", "細長比", "単位なし"), ("L_k", "座屈長さ", "mm"), ("i", "断面二次半径", "mm"))): y = 190 + i * 32; f.t(c.x0 + 10, y, s, 19, "navy", True, "l"); f.t(c.x0 + 42, y, n, 16, "teald", True, "l"); f.t(c.x1 - 10, y, u, 16, "red", True, "r")
    F.append(f)


def arc(cx, cy, rx, ry, a0, a1, n=40): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy - ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def bez(p, q, r, s, n=24): return [tuple((1 - t) ** 3 * p[k] + 3 * (1 - t) ** 2 * t * q[k] + 3 * (1 - t) * t * t * r[k] + t ** 3 * s[k] for k in (0, 1)) for t in (i / n for i in range(n + 1))]


def f10():
    f = Fig("kzg10_tegaki", 398, "σ と δ は輪を1つ、ε は「3」を左右逆にした形で書きます。", "矢印は書く順番の一例です。決まりはないので、読み分けられる形で書けば十分です。"); ps = f.panels(["σ（シグマ）", "δ（デルタ）", "ε（イプシロン）"], ["n"] * 3, size=21); k = 1.25; oy = 186
    S = {0: arc(0, 8, 42, 42, 80, 440) + [(20, -33), (66, -36)], 1: bez((40, -66), (20, -84), (-32, -84), (-28, -56)) + bez((-28, -56), (-24, -36), (38, -22), (40, 12)) + arc(0, 12, 40, 38, 0, -322), 2: arc(6, -26, 30, 26, 40, 262) + arc(4, 27, 36, 28, 98, 318)}
    for i, (p, cap) in enumerate(zip(ps, ("左回りに輪 → 右へのばす", "上から下りて、右回りに輪", "上から下へ、くぼみを2つ"))):
        pts = [(p.cx + k * x, oy + k * y) for x, y in S[i]]; f.curve(pts, "#c9d6e2", 13); f.circle(pts[0][0], pts[0][1], 9, "red", "white", 2)
        cut = {0: ((3, 13), (16, 26), (len(pts) - 2, len(pts) - 1)), 1: ((8, 20), (27, 44), (56, 74)), 2: ((6, 22), (46, 62), (68, 80))}[i]
        for u, v in cut: seg = pts[u:v + 1]; f.curve(seg[:-1] if len(seg) > 2 else seg[:1] + [((seg[0][0] + seg[1][0]) / 2, (seg[0][1] + seg[1][1]) / 2)], "red", 2.6); w = seg[-2]; e = seg[-1]; L = math.hypot(e[0] - w[0], e[1] - w[1]); f.arrow(e[0] - (e[0] - w[0]) / L * 12, e[1] - (e[1] - w[1]) / L * 12, e[0], e[1], "red", 2.6, 10)
        f.t(pts[0][0] + (24 if i != 0 else 0), pts[0][1] - (4 if i else 24), "始点", 15.5, "red", True, "l" if i else "m"); f.t(p.cx, 288, cap, 17.5, "navy", True, maxw=p.w - 8)
    F.append(f)


def f11():
    f = Fig("kzg11_machigai", 456, "言葉・単位・添え字の3つを、式に入れる前に確かめます。", "右の M_y と M_p は、鋼のように降伏する材料の長方形断面の場合です。"); a, b, c = f.panels(["応力と応力度", "kN と N の混在", "添え字の見落とし"], ["r", "r", "r"], size=20)
    for p, n1, o1, o2 in ((a, "軸力 N も応力度 σ も同じ", "N は断面全体の力〔kN〕", "σ は 1 mm^2 あたり〔N/mm^2〕"), (b, "60 ÷ 3000 ＝ 0.02", "60 kN ＝ 60000 N", "60000 ÷ 3000 ＝ 20 N/mm^2"), (c, "M_y と M_p は同じ値", "M_y は縁が降伏するとき", "M_p は全体が降伏（1.5倍）")):
        f.rect(p.x0 + 4, 228, p.w - 8, 44, "#fdf1ee", None); f.rect(p.x0 + 4, 280, p.w - 8, 74, "#e9f6f2", None); f.cross(p.x0 + 24, 250, 7.5); f.check(p.x0 + 24, 317, 9.5); f.t(p.x0 + 44, 250, n1, 16.5, "red", True, "l", maxw=p.w - 52); f.t(p.x0 + 44, 303, o1, 16.5, "teald", True, "l", maxw=p.w - 52); f.t(p.x0 + 44, 331, o2, 16.5, "teald", True, "l", maxw=p.w - 52)
    y = 116; f.rect(a.cx - 104, y - 26, 96, 52, STEEL, "navy", 2.2); f.arrow(a.cx - 4, y, a.cx + 40, y, "purple", 5, 13); f.t(a.cx + 56, y, "N", 22, "purple", True); f.t(a.cx - 56, y, "全体", 16, "navy", True); f.rect(a.cx - 104, 164, 96, 46, STEEL, "navy", 2.2); [f.arrow(a.cx - 5, 168 + 9.5 * i, a.cx + 36, 168 + 9.5 * i, "teal", 2.2, 7) for i in range(5)]; f.t(a.cx + 54, 187, "σ", 23, "teal", True)
    f.rect(b.cx - 60, 104, 120, 48, STEEL, "navy", 2.2); [f.arrow(b.cx + d * 64, 128, b.cx + d * 108, 128, "orange", 5, 13) for d in (-1, 1)]; f.t(b.cx + 106, 104, "60 kN", 17.5, OT, True); f.t(b.cx - 106, 104, "60 kN", 17.5, OT, True); f.t(b.cx, 180, "断面積 3000 mm^2", 17, "navy", True)
    for d, full in ((-66, False), (66, True)):
        x = c.cx + d; f.line(x, 84, x, 188, "navy", 2.6)
        if full: f.rect(x - 36, 84, 36, 52, PF, "purple", 2.2); f.rect(x, 136, 36, 52, TF, "teal", 2.2)
        else: f.poly([(x, 84), (x - 36, 84), (x, 136)], PF, "purple", 2.2); f.poly([(x, 188), (x + 36, 188), (x, 136)], TF, "teal", 2.2)
        f.t(x, 210, "M_p" if full else "M_y", 19, "red", True)
    F.append(f)


def f12():
    f = Fig("kzg12_mondai", 330); a, b, c = f.panels(["（1）読み方と意味は？", "（2）3つの記号の意味は？", "（3）何を表す？"], ["o"] * 3, bottom=330)
    x, y = a.cx, 160; f.rect(x - 92, y - 36, 88, 56, STEEL, "navy", 2.2); f.rect(x + 4, y - 22, 88, 56, STEEL, "navy", 2.2); f.arrow(x - 12, y + 14, x - 12, y - 30, "blue", 3.2, 10); f.arrow(x + 12, y - 14, x + 12, y + 28, "blue", 3.2, 10); f.t(x, 268, "τ", 40, "navy", True)
    x, yb = b.cx + 0, 208; f.rect(x - 6, 84, 12, yb - 84, STEEL, "navy", 2.2); f.support("pin", x, yb + 2, s=0.62); f.node(x, 84, 6); f.node(x, yb, 6); n = 40; f.curve([(x + 34 * math.sin(math.pi * i / n), 84 + (yb - 84) * i / n) for i in range(n + 1)], "orange", 3, "7 5"); f.vdim(x - 48, 84, yb, "L_k", side="l", ext=x - 9, size=19); f.eq(b.cx, 274, "λ=\\frac{L_k}{i}", 27, "navy")
    x, y = c.cx, 160; f.rect(x - 84, y - 30, 92, 60, STEEL, "navy", 2.2); [f.arrow(x + 10, y - 24 + 12 * i, x + 62, y - 24 + 12 * i, "teal", 2.6, 8) for i in range(5)]; f.t(x, 268, "σ_t ＝ 100 N/mm^2", 25, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
