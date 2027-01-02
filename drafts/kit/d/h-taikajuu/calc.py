# -*- coding: utf-8 -*-
"""H鋼の耐荷重 — 早見表の計算（図・本文・照合で共通に使う）。断面の性能は、角の丸みを除き、寸法だけから計算する"""
import math
E, FB, FS, G, LIM = 205000.0, 156.0, 90.0, 9.80665, 300        # N/mm²、m/s²、たわみは長さの 1/300
SEC = [(100, 100, 6, 8), (125, 125, 6.5, 9), (150, 150, 7, 10), (200, 100, 5.5, 8), (200, 200, 8, 12), (250, 125, 6, 9), (300, 150, 6.5, 9), (400, 200, 8, 13)]
SPAN = (2, 3, 4, 5, 6, 8)
name = lambda s: "H-" + "×".join(f"{v:g}" for v in s)


def sec(H, B, tw, tf):
    """I, Z, ウェブの断面積, 自重 kN/m（丸みの分を多めに入れた値）, 弱軸の I, 弱軸の Z"""
    I = (B * H ** 3 - (B - tw) * (H - 2 * tf) ** 3) / 12; Iy = (2 * tf * B ** 3 + (H - 2 * tf) * tw ** 3) / 12
    A = 2 * B * tf + (H - 2 * tf) * tw + (4 - math.pi) * 13 ** 2
    return I, I / (H / 2), (H - 2 * tf) * tw, A * 7.85e-6 * G, Iy, Iy / (B / 2)


def udl(s, L, weak=False):
    """全体にのせるとき（kN/m）。曲げ・せん断・たわみの上限と、自重を引いた値"""
    I, Z, Aw, g, Iy, Zy = sec(*s); I, Z = (Iy, Zy) if weak else (I, Z); M, Q = FB * Z / 1e6, FS * Aw / 1e3
    w = (8 * M / L ** 2, 2 * Q / L, 384 * E * I / (5 * (L * 1000) ** 3 * LIM)); return w, min(w) - g


def mid(s, L):
    """真ん中に1点でのせるとき（kN）"""
    I, Z, Aw, g, *_ = sec(*s); M, Q = FB * Z / 1e6, FS * Aw / 1e3; l = L * 1000; d0 = 5 * g * l ** 4 / (384 * E * I)
    p = (4 * (M - g * L * L / 8) / L, 2 * (Q - g * L / 2), (l / LIM - d0) * 48 * E * I / l ** 3 / 1000); return p, min(p)


def dn(v):
    """安全側に切り捨てる（100以上は整数、100未満は小数1けた）"""
    return f"{math.floor(v + 1e-9)}" if v >= 100 else f"{math.floor(v * 10 + 1e-9) / 10:.1f}"
