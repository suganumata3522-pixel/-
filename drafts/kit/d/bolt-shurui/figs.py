# -*- coding: utf-8 -*-
"""高力ボルトの種類 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []; TF, PF = "#cfeae3", "#ded3ee"; ZN = "#eef1f3"; HOT = "#f08a4b"      # 引張の塗り・圧縮の塗り・めっきの色・熱した鋼


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\div ", "÷").replace("×", "\\,×\\,").replace("÷", "\\,÷\\,").replace("=", "\\,=\\,"), *a, **k)


def stack(f, x0, x1, y, hs, fills=None, sw=2.0):
    """重ねた板の断面。hs=板厚の並び(px)。戻り値=下面の y"""
    for i, h in enumerate(hs): f.rect(x0, y, x1 - x0, h, (fills or [STEEL, PL, STEEL])[i], "navy", sw); y += h
    return y


def f01():
    f = Fig("blt01_toha", 418, "高力ボルトの代表は、トルシア形 S10T・JIS形 F10T・溶融亜鉛めっき F8T の3つです。", "右端の普通ボルトは、強く締めた摩擦を当てにしない、別の種類のボルトです。")
    ps = f.panels(["トルシア形 S10T", "JIS形 F10T", "めっき F8T", "普通ボルト"], "tnno", gap=16, size=19.5)
    for p, kw, a, b, c in zip(ps, (dict(kind="tor", tail=True, gap=3), dict(kind="hex", gap=3), dict(kind="hex", gap=3, fill=ZN), dict(kind="hex", gap=1)),
                              ("頭が丸い", "頭が六角", "頭が六角", "頭が六角"), ("先端がねじ切れて", "座金は両側に", "亜鉛めっきで", "母屋・胴縁など"), ("締付けの完了がわかる", "1枚ずつ入れる", "さびを防ぐ", "二次部材に使う")):
        y2 = stack(f, p.x0 + 22, p.x1 - 22, 128, (20, 24, 20)); bolt(f, p.cx, 128, y2, 28, **kw)
        f.t(p.cx, 82, a, 17, "navy", True); f.t(p.cx, 284, b, 16.5, "slate"); f.t(p.cx, 308, c, 16.5, "slate")
    F.append(f)


def f02():
    f = Fig("blt02_chigai", 456, "高力ボルトは板どうしの摩擦で、普通ボルトは軸と孔の壁で、力を伝えます。", "すき間は大きく描いています。高力ボルトの図は、摩擦接合に使う場合です。")
    a, b = f.panels(["高力ボルト（摩擦接合）", "普通ボルト"], ["t", "o"]); y, h, d, g = 168, 38, 38, 7
    for p, k in ((a, 0), (b, 1)):
        x = p.cx; xl, xr = p.x0 + 62, p.x1 - 62; s = g if k else 0            # s=板がすべった量
        f.rect(xl - s, y, x + 92 - xl, h, STEEL, "navy", 2.2); f.rect(x - 92 + s, y + h, xr - x + 92, h, PL, "navy", 2.2)
        f.rect(x - d / 2 - g - s, y + 1, d + 2 * g, h - 1, "white", "navy", 1.6); f.rect(x - d / 2 - g + s, y + h, d + 2 * g, h - 1, "white", "navy", 1.6)
        bolt(f, x, y, y + 2 * h, d, "tor" if not k else "hex"); f.arrow(xl - s - 4, y + h / 2, xl - s - 48, y + h / 2, "orange", 5); f.arrow(xr + s + 4, y + 1.5 * h, xr + s + 48, y + 1.5 * h, "orange", 5)
        if not k:
            for q in (-1, 1): f.arrow(x + q * 62, y - 44, x + q * 62, y - 4, "purple", 4, 12); f.arrow(x + q * 62, y + 2 * h + 44, x + q * 62, y + 2 * h + 4, "purple", 4, 12)
            f.t(x + 82, y - 34, "板を押さえる力", 16.5, "purple", True, "l"); f.line(x - 90, y + h, x - d / 2 - g, y + h, "teal", 6); f.line(x + d / 2 + g, y + h, x + 90, y + h, "teal", 6)
            f.line(x - 72, y + h + 4, x - 112, 296, "teal", 1.6); f.t(x - 114, 310, "ここの摩擦で伝える", 17, "teald", True); f.t(x + 112, 310, "軸は孔の壁に触れない", 16.5, "slate")
        else:
            f.line(x + d / 2 + 1, y + 2, x + d / 2 + 1, y + h - 2, "red", 6); f.line(x - d / 2 - 1, y + h + 2, x - d / 2 - 1, y + 2 * h - 2, "red", 6)
            f.line(x + d / 2 + 4, y + 10, x + 78, y - 26, "red", 1.6); f.t(x + 82, y - 38, "孔の壁を押す", 17, "red", True, "l"); f.line(x - d / 2 - 4, y + 2 * h - 10, x - 78, y + 2 * h + 36, "red", 1.6); f.t(x - 84, y + 2 * h + 48, "孔の壁を押す", 17, "red", True, "r")
            f.line(x - d / 2, y + h, x + d / 2, y + h, "orange", 5); f.line(x + d / 2, y + h + 2, x + 108, y + 2 * h + 58, "orange", 1.6); f.t(x + 106, y + 2 * h + 72, "軸はこの面で切れずに耐える", 16.5, "#b24d0c", True, "m")
    f.t(a.cx, 350, "強く締めた力が、板を密着させる", 17, "navy", True); f.t(b.cx, 350, "板がわずかにずれて、軸に当たる", 17, "navy", True); F.append(f)


def f03():
    f = Fig("blt03_yomikata", 420, "F10T は「摩擦接合に使う、引張強さ 10 tf/cm^2 級のボルト」と読みます。", "10 tf/cm^2 は約 1,000 N/mm^2 です。tf（トンフォース）は、昔の力の単位です。")
    ps = f.panels(["F ＝ 摩擦（Friction）", "10 ＝ 引張強さの級", "T ＝ 引張（Tensile）"], ["t", "o", "n"], size=20)
    for p, s, c in zip(ps, ("F", "10", "T"), ("teal", "orange", "blue")): f.rect(p.cx - 44, 74, 88, 70, "white", c, 3, rx=8); f.t(p.cx, 109, s, 46, c, True)
    x = ps[0].cx; f.rect(x - 96, 204, 150, 26, STEEL, "navy", 2); f.rect(x - 54, 230, 150, 26, PL, "navy", 2); f.line(x - 52, 230, x + 52, 230, "teal", 6); f.arrow(x - 100, 217, x - 136, 217, "orange", 4); f.arrow(x + 100, 243, x + 136, 243, "orange", 4)
    f.t(x, 178, "板と板がこすれる力", 16.5, "teald", True); f.t(x, 304, "力の伝え方を表す", 17, "navy")
    x = ps[1].cx; f.hatch(x, 168, 90, side="t"); f.rect(x - 11, 168, 22, 66, STEEL, "navy", 2); f.poly([(x - 48, 278), (x - 36, 234), (x + 36, 234), (x + 48, 278)], "#fbe3d2", "orange", 2.2); f.t(x, 257, "10 tf", 18, "#b24d0c", True); f.line(x + 13, 200, x + 36, 200, "slate", 1.4); f.t(x + 40, 200, "断面 1 cm^2", 16, "slate", a="l"); f.t(x, 304, "切れるときの強さを表す", 17, "navy")
    x = ps[2].cx; f.rect(x - 70, 214, 140, 28, TF, "teal", 2.4); f.arrow(x - 74, 228, x - 122, 228, "orange", 5); f.arrow(x + 74, 228, x + 122, 228, "orange", 5); f.t(x, 178, "引っ張る", 16.5, "#b24d0c", True); f.t(x, 304, "引張強さで分けた印", 17, "navy"); F.append(f)


def f04():
    f = Fig("blt04_torushia", 470, "先端のピンテールがねじ切れたら、決めた強さまで締まったという合図です。", "最後の確認では、ピンテールに加えて、マークのずれとナットの回転も見ます。")
    ps = f.panels(["① 締める前", "② 専用レンチで回す", "③ 締付けの完了"], ["n", "o", "t"])
    for i, p in enumerate(ps):
        x = p.cx; y2 = stack(f, p.x0 + 40, p.x1 - 40, 118, (22, 24, 22)); d = 34
        tip = bolt(f, x, 118, y2, d, "tor", tail=i < 2, gap=3); q = tip - 0.38 * d
        if i == 0: f.line(x + 16, q, x + 62, q + 22, "slate", 1.5); f.t(x + 66, q + 30, "ピンテール", 17, "navy", True, "l"); f.line(x - 12, tip - 0.86 * d, x - 50, q - 4, "slate", 1.5); f.t(x - 54, q + 2, "細い首", 16.5, "slate", a="r"); f.t(x, 358, "先端に短い軸が付いている", 16.5, "slate")
        if i == 1:
            for q in (-1, 1): f.line(x + q * 40, y2 + 12, x + q * 40, tip + 16, "orange", 5)
            f.path(f"M {x - 20} {tip - 22} V {tip + 8} H {x + 20} V {tip - 22}", "blue", 5); f.rect(x - 48, tip + 16, 96, 32, "#fdefe3", "orange", 2.4, rx=5); f.t(x, tip + 32, "レンチ", 16.5, "#b24d0c", True)
            f.t(x + 52, y2 + 34, "ナットを回す", 16.5, "#b24d0c", True, "l"); f.line(x - 23, tip - 8, x - 47, tip + 4, "blue", 1.6); f.t(x - 50, tip + 8, "先を押さえる", 16, "blue", True, "r")
            f.t(x, 358, "首に、ねじる力がかかる", 16.5, "slate")
        if i == 2:
            yy = tip + 44; f.rect(x - 0.28 * d, yy, 0.56 * d, 5, "#dbe3ec", "navy", 1.8); f.rect(x - 0.4 * d, yy + 5, 0.8 * d, 0.77 * d, BOLT, "navy", 1.8); f.line(x - 24, tip + 22, x + 24, tip + 22, "red", 2.4, "6 5"); f.t(x + 32, tip + 22, "首で切れる", 17, "red", True, "l"); f.t(x, 358, "切れた先は、外れて落ちる", 16.5, "slate")
    F.append(f)


def f05():
    f = Fig("blt05_miwake", 470, "頭の形と座金の枚数を見れば、S10T と F10T を見分けられます。", "S10T は頭が丸く、座金はナット側に1枚。F10T は頭が六角で、座金は両側に1枚ずつです。")
    a, b = f.panels(["トルシア形 S10T", "JIS形 F10T"], ["t", "n"]); d = 40
    for p, k in ((a, "tor"), (b, "hex")):
        x = p.x0 + 300; y2 = stack(f, x - 96, x + 96, 142, (26, 30, 26)); tip = bolt(f, x, 142, y2, d, k, gap=3); X = p.x0 + 92
        f.circle(X, 154, 54, "#dfe6ee" if k == "hex" else "none", "navy" if k == "hex" else None, 2); r = 0.825 * d * (1.155 if k == "hex" else 1.2)
        if k == "hex": f.poly([(X + r * math.cos(math.radians(60 * i + 30)), 154 + r * math.sin(math.radians(60 * i + 30))) for i in range(6)], BOLT, "navy", 2.2)
        else: f.circle(X, 154, r, BOLT, "navy", 2.2)
        f.t(X, 82, "頭の側から見る", 16.5, "slate"); f.t(x, 82, "横から見る", 16.5, "slate"); f.t(X, 232, "頭が丸い" if k == "tor" else "頭が六角", 18, "navy", True)
        if k == "hex": f.line(x + 41, 138, x + 72, 118, "teal", 1.7); f.t(x + 76, 114, "座金", 17, "teald", True, "l"); f.t(X, 256, "まわりの円は座金", 15.5, "slate")
        f.line(x + 41, y2 + 4, x + 72, y2 + 26, "teal", 1.7); f.t(x + 76, y2 + 32, "座金", 17, "teald", True, "l")
        f.t(X, 312, "座金は1枚" if k == "tor" else "座金は2枚", 18, "teald", True); f.t(X, 336, "（ナット側だけ）" if k == "tor" else "（両側に1枚ずつ）", 16, "slate")
        if k == "tor": f.line(x - 14, tip + 1, x - 52, tip + 24, "slate", 1.5); f.t(x - 40, tip + 38, "先端がねじ切れた跡", 16, "slate")
        else: f.t(x, tip + 38, "先端に切れた跡はない", 16, "slate")
    F.append(f)


def f06():
    f = Fig("blt06_mekki", 442, "めっきをした鉄骨には F8T を使いますが、計算の基準張力は F10T の 0.8 倍です。", "基準張力は、平成12年建設省告示第2466号の値です。建築基準法施行令第92条の2の計算に使います。")
    a, b = f.panels(["めっきをした屋外の鉄骨に使う", "基準張力〔N/mm^2〕を比べる"], ["n", "o"]); x = a.cx
    ground(f, a.x0 + 30, a.x1 - 30, 336)
    for q in (-110, 110): f.rect(x + q - 9, 206, 18, 129, STEEL, "navy", 2.2)
    hside(f, x - 150, x + 150, 176, 30, 6); f.rect(x - 62, 126, 124, 48, "#e8edf2", "navy", 2); [f.line(x - 50, 138 + 9 * i, x + 50, 138 + 9 * i, "slate", 1.2) for i in range(4)]
    for q in (-110, 110): plate(f, x + q - 24, 206, 48, 8); [f.circle(x + q + e, 210, 4.5, ZN, "teal", 2) for e in (-17, 17)]
    for i, (dx, dy) in enumerate(((-176, 84), (-128, 96), (-84, 82), (-30, 92), (24, 82), (78, 94), (128, 82), (172, 98))): f.line(x + dx, dy, x + dx - 8, dy + 22, "blue", 2, cap="round")
    f.t(x, 246, "めっき高力ボルト", 17, "teald", True); f.line(x - 70, 240, x - 90, 217, "teal", 1.6); f.line(x + 70, 240, x + 90, 217, "teal", 1.6); f.t(x, 290, "例：設備をのせる架台", 16.5, "slate")
    z, y0, k = b.x0 + 62, 312, 0.42; f.line(z, 88, z, y0, "slate", 1.8); f.line(z, y0, b.x1 - 30, y0, "slate", 1.8)
    for i, (nm, v, fl, c) in enumerate((("2種（F10T）", 500, "#d9e8f5", "blue"), ("1種（F8T）", 400, "#fdefe3", "orange"))): X = z + 56 + i * 164; f.rect(X, y0 - v * k, 96, v * k, fl, c, 2.4); f.t(X + 48, y0 - v * k / 2, str(v), 24, c, True); f.t(X + 48, y0 + 20, nm, 17, "navy", True)
    X = z + 56; f.line(X + 96, y0 - 500 * k, X + 290, y0 - 500 * k, "slate", 1.4, "5 4"); f.t(X + 212, 90, "400 ÷ 500 ＝ 0.8 倍", 17.5, "#b24d0c", True); f.arrow(X + 274, y0 - 500 * k, X + 274, y0 - 400 * k, "red", 3, 10); F.append(f)


def f07():
    f = Fig("blt07_futsuu", 486, "普通ボルトを主要な接合に使えるのは、小規模な建物で、戻り止めをした場合などです。", "左は建築基準法施行令第67条の規模です。右の母屋や胴縁では、よく使われています。")
    a, b = f.panels(["主要な接合に使える規模（令第67条）", "よく使う所：母屋・胴縁"], ["n", "t"], [1.05, 1]); x0, x1, y0, ye, yr = a.x0 + 128, a.x1 - 40, 318, 176, 122; xm = (x0 + x1) / 2
    ground(f, a.x0 + 96, a.x1 - 6, y0); f.poly([(x0, y0), (x0, ye), (xm, yr), (x1, ye), (x1, y0)], "none", "navy", 9, closed=False)
    f.vdim(x0 - 26, ye, y0, "", side="l", ext=x0 - 6); f.t(x0 - 34, 236, "軒の高さ", 16, "slate", a="r"); f.t(x0 - 34, 259, "9 m 以下", 17, "navy", True, "r"); f.dim(x0, x1, 352, "張り間 13 m 以下", ext=332, size=17)
    f.t(xm, 226, "延べ面積", 16.5, "slate"); f.t(xm, 251, "3,000 m^2 以下", 19, "navy", True); f.t(xm, 86, "これより大きい建物は、高力ボルトや溶接など", 16, "slate", maxw=a.w - 20)
    f.circle(x0, ye, 6, "teal", "white", 1.6); f.circle(x1, ye, 6, "teal", "white", 1.6); f.circle(xm, yr, 6, "teal", "white", 1.6); f.t(xm, 292, "緑の丸：主要な接合部", 15.5, "teald")
    X = b.cx - 20; y = 236; hside(f, b.x0 + 24, b.x1 - 24, y, 92, 9, True, True); f.t(X + 6, y + 47, "屋根の梁（大きな鉄骨）", 16.5, "navy")
    # 母屋（溝形）と受けの山形鋼
    angsec(f, X + 6, y, 74, 62, 8, PL)
    f.poly([(X + 4, y - 4), (X - 50, y - 4), (X - 50, y - 24), (X - 43, y - 24), (X - 43, y - 11), (X - 3, y - 11), (X - 3, y - 107), (X - 43, y - 107), (X - 43, y - 94), (X - 50, y - 94), (X - 50, y - 114), (X + 4, y - 114)], "#fdefe3", "#b24d0c", 2.4)
    yy = y - 50; f.rect(X - 8, yy - 6, 52, 12, "#dbe3ec", "navy", 1.6); [f.line(X + 35 + 3 * k, yy - 6, X + 35 + 3 * k, yy + 6, "navy", 0.9) for k in range(3)]      # 軸と、ナットの外のねじ
    f.rect(X - 8, yy - 14, 5, 28, "#dfe6ee", "navy", 1.5); f.rect(X - 19, yy - 11, 11, 22, BOLT, "navy", 1.6)                                                  # 左：座金と六角の頭
    f.rect(X + 14, yy - 14, 5, 28, "#dfe6ee", "navy", 1.5); f.rect(X + 19, yy - 11, 13, 22, BOLT, "navy", 1.6)                                                 # 右：座金とナット
    f.line(X + 46, y - 52, X + 76, y - 78, "teal", 1.6); f.t(X + 80, y - 86, "普通ボルト", 17.5, "teald", True, "l"); f.line(X - 52, y - 102, X - 80, y - 98, "#b24d0c", 1.6); f.t(X - 84, y - 96, "母屋", 18, "#b24d0c", True, "r"); f.t(X + 80, y - 14, "受けの部材", 16, "slate", a="l")
    f.t(b.cx, 86, "母屋は、屋根材を支える細い部材", 16.5, "slate"); f.t(b.cx, 366, "胴縁は、外壁を支える細い部材", 16.5, "slate"); F.append(f)


def f08():
    f = Fig("blt08_rivet", 428, "リベットは、熱した鋲を打ち込み、頭をつぶして固めた昔の接合です。", "いまの建物では、高力ボルトと溶接に替わっています。")
    ps = f.panels(["① 熱した鋲を差し込む", "② 先をたたいてつぶす", "③ 冷えて固まる"], ["o", "o", "n"]); y, h, d = 158, 34, 40
    for i, p in enumerate(ps):
        x = p.cx; f.rect(x - 110, y, 220, h, STEEL, "navy", 2.2); f.rect(x - 110, y + h, 220, h, PL, "navy", 2.2); fl = HOT if i < 2 else BOLT; c = "#b24d0c" if i < 2 else "navy"
        if i == 0: f.rect(x - d / 2 - 3, y, d + 6, 2 * h, "white", "navy", 1.4)
        f.rect(x - d / 2, y - 1, d, 2 * h + (46 if i == 0 else 2), fl, c, 2); f.path(f"M {x - 36} {y} Q {x - 34} {y - 34} {x} {y - 34} Q {x + 34} {y - 34} {x + 36} {y} Z", c, 2, fl)
        if i: f.path(f"M {x - 36} {y + 2 * h} Q {x - 34} {y + 2 * h + 34} {x} {y + 2 * h + 34} Q {x + 34} {y + 2 * h + 34} {x + 36} {y + 2 * h} Z", c, 2, fl)
        if i == 0: f.arrow(x, 74, x, y - 40, "orange", 5); f.t(x + 14, 90, "差し込む", 17, "#b24d0c", True, "l"); f.t(x + 34, y + 2 * h + 28, "赤く熱した鋲", 16.5, "#b24d0c", True, "l")
        if i == 1: f.arrow(x, 330, x, y + 2 * h + 40, "orange", 6); f.t(x + 16, 312, "たたく", 17, "#b24d0c", True, "l"); f.t(x, 92, "頭を押さえておく", 16.5, "slate"); f.arrow(x, 102, x, y - 40, "slate", 3, 9)
        if i == 2:
            for q in (-1, 1): f.arrow(x + q * 66, y - 38, x + q * 66, y - 3, "purple", 4, 12); f.arrow(x + q * 66, y + 2 * h + 38, x + q * 66, y + 2 * h + 3, "purple", 4, 12)
            f.t(x, 92, "縮んで、板をはさむ", 17, "purple", True); f.t(x, 306, "外すには、頭を壊す", 16.5, "slate")
    F.append(f)


def f09():
    f = Fig("blt09_zagane", 440, "座金は押さえる面積を広げ、二重ナットは緩みを防ぎます。", "紫は、ボルトを締めた力が板に広がる範囲です。力の広がり方は模式的に描いています。")
    ps = f.panels(["座金なし", "座金あり", "二重ナット"], ["r", "t", "n"]); y, d = 178, 38
    for i, p in enumerate(ps[:2]):
        x = p.cx; w = 32 if i == 0 else 62; h = 74; e = 34; f.rect(x - 116, y, 232, h, STEEL, "navy", 2.2)
        for q in (-1, 1): f.poly([(x + q * d / 2, y), (x + q * w, y), (x + q * (w + e), y + h), (x + q * d / 2, y + h)], PF, "purple", 1.6)
        f.rect(x - d / 2 - 2, y, d + 4, h, "white"); wt = 10 if i else 0
        if i: f.rect(x - w, y - wt, 2 * w, wt, TF, "teal", 2.4)
        f.rect(x - d / 2, y - wt - 54, d, h + wt + 54 + 26, "#dbe3ec", "navy", 2); f.rect(x - 32, y - wt - 34, 64, 34, BOLT, "navy", 2); [f.line(x + k * 16, y - wt - 34, x + k * 16, y - wt, "navy", 1.2) for k in (-1, 1)]
        if i == 0: f.path(f"M {x - 44} {y + 1} q 6 8 13 8 h 11", "red", 4); f.path(f"M {x + 44} {y + 1} q -6 8 -13 8 h -11", "red", 4); f.t(x + 88, y - 34, "へこむ", 17.5, "red", True); f.line(x + 78, y - 22, x + 42, y - 2, "red", 1.6); f.t(x, 306, "せまい面積に力が集まる", 16.5, "navy", True); f.t(x, 332, "板も一緒に回りやすい", 16, "slate")
        else: f.t(x + 92, y - 40, "座金", 17.5, "teald", True); f.line(x + 84, y - 28, x + 56, y - 12, "teal", 1.6); f.t(x, 306, "広い面積で押さえる", 16.5, "navy", True); f.t(x, 332, "ナットがなめらかに回る", 16, "slate")
    x = ps[2].cx - 24; concrete(f, x - 84, 232, 168, 58); f.rect(x - 70, 216, 140, 16, PL, "navy", 2); f.rect(x - 16, 106, 32, 184, "#dbe3ec", "navy", 2); f.rect(x - 38, 208, 76, 8, BOLT, "navy", 1.8)
    for yy, h in ((180, 28), (148, 28)): f.rect(x - 28, yy, 56, h, BOLT, "navy", 2); [f.line(x + k * 14, yy, x + k * 14, yy + h, "navy", 1.2) for k in (-1, 1)]
    f.line(x + 30, 162, x + 58, 152, "slate", 1.5); f.t(x + 62, 148, "上のナット", 16.5, "navy", True, "l"); f.line(x + 30, 194, x + 58, 192, "slate", 1.5); f.t(x + 62, 190, "下のナット", 16.5, "navy", True, "l")
    f.t(ps[2].cx, 306, "互いに押し合い、緩みにくい", 16.5, "navy", True); f.t(ps[2].cx, 332, "例：柱脚のアンカーボルト", 16, "slate"); F.append(f)


def f10():
    f = Fig("blt10_nagasa", 482, "S10T の M20 で 37 mm の板を締めるなら、長さ 65 mm を選びます。", "5 mm 単位へのそろえ方は、2捨3入・7捨8入といいます。")
    a, b = f.panels(["フランジの継手を締める", "長さを決める手順"], ["n", "t"], [1.12, 1]); s = 3.0; x = a.cx - 12; y = 154
    yy = y
    for t, fl, nm in ((12, PL, "外の添え板 12"), (13, STEEL, "フランジ 13"), (12, PL, "内の添え板 12")): f.rect(x - 78, yy, 156, t * s, fl, "navy", 2.2); f.t(x + 90, yy + t * s / 2, nm, 16.5, "navy", a="l"); yy += t * s
    tip = bolt(f, x, y, yy, 20 * s, "tor", gap=3); f.vdim(x - 92, y, yy, "", side="l", ext=x - 80); f.t(x - 101, (y + yy) / 2 - 11, "締付け長さ", 15.5, "slate", a="r"); f.t(x - 101, (y + yy) / 2 + 12, "37 mm", 18, "navy", True, "r")
    f.vdim(x + 92 + 112, y, tip, "", ext=x + 32); f.t(x + 92 + 104, tip - 34, "ボルトの長さ", 15.5, "slate", a="r"); f.t(x + 92 + 104, tip - 11, "65 mm", 18, "red", True, "r"); f.t(a.cx - 12, 84, "長さは、頭の下から先端まで", 16.5, "slate")
    for i, (h, q) in enumerate((("① 板厚を合計する", "12+13+12=37"), ("② 30 を足す（S10T の M20）", "37+30=67"), ("③ 5 mm 単位にそろえる", "67\\,\\to\\,65\\,mm"))):
        Y = 84 + i * 76; f.t(b.cx, Y, h, 17, "teald", True); f.eq(b.cx, Y + 32, q, 22, "red" if i == 2 else "navy")
    X = lambda v: b.x0 + 24 + (v - 60) * (b.w - 48) / 15; Y = 350
    f.rect(X(62.5), Y - 26, X(67.5) - X(62.5), 26, TF, None); f.line(X(60), Y, X(75), Y, "slate", 2)
    for v in range(60, 76): f.line(X(v), Y, X(v), Y - (13 if v % 5 == 0 else 7), "slate", 2 if v % 5 == 0 else 1.2)
    for v in (60, 65, 70, 75): f.t(X(v), Y + 16, str(v), 16, "red" if v == 65 else "slate", v == 65)
    f.circle(X(67), Y - 7, 5.5, "red", "white", 1.6); f.t(X(67) + 4, Y - 38, "67", 17, "red", True); f.t(X(63.6), Y - 38, "63〜67 → 65", 15.5, "teald", True, "m"); F.append(f)


def f11():
    f = Fig("blt11_honsuu", 446, "短期 500 kN を2面摩擦で伝えるなら、S10T の M20 が片側に4本必要です。", "必要な本数の小数は、かならず切り上げます。板の強さや孔の配置は、別に確かめます。")
    a, b = f.panels(["2枚の添え板ではさむ継手", "本数の計算"], ["n", "t"], [1.35, 1]); x = a.cx; y = 126
    # 正面
    f.rect(a.x0 + 74, y - 30, x - 5 - a.x0 - 74, 60, STEEL, "navy", 2.2); f.rect(x + 5, y - 30, a.x1 - 74 - x - 5, 60, STEEL, "navy", 2.2); f.rect(x - 148, y - 30, 296, 60, PL, "navy", 2.2); f.line(x, y - 30, x, y + 30, "slate", 1.6, "5 4")
    xs = [34, 60, 86, 112]; bolts(f, [x + q * k for k in xs for q in (-1, 1)], [y], 8, "tor"); f.t(x - 73, 78, "片側に4本", 17, "teald", True)
    f.arrow(a.x0 + 70, y, a.x0 + 20, y, "orange", 5); f.arrow(a.x1 - 70, y, a.x1 - 20, y, "orange", 5); f.t(a.x0 + 38, y - 24, "500 kN", 16.5, "#b24d0c", True); f.t(a.x1 - 38, y - 24, "500 kN", 16.5, "#b24d0c", True)
    # 横
    y = 246; t = 20; f.rect(a.x0 + 74, y - t / 2, x - 5 - a.x0 - 74, t, STEEL, "navy", 2.2); f.rect(x + 5, y - t / 2, a.x1 - 74 - x - 5, t, STEEL, "navy", 2.2)
    for q in (-1, 1): f.rect(x - 148, y + (t / 2 if q > 0 else -t / 2 - 16), 296, 16, PL, "navy", 2)
    for q in (-1, 1):
        for k in xs: bolt(f, x + q * k, y - t / 2 - 16, y + t / 2 + 16, 11, "tor", sw=1.4)
        for s in (-1, 1): f.line(x + q * 6, y + s * t / 2, x + q * 148, y + s * t / 2, "teal", 4) if q < 0 else None
    f.arrow(a.x0 + 70, y, a.x0 + 20, y, "orange", 5); f.arrow(a.x1 - 70, y, a.x1 - 20, y, "orange", 5)
    f.line(x - 142, y + 12, x - 158, y + 54, "teal", 1.6); f.t(x - 150, y + 68, "摩擦の面が2つ（緑の線）", 17, "teald", True); f.t(x + 118, y + 68, "上：正面　下：横から", 15.5, "slate"); 
    f.t(b.cx, 90, "1本あたり（M20・2面・短期）", 16.5, "slate"); f.t(b.cx, 122, "141 kN", 26, "navy", True); f.line(b.x0 + 24, 150, b.x1 - 24, 150, "line", 1.5)
    f.eq(b.cx, 194, "\\frac{500}{141}=3.5…", 25, "navy"); f.arrow(b.cx, 232, b.cx, 258, "slate", 3, 10); f.t(b.cx, 282, "切り上げて 4 本", 23, "red", True); f.t(b.cx, 326, "141 × 4 ＝ 564 kN ≧ 500 kN", 17.5, "teald", True); F.append(f)


def f12():
    f = Fig("blt12_machigai", 494, "強さの記号・締め方・長さの3つは、発注や現場で取り違えやすい所です。", "上が誤り、下が正しいやり方です。")
    ps = f.panels(["締め方", "記号", "長さ"], ["n", "n", "n"]); ym = 238
    for p in ps: f.line(p.x0 + 10, ym, p.x1 - 10, ym, "line", 1.5); f.cross(p.x0 + 22, 86, 9); f.check(p.x0 + 22, ym + 26)
    p = ps[0]; x = p.cx - 20
    for y, c, s1 in ((112, "red", "手のスパナだけで締める"), (290, "teal", "決めた強さまで締める")):
        f.t(p.cx + 14, y - 26, s1, 16.5, "red" if c == "red" else "teald", True, maxw=p.w - 48); y2 = stack(f, x - 60, x + 60, y + 26, (14, 14)); bolt(f, x, y + 26, y2, 22, "tor", tail=c == "red", gap=2)
    f.rect(x + 20, 172, 96, 11, "#cfd8e0", "navy", 1.8, rx=5); f.t(x + 78, 206, "張力が足りない", 16, "red"); f.t(x + 80, 384, "先端が切れて完了", 16, "teald")
    p = ps[1]; f.t(p.cx + 14, 86, "F10T と F8T を混ぜる", 16.5, "red", True); f.t(p.cx + 14, ym + 26, "1つの継手は、同じ種類で", 16.5, "teald", True)
    for y, lab in ((112, ("F10T", "F8T")), (290, ("F10T", "F10T"))):
        f.rect(p.cx - 104, y, 208, 72, PL, "navy", 2)
        for i, X in enumerate((p.cx - 52, p.cx + 52)): f.circle(X, y + 28, 18, "#dfe6ee", "navy", 1.6); f.poly([(X + 13 * math.cos(math.radians(60 * k + 30)), y + 28 + 13 * math.sin(math.radians(60 * k + 30))) for k in range(6)], BOLT if lab[i] == "F10T" else ZN, "navy", 1.8); f.t(X, y + 59, lab[i], 15.5, "red" if lab[i] == "F8T" else "navy", True)
    f.t(p.cx, 206, "1本ごとの強さがそろわない", 16, "red"); f.t(p.cx, 384, "計算と同じ記号のボルトを使う", 16, "teald")
    p = ps[2]; f.t(p.cx + 14, 86, "板厚の合計で選ぶ", 16.5, "red", True); f.t(p.cx + 14, ym + 26, "決められた長さを足して選ぶ", 16.5, "teald", True); x = p.cx - 34; d = 22
    y = 124; y2 = stack(f, x - 54, x + 54, y, (14, 16, 14)); f.path(f"M {x - 18} {y} Q {x - 18} {y - 14} {x} {y - 14} Q {x + 18} {y - 14} {x + 18} {y} Z", "navy", 1.8, BOLT); f.rect(x - d / 2, y, d, 44, "#dbe3ec", "navy", 1.8); f.t(x + 60, 146, "ねじが出ない", 16, "red", a="l"); f.t(p.cx, 206, "ナットをかけられない", 16, "red")
    y = 304; y2 = stack(f, x - 54, x + 54, y, (14, 16, 14)); bolt(f, x, y, y2, d, "tor", gap=2); f.t(x + 60, y2 + 14, "ねじが出る", 16, "teald", a="l"); f.t(p.cx + 20, 398, "例：M20 の S10T は ＋30 mm", 16, "teald"); F.append(f)


def f13():
    f = Fig("blt13_mondai", 420, "（1）は長さ、（2）は4本で伝えられる力を求めましょう。", "どちらもトルシア形 S10T を使います。足す長さと1本あたりの値は、本文の表から選びます。")
    a, b = f.panels(["（1）締付け長さ 50 mm、M22", "（2）M20 が4本、2面摩擦、短期"], ["n", "n"]); s = 2.5; x = a.cx - 10; y = 134
    y2 = stack(f, x - 84, x + 84, y, (16 * s, 18 * s, 16 * s)); tip = bolt(f, x, y, y2, 22 * s, "tor", gap=3); f.vdim(x - 98, y, y2, "50 mm", side="l", ext=x - 86, size=17); f.vdim(x + 104, y, tip, "長さは？", ext=x + 30, c="red", size=18)
    x = b.cx; y = 128; f.rect(b.x0 + 70, y - 32, x - 4 - b.x0 - 70, 64, STEEL, "navy", 2.2); f.rect(x + 4, y - 32, b.x1 - 70 - x - 4, 64, STEEL, "navy", 2.2); f.rect(x - 128, y - 32, 256, 64, PL, "navy", 2.2); f.line(x, y - 32, x, y + 32, "slate", 1.6, "5 4"); bolts(f, [x + q * k for k in (36, 90) for q in (-1, 1)], [y - 15, y + 15], 8, "tor")
    y = 236; t = 18; f.rect(b.x0 + 70, y - t / 2, x - 4 - b.x0 - 70, t, STEEL, "navy", 2.2); f.rect(x + 4, y - t / 2, b.x1 - 70 - x - 4, t, STEEL, "navy", 2.2); [f.rect(x - 128, y + (t / 2 if q > 0 else -t / 2 - 15), 256, 15, PL, "navy", 2) for q in (-1, 1)]
    for q in (-1, 1):
        for k in (36, 90): bolt(f, x + q * k, y - t / 2 - 15, y + t / 2 + 15, 13, "tor", sw=1.4)
    for yy in (128, 236): f.arrow(b.x0 + 66, yy, b.x0 + 22, yy, "orange", 5); f.arrow(b.x1 - 66, yy, b.x1 - 22, yy, "orange", 5)
    f.t(b.x0 + 40, 104, "？kN", 18, "red", True); f.t(b.x1 - 40, 104, "？kN", 18, "red", True); f.t(x, 304, "上：正面　下：横から　片側に4本ずつ", 16, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
