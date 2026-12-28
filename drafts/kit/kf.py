# -*- coding: utf-8 -*-
"""構造設計ナビ 図版キット。サイト掲載図の仕上がり（見出し帯・要約帯・Noto Sans JP）で SVG/PNG を作る。
座標は px（幅 940 固定・y は下向き）。文字の y は「文字の上下中央」。
"""
import os, math, glob, json, html
from PIL import ImageFont
import tex

W = 940
FONTDIR = os.environ.get("KF_FONTDIR") or os.path.expanduser("~/.fonts")   # NotoSansJP_400Regular.ttf と NotoSansJP_700Bold.ttf を置く
NAVY, TEAL, TEALD, ORANGE, RED, PURPLE, BLUE = "#16365a", "#007b72", "#00665c", "#d35f14", "#bf3a22", "#7152a0", "#1f6fae"
INK, SLATE, LINE = "#16365a", "#46607a", "#c8d3de"
HEAD_N, HEAD_T, HEAD_R, STRIP = "#eef3f8", "#e0f1eb", "#fae9e4", "#ecf5f8"
CONC, CONC2, STEEL, WOOD = "#e1e9ee", "#cfdae2", "#d3dce6", "#ecd9b8"
F_Q, F_M, F_N, F_T = "#d9e8f5", "#f8dfd8", "#e6def2", "#d8efe9"
C = dict(navy=NAVY, teal=TEAL, teald=TEALD, orange=ORANGE, red=RED, purple=PURPLE, blue=BLUE, ink=INK, slate=SLATE, line=LINE, white="#ffffff")
CHROME = os.environ.get("KF_CHROME") or (sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome")) or [None])[-1]   # None なら Playwright の標準のものを使う
_fonts = {}


def _font(b):
    if b not in _fonts: _fonts[b] = ImageFont.truetype(os.path.join(FONTDIR, "NotoSansJP_700Bold.ttf" if b else "NotoSansJP_400Regular.ttf"), 200)
    return _fonts[b]


def _segs(s):
    """'M_{max}' '10^2' → [(text, 'n'|'sub'|'sup')]"""
    out, i, buf = [], 0, ""
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] in "_^": buf += s[i + 1]; i += 2; continue
        if ch in "_^" and i + 1 < len(s):
            if buf: out.append((buf, "n")); buf = ""
            if s[i + 1] == "{": j = s.index("}", i); t = s[i + 2:j]; i = j + 1
            else: t = s[i + 1]; i += 2
            out.append((t, "sub" if ch == "_" else "sup")); continue
        buf += ch; i += 1
    if buf: out.append((buf, "n"))
    return out


def tw(s, size, b=False):
    """文字幅(px)。下付き・上付きを含む。"""
    return sum(_font(b).getlength(t) / 200 * (size if k == "n" else size * 0.68) for t, k in _segs(str(s)))


def _e(t): return html.escape(str(t), quote=False)
def _c(c): return C.get(c, c)
def r1(v): return ("%.1f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


class Panel:
    def __init__(self, x0, x1, y0, y1): self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
    @property
    def w(self): return self.x1 - self.x0
    @property
    def h(self): return self.y1 - self.y0
    @property
    def cx(self): return (self.x0 + self.x1) / 2
    @property
    def cy(self): return (self.y0 + self.y1) / 2


class Fig:
    """1枚の図。Fig(name, h, main, sub) … main/sub は下段の要約帯（1文＋補足1文）。"""
    def __init__(self, name, h, main=None, sub=None, tone="t"):
        self.name, self.h, self.o, self.table = name, h, [], False
        self.bottom = h
        if main:
            sh = 78 if sub else 56
            y = h - sh; self.bottom = y - 8
            col = {"t": (STRIP, TEAL), "r": ("#fcefeb", RED), "o": ("#fdf2e9", ORANGE)}[tone]
            self.o.append(f'<rect x="0" y="{y}" width="{W}" height="{sh}" fill="{col[0]}"/><rect x="0" y="{y}" width="6" height="{sh}" fill="{col[1]}"/>')
            self.t(W / 2 + 3, y + (27 if sub else 28), main, 20, "navy", b=True, maxw=W - 50, minsize=16.5)
            if sub: self.t(W / 2 + 3, y + 56, sub, 16.5, "#2f4a64", maxw=W - 50, minsize=14.5)

    # ───────── 基本図形 ─────────
    def raw(self, svg): self.o.append(svg); return self

    def line(self, x1, y1, x2, y2, c="navy", w=2.0, dash=None, cap="butt", op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<line x1="{r1(float(x1))}" y1="{r1(float(y1))}" x2="{r1(float(x2))}" y2="{r1(float(y2))}" stroke="{_c(c)}" stroke-width="{w}" stroke-linecap="{cap}"{d}' + (f' opacity="{op}"' if op != 1 else "") + '/>')

    def rect(self, x, y, w, h, fill="none", c=None, sw=2.0, rx=0, dash=None, op=1):
        self.o.append(f'<rect x="{r1(float(x))}" y="{r1(float(y))}" width="{r1(float(w))}" height="{r1(float(h))}" rx="{rx}" fill="{_c(fill)}"' + (f' stroke="{_c(c)}" stroke-width="{sw}"' if c else "")
                      + (f' stroke-dasharray="{dash}"' if dash else "") + (f' opacity="{op}"' if op != 1 else "") + '/>')

    def circle(self, x, y, r, fill="none", c="navy", sw=2.0, dash=None):
        self.o.append(f'<circle cx="{r1(float(x))}" cy="{r1(float(y))}" r="{r}" fill="{_c(fill)}"' + (f' stroke="{_c(c)}" stroke-width="{sw}"' if c else "") + (f' stroke-dasharray="{dash}"' if dash else "") + '/>')

    def ellipse(self, x, y, rx, ry, fill="none", c="navy", sw=2.0):
        self.o.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{_c(fill)}"' + (f' stroke="{_c(c)}" stroke-width="{sw}"' if c else "") + '/>')

    def poly(self, pts, fill="none", c=None, sw=2.0, closed=True, dash=None, op=1, join="round"):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts); tag = "polygon" if closed else "polyline"
        self.o.append(f'<{tag} points="{p}" fill="{_c(fill)}"' + (f' stroke="{_c(c)}" stroke-width="{sw}" stroke-linejoin="{join}" stroke-linecap="round"' if c else "")
                      + (f' stroke-dasharray="{dash}"' if dash else "") + (f' opacity="{op}"' if op != 1 else "") + '/>')

    def curve(self, pts, c="orange", w=2.6, dash=None): self.poly(pts, "none", c, w, closed=False, dash=dash)
    def path(self, d, c="navy", w=2.0, fill="none", dash=None):
        self.o.append(f'<path d="{d}" fill="{_c(fill)}"' + (f' stroke="{_c(c)}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if c else "") + (f' stroke-dasharray="{dash}"' if dash else "") + '/>')

    # ───────── 文字 ─────────
    def t(self, x, y, s, size=17, c="ink", b=False, a="m", maxw=None, minsize=14, halo=False, rot=0):
        """1行の文字。y は文字の中央。'_{}' '^{}' が使える。maxw を渡すと入る大きさまで自動で縮める。"""
        s = str(s)
        if maxw:
            while tw(s, size, b) > maxw and size > minsize: size -= 0.5
            if tw(s, size, b) > maxw + 1: raise ValueError(f"{self.name}: 文字が長すぎます（{tw(s, size, b):.0f}px > {maxw:.0f}px）: {s}")
        anc = {"m": "middle", "l": "start", "r": "end"}[a]; base = y + 0.37 * size
        spans, last = "", 0
        for tx, k in _segs(s):
            off = {"n": 0, "sub": 0.2, "sup": -0.38}[k] * size
            dy = off - last; last = off
            spans += f'<tspan' + (f' dy="{dy:.2f}"' if abs(dy) > 1e-6 else "") + (f' font-size="{size * 0.68:.1f}"' if k != "n" else "") + f'>{_e(tx)}</tspan>'
        h = ' paint-order="stroke" stroke="#ffffff" stroke-width="6" stroke-linejoin="round" class="h"' if halo else ""
        tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ""
        self.o.append(f'<text x="{x:.1f}" y="{base:.1f}" font-size="{size:g}" font-weight="{700 if b else 400}" fill="{_c(c)}" text-anchor="{anc}" xml:space="preserve"{h}{tr}>{spans}</text>')
        return size

    def lines(self, x, y, ls, size=17, c="ink", b=False, a="m", lh=1.5, maxw=None):
        """複数行。y は1行目の中央。"""
        for i, s in enumerate(ls): self.t(x, y + i * size * lh, s, size, c, b, a, maxw)
        return y + (len(ls) - 1) * size * lh

    def eq(self, x, y, latex, size=21, c="navy", a="m", b=True, bg=None, pad=14):
        """数式（分数・ルート可）。y は分数線の高さ。bg に色を渡すと濃紺などの板に載せる。"""
        nodes = tex.parse(latex)

        def meas(ns, z):
            w = up = dn = 0.0
            for n in ns:
                k = n[0]
                if k == "txt": ww, u, d = tw(n[1].replace("_", "\\_").replace("^", "\\^"), z, b), z * 0.52, z * 0.52
                elif k == "grp": ww, u, d = meas(n[1], z)
                elif k == "frac":
                    a1, a2 = meas(n[1], z * 0.92), meas(n[2], z * 0.92); ww = max(a1[0], a2[0]) + z * 0.4
                    u, d = a1[1] + a1[2] + z * 0.12, a2[1] + a2[2] + z * 0.12
                elif k == "sqrt": q = meas(n[1], z); ww, u, d = q[0] + z * 0.75, q[1] + z * 0.16, q[2]
                else:
                    q = meas([n[1]], z); s1 = meas(n[2], z * 0.66) if n[2] is not None else (0, 0, 0); s2 = meas(n[3], z * 0.66) if n[3] is not None else (0, 0, 0)
                    ww = q[0] + max(s1[0], s2[0]) + z * 0.04; u = max(q[1], (q[1] - z * 0.12 + s2[2]) if n[3] is not None else 0); d = max(q[2], q[2] - z * 0.2 + s1[1] * 0.9 if n[2] is not None else 0)
                w += ww; up = max(up, u); dn = max(dn, d)
            return w, up, dn

        def draw(ns, X, Y, z):
            for n in ns:
                k = n[0]; ww, u, d = meas([n], z)
                if k == "txt": self.t(X, Y, n[1].replace("_", "\\_").replace("^", "\\^"), z, col, b, "l")
                elif k == "grp": draw(n[1], X, Y, z)
                elif k == "frac":
                    a1, a2 = meas(n[1], z * 0.92), meas(n[2], z * 0.92)
                    self.line(X + z * 0.1, Y, X + ww - z * 0.1, Y, col, max(1.6, z * 0.075))
                    draw(n[1], X + (ww - a1[0]) / 2, Y - a1[2] - z * 0.12, z * 0.92); draw(n[2], X + (ww - a2[0]) / 2, Y + a2[1] + z * 0.12, z * 0.92)
                elif k == "sqrt":
                    self.path(f"M {X + z * 0.06:.1f} {Y + z * 0.1:.1f} L {X + z * 0.2:.1f} {Y:.1f} L {X + z * 0.38:.1f} {Y + d:.1f} L {X + z * 0.58:.1f} {Y - u:.1f} L {X + ww:.1f} {Y - u:.1f}", col, max(1.6, z * 0.075)); draw(n[1], X + z * 0.66, Y, z)
                else:
                    q = meas([n[1]], z); draw([n[1]], X, Y, z)
                    if n[2] is not None: draw(n[2], X + q[0] + z * 0.02, Y + q[2] - z * 0.16, z * 0.66)
                    if n[3] is not None: draw(n[3], X + q[0] + z * 0.02, Y - q[1] + z * 0.1, z * 0.66)
                X += ww
        w, u, d = meas(nodes, size); X = {"m": x - w / 2, "l": x, "r": x - w}[a]; col = c
        if bg: self.rect(X - pad, y - u - pad * 0.7, w + 2 * pad, u + d + pad * 1.4, bg); col = "white" if c == "navy" else c
        draw(nodes, X, y, size)
        return dict(x0=X, x1=X + w, y0=y - u, y1=y + d, w=w)

    # ───────── 矢印・寸法 ─────────
    def arrow(self, x1, y1, x2, y2, c="orange", w=4.0, head=13, dash=None, both=False):
        a = math.atan2(y2 - y1, x2 - x1); hw = head * 0.56
        def hd(x, y, a):
            bx, by = x - head * math.cos(a), y - head * math.sin(a)
            self.poly([(x, y), (bx - hw * math.sin(a), by + hw * math.cos(a)), (bx + hw * math.sin(a), by - hw * math.cos(a))], _c(c))
        k = head * 0.8
        self.line(x1 + (k * math.cos(a) if both else 0), y1 + (k * math.sin(a) if both else 0), x2 - k * math.cos(a), y2 - k * math.sin(a), c, w, dash); hd(x2, y2, a)
        if both: hd(x1, y1, a + math.pi)

    def dim(self, x1, x2, y, label, c="slate", size=16, ext=None):
        """水平の寸法線。ext=(y から見て寸法補助線を伸ばす先の y)"""
        if ext is not None:
            for x in (x1, x2): self.line(x, ext, x, y + (5 if y > ext else -5), c, 1.1, op=0.7)
        self.arrow(x1, y, x2, y, c, 1.6, 8, both=True)
        w = tw(label, size, False)
        if w + 34 < abs(x2 - x1): self.rect((x1 + x2) / 2 - w / 2 - 5, y - size * 0.6, w + 10, size * 1.2, "white"); self.t((x1 + x2) / 2, y, label, size, c)
        else: self.t((x1 + x2) / 2, y + size * 0.95, label, size, c)

    def vdim(self, x, y1, y2, label, c="slate", size=16, side="r", ext=None):
        """垂直の寸法線。side: ラベルを置く側 'r'/'l'"""
        if ext is not None:
            for y in (y1, y2): self.line(ext, y, x + (5 if x > ext else -5), y, c, 1.1, op=0.7)
        self.arrow(x, y1, x, y2, c, 1.6, 8, both=True)
        self.t(x + (9 if side == "r" else -9), (y1 + y2) / 2, label, size, c, a="l" if side == "r" else "r")

    def leader(self, x1, y1, x2, y2, c="slate"):
        """引出線（x1,y1=ラベル側, x2,y2=指す点・黒丸つき）"""
        self.line(x1, y1, x2, y2, c, 1.5); self.circle(x2, y2, 3, _c(c), None)

    def moment(self, x, y, r=22, cw=True, label=None, c="orange", w=3.6, span=250, start=None, size=17, lpos=None):
        """回転の矢印。cw=True 時計回り。lpos=(dx,dy) ラベル位置（既定は上）"""
        a0 = start if start is not None else (-215 if cw else 35); a1 = a0 + (span if cw else -span)
        P = lambda a: (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
        hd = 11.0; da = math.degrees(hd * 0.75 / r) * (1 if cw else -1)
        (xa, ya), (xb, yb) = P(a0), P(a1 - da)
        self.path(f"M {xa:.1f} {ya:.1f} A {r} {r} 0 {1 if span - abs(da) > 180 else 0} {1 if cw else 0} {xb:.1f} {yb:.1f}", c, w)
        tx, ty = P(a1); d = math.radians(a1 - da * 0.5) + (math.pi / 2 if cw else -math.pi / 2); hw = hd * 0.62
        bx, by = tx - hd * math.cos(d), ty - hd * math.sin(d)
        self.poly([(tx, ty), (bx - hw * math.sin(d), by + hw * math.cos(d)), (bx + hw * math.sin(d), by - hw * math.cos(d))], _c(c))
        if label: dx, dy = lpos or (0, -r - 16); self.t(x + dx, y + dy, label, size, c, True)

    def cross(self, x, y, s=9, c="red", w=4.5): self.line(x - s, y - s, x + s, y + s, c, w, cap="round"); self.line(x - s, y + s, x + s, y - s, c, w, cap="round")
    def check(self, x, y, r=11, c="teal", w=4): self.circle(x, y, r, "none", c, w)      # 正しい例の「○」

    # ───────── 部材・支点・荷重 ─────────
    def beam(self, x1, x2, y, w=7, c="navy"): self.line(x1, y, x2, y, c, w)
    def mem(self, p, q, w=7, c="navy"): self.line(p[0], p[1], q[0], q[1], c, w, cap="round")
    def node(self, x, y, r=6.5, c="navy"): self.circle(x, y, r, "white", c, 3.2)
    def phinge(self, x, y, r=7.5): self.circle(x, y, r, "red", "white", 2.4)      # 塑性ヒンジ（赤丸）
    def rigid(self, x, y, s=13, c="navy"): self.rect(x - s / 2, y - s / 2, s, s, _c(c))

    def hatch(self, x, y, w, c="navy", n=None, side="b"):
        """地面・壁のハッチ。side: b=下(床) l=左(壁) r=右(壁) t=上(天井)。(x,y) は線の中心、w は線の長さ"""
        n = n or max(4, int(w / 9)); st = w / n
        if side in "bt":
            s = 1 if side == "b" else -1; self.line(x - w / 2, y, x + w / 2, y, c, 2.6)
            for i in range(n): gx = x - w / 2 + st * (i + 0.95); self.line(gx, y + s, gx - 7, y + 8 * s, c, 1.4)
        else:
            s = -1 if side == "l" else 1; self.line(x, y - w / 2, x, y + w / 2, c, 2.6)
            for i in range(n): gy = y - w / 2 + st * (i + 0.15); self.line(x + s, gy, x + 8 * s, gy + 7, c, 1.4)

    def support(self, kind, x, y, side="b", s=1.0, ring=False, c="navy"):
        """支点。(x,y)=支える点。kind: pin / roller / fix。fix は side='l'(左の壁) 'r'(右の壁) 'b'(床)。戻り値=支点の下端 y"""
        if kind == "fix":
            if side == "b": self.hatch(x, y, 54 * s, c); return y + 10
            self.hatch(x, y, 62 * s, c, side=side); return y + 31 * s
        h, b = 20 * s, 13 * s
        self.poly([(x, y), (x - b, y + h), (x + b, y + h)], "white", c, 2.4, join="miter")
        if ring: self.node(x, y, 6)
        if kind == "pin": self.hatch(x, y + h + 1, 42 * s, c); return y + h + 10
        for d in (-6.5, 6.5): self.circle(x + d * s, y + h + 5.2 * s, 4.2 * s, "white", c, 2)
        self.hatch(x, y + h + 11 * s, 42 * s, c); return y + h + 11 * s + 9

    def load(self, x, y, L=48, label=None, c="orange", w=4.6, up=False, gap=5, size=18, lside=None):
        """集中荷重。(x,y)=作用点。up=True で上向き。ラベルは矢の元。lside='l'/'r' で横に置く"""
        s = -1 if not up else 1
        self.arrow(x, y + s * (gap + L), x, y + s * gap, c, w)
        if label:
            if lside: self.t(x + (10 if lside == "r" else -10), y + s * (gap + L * 0.62), label, size, c, True, "l" if lside == "r" else "r")
            else: self.t(x, y + s * (gap + L + size * 0.72), label, size, c, True)

    def hload(self, x, y, L=52, label=None, c="orange", w=4.6, right=True, gap=6, size=18, lpos="tail"):
        """水平力。(x,y)=作用点。右向き(right=True)なら左から押す。lpos: tail / above"""
        s = -1 if right else 1; self.arrow(x + s * (gap + L), y, x + s * gap, y, c, w)
        if label:
            if lpos == "tail": self.t(x + s * (gap + L + 7), y, label, size, c, True, "r" if right else "l")
            else: self.t(x + s * (gap + L / 2), y - size * 0.95, label, size, c, True)

    def udl(self, x1, x2, y, h=34, label=None, c="orange", h2=None, size=18, gap=4, w=2.6, lx=None, fill=True):
        """分布荷重。左端の高さ h・右端の高さ h2（省略で等分布）。y=梁の上面"""
        h2 = h if h2 is None else h2; yb = y - gap; n = max(2, int(round(abs(x2 - x1) / 30))); H = lambda x: h + (h2 - h) * (x - x1) / (x2 - x1)
        if fill: self.poly([(x1, yb), (x1, yb - h), (x2, yb - h2), (x2, yb)], "#fbeee2")
        self.line(x1, yb - h, x2, yb - h2, c, 2.8)
        for i in range(n + 1):
            x = x1 + (x2 - x1) * i / n
            if H(x) > 12: self.arrow(x, yb - H(x), x, yb, c, w, 8.5)
        if label: X = (x1 + x2) / 2 if lx is None else lx; self.t(X, yb - H(X) - size * 0.78, label, size, c, True)

    def react(self, x, y, label=None, L=36, c="teal", down=False, size=17, lside=None, w=4.2):
        """反力（鉛直）。y=支点の下端。上向きは支点へ向かう矢印、down=True は支点から下へ離れる矢印"""
        y0 = y + 5
        if down: self.arrow(x, y0, x, y0 + L, c, w, 12)
        else: self.arrow(x, y0 + L, x, y0, c, w, 12)
        if label:
            if lside: self.t(x + (10 if lside == "r" else -10), y0 + L * 0.6, label, size, c, True, "l" if lside == "r" else "r")
            else: self.t(x, y0 + L + size * 0.78, label, size, c, True)

    # ───────── 断面 ─────────
    def hsec(self, cx, cy, H, B, tw_, tf, fill=STEEL, c="navy", sw=2.2):
        """H形断面（中心指定）"""
        x0, x1, y0, y1 = cx - B / 2, cx + B / 2, cy - H / 2, cy + H / 2; a, b = cx - tw_ / 2, cx + tw_ / 2
        self.poly([(x0, y0), (x1, y0), (x1, y0 + tf), (b, y0 + tf), (b, y1 - tf), (x1, y1 - tf), (x1, y1), (x0, y1), (x0, y1 - tf), (a, y1 - tf), (a, y0 + tf), (x0, y0 + tf)], fill, c, sw, join="miter")

    # ───────── 割り付け ─────────
    def panels(self, heads, tones=None, weights=None, y=0, bottom=None, gap=24, hh=54, size=21, divider=True, x0=0, x1=W):
        """見出し帯つきの区画。tones: 'n'(標準) 't'(緑・答え/良い) 'r'(赤・誤り/悪い)。戻り値 Panel のリスト（y0〜y1 が描ける範囲）"""
        heads = [heads] if isinstance(heads, str) else list(heads); n = len(heads); tones = tones or "n" * n; weights = weights or [1] * n
        bottom = self.bottom if bottom is None else bottom; tot = (x1 - x0) - gap * (n - 1); xs = x0; out = []
        for i, hd in enumerate(heads):
            pw = tot * weights[i] / sum(weights); fl, tc = {"n": (HEAD_N, NAVY), "t": (HEAD_T, TEALD), "r": (HEAD_R, RED), "o": ("#fdefe3", "#b24d0c")}[tones[i]]
            self.rect(xs, y, pw, hh, fl); self.t(xs + pw / 2, y + hh / 2, hd, size, tc, True, maxw=pw - 16, minsize=15.5)
            out.append(Panel(xs, xs + pw, y + hh + 10, bottom))
            if divider and i < n - 1: self.line(xs + pw + gap / 2, y + hh + 16, xs + pw + gap / 2, bottom - 4, "line", 1.6)
            xs += pw + gap
        return out

    def cap(self, p, main, sub=None, c="navy", y=None, size=19):
        """区画の下端に「太字の結論＋補足」を置く。戻り値=文字の上端 y（図はこれより上に描く）"""
        y = y if y is not None else (p.y1 - (44 if sub else 18)); self.t(p.cx, y, main, size, c, True, maxw=p.w - 12, minsize=15.5)
        if sub: self.t(p.cx, y + 29, sub, 16.5, "slate", maxw=p.w - 8, minsize=14)
        return y - size * 0.8

    def steps(self, head, rows, y=0, rh=61, col1=350, c1w=None):
        """番号つき手順の表（文字主体の図。1草案に1枚まで）。rows=[(項目, 説明)]"""
        self.table = True; self.rect(0, y, W, 50, NAVY); self.t(103, y + 25, head[0], 20.5, "white", True, "l"); self.t(col1, y + 25, head[1], 20.5, "white", True, "l"); y += 50
        for i, (k, v) in enumerate(rows):
            self.rect(0, y, col1 - 22, rh, "#ecf6f6" if i % 2 == 0 else "#e6f1f1"); self.rect(col1 - 22, y, W - col1 + 22, rh, "#ffffff" if i % 2 == 0 else "#f6f9fb")
            self.circle(50, y + rh / 2, 18, TEAL, None); self.t(50, y + rh / 2, i + 1, 19, "white", True); self.t(103, y + rh / 2, k, 20, "navy", True, "l", maxw=col1 - 140, minsize=16); self.t(col1, y + rh / 2, v, 18, "#24405b", a="l", maxw=W - col1 - 16, minsize=15); self.line(0, y + rh, W, y + rh, "line", 1); y += rh
        return y

    # ───────── 梁の自動作図（mech.Beam の結果から） ─────────
    def beam_load(self, b, x0, x1, y, react=None, unit="kN", dims=None, w=7, P_len=48, w_h=34, lbl=True, sup_s=1.0, react_L=34, dim_gap=20, react_side=None):
        """梁・支点・荷重（＋反力）を描く。荷重の表示文字は loads の最後の要素（文字列）。
        react: None=描かない / 'num'=数値で / {x: 'R_A'} =文字で。dims=[(xa, xb, 'ラベル')]。戻り値 dict(bottom=下端y, X=変換関数)"""
        X = lambda v: x0 + (x1 - x0) * v / b.L; top = y - w / 2; und = y + w / 2; low = und
        wm = max([abs(v) for ld in b.loads if ld[0] in ("w", "tri") for v in ld[3:5] if isinstance(v, (int, float))] or [1])
        lab = lambda ld: ld[-1] if (lbl and isinstance(ld[-1], str)) else None
        for ld in b.loads:
            if ld[0] == "w": self.udl(X(ld[1]), X(ld[2]), top, w_h * max(0.45, abs(ld[3]) / wm), lab(ld))
            elif ld[0] == "tri": self.udl(X(ld[1]), X(ld[2]), top, w_h * ld[3] / wm, lab(ld), h2=w_h * ld[4] / wm, lx=X(ld[2]) - 24 if ld[4] > ld[3] else X(ld[1]) + 24)
        self.beam(x0, x1, y, w)
        for x, k in b.supports:
            if k == "fix": self.support("fix", X(x), y, side="l" if x < b.L / 2 else "r", s=sup_s); bt = y + 31 * sup_s
            else: bt = self.support(k, X(x), und, s=sup_s)
            low = max(low, bt)
        for h in b.hinges: self.node(X(h), y, 6.5)
        for ld in b.loads:
            if ld[0] == "P": self.load(X(ld[1]), top, P_len, lab(ld)) if ld[2] >= 0 else self.load(X(ld[1]), und, P_len, lab(ld), up=True)
            elif ld[0] == "M": self.moment(X(ld[1]), y, 22, ld[2] < 0, lab(ld))
        if react:
            for x, k in b.supports:
                Ry = b.react[float(x)][1]; Rm = b.react[float(x)][2]; s = react.get(x) if isinstance(react, dict) else f"{abs(Ry):.4g} {unit}"
                sd = (react_side or {}).get(x)
                if k == "fix":
                    yb = y + 31 * sup_s; off = -20 if x < b.L / 2 else 20
                    if abs(Ry) > 1e-6 and s: self.react(X(x) + off * 0, yb, s, react_L, down=Ry < 0, lside=sd); low = max(low, yb + react_L + 24)
                elif s and abs(Ry) > 1e-6: bt = und + 30 * sup_s + (10 if k == "roller" else 0); self.react(X(x), bt, s, react_L, down=Ry < 0, lside=sd); low = max(low, bt + react_L + 24)
        if dims:
            yd = low + dim_gap
            for xa, xb, s in dims: self.dim(X(xa), X(xb), yd, s)
            low = yd + 10
        return dict(bottom=low, X=X)

    def beam_diag(self, b, x0, x1, y, h, kind="M", unit=None, labels="auto", scale=None, signs=True, name=True, fmt="{:.4g}", size=17, w=7, base=True):
        """Q図・M図・N図を計算結果から描く。M は引張側（＋を下）、Q は＋を上。h=最大値の高さ(px)。
        labels: 'auto' / None / [(x, '文字', dx, dy)]（x は m、dx,dy は曲線上の点からの px）。戻り値 dict(scale, X, Y)"""
        X = lambda v: x0 + (x1 - x0) * v / b.L; ys = getattr(b, kind); m = max(max(abs(v) for v in ys), 1e-12); sc = scale if scale else h / m; sg = 1 if kind == "M" else -1
        Y = lambda v: y + sg * v * sc; stroke, fill = {"M": (RED, F_M), "Q": (BLUE, F_Q), "N": (PURPLE, F_N)}[kind]
        for mname, xa, xb in b.segs:
            I = b.res.info[mname]; pts = [(X(xa + a), Y(v)) for a, v in zip(I["x"], I[kind])]
            self.poly([(X(xa), y)] + pts + [(X(xb), y)], fill, None); self.poly([(X(xa), y)] + pts + [(X(xb), y)], "none", stroke, 2.6, closed=False)
        if base: self.line(x0, y, x1, y, "navy", 2.6)
        unit = unit if unit is not None else ("kN・m" if kind == "M" else "kN")
        if name: self.t(x0 - 16, y, {"M": "M図", "Q": "Q図", "N": "N図"}[kind], 18, stroke, True, "r")
        if labels == "auto": labels = self._auto_labels(b, kind, m, unit, fmt)
        for x, s, dx, dy in labels or []:
            v = b.at(kind, x, "l" if dx < 0 else "r"); self.t(X(x) + dx, Y(v) + dy, s, size, stroke, True, a="m" if abs(dx) < 12 else ("l" if dx > 0 else "r"))
        if signs and kind == "Q":
            for sgn in (1, -1):
                best = None; run = []
                for a, v in zip(b.x, ys):
                    if v * sgn > 0.18 * m: run.append((a, v))
                    else:
                        if run and (best is None or run[-1][0] - run[0][0] > best[-1][0] - best[0][0]): best = run
                        run = []
                if run and (best is None or run[-1][0] - run[0][0] > best[-1][0] - best[0][0]): best = run
                if best and X(best[-1][0]) - X(best[0][0]) > 30:
                    # 面積の重心付近（外形線にかからない高さ）
                    A = sum((q[0] - p[0]) * (p[1] + q[1]) / 2 for p, q in zip(best, best[1:])) or 1; cx = sum((q[0] - p[0]) * (p[1] + q[1]) / 2 * (p[0] + q[0]) / 2 for p, q in zip(best, best[1:])) / A
                    v = b.at("Q", cx);
                    if abs(v) * sc > 24: self.t(X(cx), Y(v / 2), "＋" if sgn > 0 else "−", 19, stroke, True)
        return dict(scale=sc, X=X, Y=Y)

    def _auto_labels(self, b, kind, m, unit, fmt):
        out, seen = [], []; tolx = 1e-6 * b.L; u = (" " + unit) if unit else ""
        def add(x, v, dx, dy):
            if abs(v) < 0.02 * m or any(abs(x - a) < 1e-4 * b.L and abs(v - c) < 1e-3 * m for a, c in seen): return
            seen.append((x, v)); out.append((x, fmt.format(abs(v) if kind == "M" else v).replace("-", "−") + u, dx, dy))
        if kind == "M":
            ends = lambda x: x < tolx or x > b.L - tolx
            for v, x in b.peak("M"):
                if abs(v) > 0.02 * m: add(x, v, (14 if x < tolx else -14) if ends(x) else 0, 17 if v > 0 else -17)
            for x, _ in b.supports:
                v = b.at("M", float(x), "r" if x < tolx else "l"); add(float(x), v, (14 if x < tolx else -14) if ends(float(x)) else 0, 17 if v > 0 else -17)
        else:
            pts = sorted({0.0, b.L} | {float(x) for x, _ in b.supports} | {float(l[1]) for l in b.loads if l[0] == "P"}); prev = None
            for x in pts:
                for sd in ("l", "r"):
                    if (x < tolx and sd == "l") or (x > b.L - tolx and sd == "r"): continue
                    v = b.at(kind, x, sd)
                    if prev is not None and abs(v - prev) < 1e-3 * m: continue
                    if sd == "l": dx = -8 if x > b.L - tolx else 0
                    else: dx = 0
                    jump = 0 < x < b.L and abs(b.at(kind, x, "l") - b.at(kind, x, "r")) > 1e-3 * m
                    if jump: dx = -14 if sd == "l" else 14
                    add(x, v, dx, -16 if v > 0 else 16); prev = v
        return out

    def beam_defl(self, b, x0, x1, y, h, c="orange", w=2.8, dash="8 6"):
        """たわみ曲線（計算結果）。h=最大たわみの px"""
        m = max(abs(v) for v in b.v) or 1; X = lambda v: x0 + (x1 - x0) * v / b.L
        self.curve([(X(a), y - v / m * h) for a, v in zip(b.x, b.v)], c, w, dash); return dict(X=X, Y=lambda v: y - v / m * h)

    # ───────── 骨組の自動作図（mech.Frame の結果から） ─────────
    def frame(self, fr, ox, oy, s): return FrameView(self, fr, ox, oy, s)

    # ───────── 出力 ─────────
    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{self.h}" viewBox="0 0 {W} {self.h}" font-family="\'Noto Sans JP\',\'Yu Gothic\',sans-serif">'
                f'<rect class="bg" width="{W}" height="{self.h}" fill="#ffffff"/>' + "".join(self.o) + "</svg>")


class FrameView:
    """骨組の図。ox,oy = 座標(0,0) の px 位置、s = px/m"""
    def __init__(self, fig, fr, ox, oy, s): self.f, self.fr, self.ox, self.oy, self.s = fig, fr, ox, oy, s
    def P(self, x, y): return (self.ox + self.s * x, self.oy - self.s * y)
    def pt(self, node): return self.P(*self.fr.nodes[node])

    def members(self, w=7, c="navy", hinges=True):
        for m in self.fr.members.values(): self.f.mem(self.pt(m["i"]), self.pt(m["j"]), w, c)
        if hinges:
            for n in {m["i"] for m in self.fr.members.values() if m["hi"]} | {m["j"] for m in self.fr.members.values() if m["hj"]}: self.f.node(*self.pt(n))
        return self

    def supports(self, ring=False, s=1.0):
        out = {}
        for n, (a, b, r) in self.fr.sup.items():
            x, y = self.pt(n); kind = "fix" if r else ("pin" if a and b else "roller"); out[n] = self.f.support(kind, x, y + (0 if (r or ring) else 3), ring=ring and not r, s=s)
        return out

    def _geo(self, r, mem):
        I = r.info[mem]; x0, y0 = self.fr.nodes[self.fr.members[mem]["i"]]; return I, x0, y0, I["c"], I["s"]

    def diag(self, r, kind="M", scale=1.0, mems=None, fill=True, w=2.6):
        """scale = px/値。M は引張側に描く（自動）。"""
        stroke, fl = {"M": (RED, F_M), "Q": (BLUE, F_Q), "N": (PURPLE, F_N)}[kind]; sg = 1 if kind == "M" else -1
        for mem in mems or self.fr.members:
            I, x0, y0, c, s = self._geo(r, mem); base = []; tip = []
            for a, v in zip(I["x"], I[kind]):
                X, Y = self.P(x0 + a * c, y0 + a * s); d = sg * v * scale; base.append((X, Y)); tip.append((X + s * d, Y + c * d))
            if fill: self.f.poly([base[0]] + tip + [base[-1]], fl, None)
            self.f.poly([base[0]] + tip + [base[-1]], "none", stroke, w, closed=False)
        return self

    def tip(self, r, mem, x, kind="M", scale=1.0, side="r"):
        """図の線上の点(px)。ラベル位置を決めるのに使う"""
        import mech
        I, x0, y0, c, s = self._geo(r, mem); v = mech.val(r, mem, kind, x, side); X, Y = self.P(x0 + x * c, y0 + x * s); d = (1 if kind == "M" else -1) * v * scale; return (X + s * d, Y + c * d)

    def udl(self, mem, h=32, label=None, size=18):
        """水平な部材の上に等分布荷重を描く"""
        m = self.fr.members[mem]; (x0, y0), (x1, y1) = self.pt(m["i"]), self.pt(m["j"]); self.f.udl(min(x0, x1), max(x0, x1), y0 - 4, h, label, size=size); return self

    def loads(self, labels=None, L=50):
        """節点荷重を自動で描く。labels={節点: '12 kN'}"""
        for n, (fx, fy, m) in self.fr.nload.items():
            x, y = self.pt(n); s = (labels or {}).get(n)
            if abs(fx) > 1e-9: self.f.hload(x, y, L, s, right=fx > 0)
            if abs(fy) > 1e-9: self.f.load(x, y - 3, L, s if abs(fx) < 1e-9 else None, up=fy > 0)
            if abs(m) > 1e-9: self.f.moment(x, y, 22, m < 0, s if abs(fx) + abs(fy) < 1e-9 else None)
        return self

    def reacts(self, r, labels, L=36, dy=34):
        """反力を描く。labels={節点: (水平の文字 or None, 鉛直の文字 or None)}。向きは計算結果から自動"""
        for n, (h, v) in labels.items():
            Rx, Ry, Rm = r.react[n]; x, y = self.pt(n); yb = y + dy
            if v and abs(Ry) > 1e-6: self.f.react(x, yb, v, L, down=Ry < 0)
            if h and abs(Rx) > 1e-6: self.f.hload(x + (-14 if Rx > 0 else 14), y + 10, L, h, "teal", right=Rx > 0, size=17, w=4.2)
        return self

    def defl(self, r, mag, c="orange", w=2.8, dash="8 6"):
        """変形図。mag = 変位の倍率(px/変位)"""
        for mem in self.fr.members:
            I, x0, y0, cc, s = self._geo(r, mem); pts = []
            for a, u, v in zip(I["x"], I["ux"], I["v"]):
                X, Y = self.P(x0 + a * cc, y0 + a * s); gx, gy = u * cc - v * s, u * s + v * cc; pts.append((X + gx * mag, Y - gy * mag))
            self.f.curve(pts, c, w, dash)
        return self


# ───────── 検査つき書き出し ─────────
LINT_JS = r"""
() => {
 const svg=document.querySelector('svg'), out=[]; const vb=svg.viewBox.baseVal, W=vb.width, H=vb.height;
 const inv=svg.getScreenCTM().inverse(); const all=[...svg.querySelectorAll('*')]; const ord=new Map(all.map((e,i)=>[e,i]));
 const R=(e)=>{const r=e.getBoundingClientRect(); const p=(x,y)=>{const q=svg.createSVGPoint(); q.x=x;q.y=y; return q.matrixTransform(inv)}; const a=p(r.left,r.top), b=p(r.right,r.bottom); return {x0:a.x,y0:a.y,x1:b.x,y1:b.y}};
 const texts=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim()).map(t=>{const r=R(t), fs=parseFloat(t.getAttribute('font-size')); const rot=/rotate/.test(t.getAttribute('transform')||''); const h=r.y1-r.y0;
   let b; if(rot) b={x0:r.x0+2,x1:r.x1-2,y0:r.y0+2,y1:r.y1-2}; else { const by=parseFloat(t.getAttribute('y')); b={x0:r.x0+1,x1:r.x1-1,y0:by-0.80*fs,y1:by+0.08*fs}; if(t.querySelector('tspan[font-size]')) b.y1=by+0.2*fs; }
   return {e:t,s:t.textContent,b,fs,halo:t.classList.contains('h'),i:ord.get(t)} });
 for(const t of texts){ if(t.b.x0<3||t.b.x1>W-3||t.b.y0<1||t.b.y1>H-1) out.push(`枠外: 「${t.s}」 x=${t.b.x0.toFixed(0)}〜${t.b.x1.toFixed(0)} y=${t.b.y0.toFixed(0)}〜${t.b.y1.toFixed(0)} (画面 ${W}x${H})`); if(t.fs<12) out.push(`文字が小さい(${t.fs}px): 「${t.s}」`); }
 for(let i=0;i<texts.length;i++) for(let j=i+1;j<texts.length;j++){ const a=texts[i].b,b=texts[j].b; const w=Math.min(a.x1,b.x1)-Math.max(a.x0,b.x0), h=Math.min(a.y1,b.y1)-Math.max(a.y0,b.y0); if(w>1.5&&h>1.5) out.push(`文字どうしが重なる: 「${texts[i].s}」×「${texts[j].s}」`); }
 const geo=all.filter(e=>e instanceof SVGGeometryElement && !e.classList.contains('bg'));
 const G=geo.map(e=>{ const cs=getComputedStyle(e); const st=cs.stroke!=='none'&&parseFloat(cs.strokeWidth)>=1, fl=cs.fill!=='none'; const len=e.getTotalLength(); const n=Math.min(1200,Math.max(8,Math.ceil(len/2))); const pts=[]; const m=inv.multiply(e.getScreenCTM()); for(let k=0;k<=n;k++){ const p=e.getPointAtLength(len*k/n).matrixTransform(m); pts.push([p.x,p.y]); } const r=R(e); return {e,st,fl,pts,sw:st?parseFloat(cs.strokeWidth):0,i:ord.get(e),r,fill:cs.fill,op:parseFloat(cs.opacity||1)} });
 const masks=G.filter(g=>g.e.tagName==='rect'&&g.fl&&g.op>0.95);
 for(const t of texts){ if(t.halo) continue; const b=t.b;
  for(const g of G){ if(!g.st&&!g.fl) continue; const pad=g.sw/2; let c=0; for(const p of g.pts){ if(p[0]>b.x0-pad+1&&p[0]<b.x1+pad-1&&p[1]>b.y0-pad+1&&p[1]<b.y1+pad-1) c++; }
   if(c>=2){ const hid=g.i<t.i&&masks.some(m=>m.i>g.i&&m.i<t.i&&m.r.x0<=b.x0+3&&m.r.x1>=b.x1-3&&m.r.y0<=b.y0+4&&m.r.y1>=b.y1-4); if(!hid) out.push(`線・図形が文字にかかる: 「${t.s}」← <${g.e.tagName}> ${g.st?'線':'塗り'} (${g.r.x0.toFixed(0)},${g.r.y0.toFixed(0)})-(${g.r.x1.toFixed(0)},${g.r.y1.toFixed(0)})`); } } }
 for(const g of G){ const p=g.sw/2; if(g.r.x0+p<-1||g.r.x1-p>W+1||g.r.y0+p<-1||g.r.y1-p>H+1) out.push(`図形が枠外: <${g.e.tagName}> (${g.r.x0.toFixed(0)},${g.r.y0.toFixed(0)})-(${g.r.x1.toFixed(0)},${g.r.y1.toFixed(0)})`); }
 const chars=texts.reduce((a,t)=>a+t.s.length,0);
 return {out:[...new Set(out)], chars, shapes:geo.length, halo:texts.filter(t=>t.halo).length, families:[...new Set(texts.map(t=>document.fonts.check(`700 20px "Noto Sans JP"`,t.s)))]};
}
"""


def render(figs, outdir, scale=2):
    """PNG と SVG を書き出し、文字の重なりなどを検査して一覧表示する。戻り値=問題の数"""
    os.makedirs(outdir, exist_ok=True); bad = 0
    from playwright.sync_api import sync_playwright
    ff = "".join(f"@font-face{{font-family:'Noto Sans JP';font-weight:{w};src:url('file://{FONTDIR}/{n}')}}" for w, n in ((400, "NotoSansJP_400Regular.ttf"), (700, "NotoSansJP_700Bold.ttf")))
    names = [f.name for f in figs]; assert len(set(names)) == len(names), "図の名前が重複しています"
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]); pg = b.new_page(viewport={"width": W, "height": 900}, device_scale_factor=scale)
        for f in figs:
            svg = f.svg(); open(os.path.join(outdir, f.name + ".svg"), "w", encoding="utf-8").write(svg)
            hp = os.path.join(outdir, "." + f.name + ".html"); open(hp, "w", encoding="utf-8").write(f"<!DOCTYPE html><meta charset='utf-8'><style>{ff}*{{margin:0;padding:0}}body{{background:#fff}}svg{{display:block}}</style>{svg}")
            pg.set_viewport_size({"width": W, "height": f.h}); pg.goto("file://" + hp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(60)
            r = pg.evaluate(LINT_JS); pg.locator("svg").screenshot(path=os.path.join(outdir, f.name + ".png")); os.remove(hp)
            msg = list(r["out"])
            if not f.table and r["shapes"] < 12: msg.append(f"図形が少ない({r['shapes']}個)。文字だけの図になっていないか")
            if r["chars"] > (330 if f.table else 260): msg.append(f"図の文字が多い({r['chars']}字)。本文に回せないか")
            if r["halo"] > 4: msg.append(f"白縁の文字が多い({r['halo']}個)。重なりを配置で解消できないか")
            print(("  OK  " if not msg else " ★NG ") + f.name + f"  {W}x{f.h}  図形{r['shapes']} 文字{r['chars']}"); bad += len(msg)
            for m in msg: print("        - " + m)
        b.close()
    print(f"== {len(figs)}点 / 要修正 {bad}件"); return bad
