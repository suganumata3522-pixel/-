# -*- coding: utf-8 -*-
"""ごく小さな LaTeX 風の数式パーサ。図(SVG)と Word(OMML) の両方で同じ式を使う。
使える記法: \\frac{}{}  \\sqrt{}  _{}  ^{}  ギリシャ文字(\\sigma など)  \\times \\cdot \\pm \\le \\ge \\ne \\approx \\to \\Rightarrow \\int \\sum \\Sigma \\quad \\, \\left( \\right)
日本語・単位はそのまま書ける。"""
SYM = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε", "theta": "θ", "lambda": "λ", "mu": "μ", "nu": "ν",
       "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ", "varphi": "φ", "omega": "ω", "kappa": "κ", "eta": "η", "xi": "ξ", "Delta": "Δ", "Sigma": "Σ", "Omega": "Ω", "Phi": "Φ",
       "times": "×", "cdot": "・", "pm": "±", "mp": "∓", "le": "≦", "leq": "≦", "ge": "≧", "geq": "≧", "ne": "≠", "neq": "≠", "approx": "≒", "fallingdotseq": "≒", "to": "→",
       "rightarrow": "→", "Rightarrow": "⇒", "int": "∫", "sum": "Σ", "infty": "∞", "quad": "　", "qquad": "　　", ",": " ", ";": " ", "!": "", " ": " ", "propto": "∝", "div": "÷", "circ": "°",
       "partial": "∂", "therefore": "∴", "max": "max", "min": "min", "sin": "sin", "cos": "cos", "tan": "tan", "ldots": "…", "cdots": "…", "%": "%", "{": "{", "}": "}", "_": "_"}


def parse(s):
    """→ [(kind, ...)] のリスト。kind: txt / frac / sqrt / scr(base, sub, sup)"""
    pos = 0

    def group():
        nonlocal pos
        while pos < len(s) and s[pos] == " ": pos += 1
        if pos >= len(s): return []
        if s[pos] == "{":
            pos += 1; r = seq("}"); pos += 1; return r
        if s[pos] == "\\": return [command()]
        ch = s[pos]; pos += 1; return [("txt", ch)]

    def command():
        nonlocal pos
        pos += 1; j = pos
        while j < len(s) and s[j].isascii() and s[j].isalpha(): j += 1
        if j == pos: j = pos + 1
        name = s[pos:j]; pos = j
        if name in ("frac", "dfrac", "tfrac"): a = group(); b = group(); return ("frac", a, b)
        if name == "sqrt": return ("sqrt", group())
        if name in ("text", "mathrm", "mathbf", "rm"): return ("grp", group())
        if name in ("left", "right"):
            ch = s[pos] if pos < len(s) else ""; pos += 1; return ("txt", "" if ch == "." else ch)
        if name in SYM: return ("txt", SYM[name])
        raise ValueError("未対応の命令 \\%s : %s" % (name, s))

    def seq(end=None):
        nonlocal pos
        out = []
        while pos < len(s) and s[pos] != end:
            c = s[pos]
            if c == "\\": out.append(command())
            elif c == "{": pos += 1; g = seq("}"); pos += 1; out.append(("grp", g))
            elif c in "_^":
                pos += 1; g = group(); base = out.pop() if out else ("txt", "")
                if base[0] == "txt" and len(base[1]) > 1: out.append(("txt", base[1][:-1])); base = ("txt", base[1][-1])
                if base[0] == "scr" and base[2 if c == "_" else 3] is None:
                    b = list(base); b[2 if c == "_" else 3] = g; out.append(tuple(b))
                else: out.append(("scr", base, g, None) if c == "_" else ("scr", base, None, g))
            else:
                pos += 1; c = "−" if c == "-" else c
                if out and out[-1][0] == "txt": out[-1] = ("txt", out[-1][1] + c)
                else: out.append(("txt", c))
        return out
    r = seq()
    return r


# ---------------- OMML（Word の数式） ----------------
def _esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def omml(nodes):
    o = ""
    for n in nodes:
        k = n[0]
        if k == "txt":
            if n[1] == "": continue
            buf, mode = "", None
            def flush(buf, mode):
                if not buf: return ""
                pr = "<m:rPr><m:nor/></m:rPr>" if mode else ""
                fonts = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" w:eastAsia="游ゴシック"/></w:rPr>'
                return '<m:r>%s%s<m:t xml:space="preserve">%s</m:t></m:r>' % (pr, fonts, _esc(buf))
            for ch in n[1]:
                m = ord(ch) > 0x2E7F or ch in "・　（）［］「」％"
                if mode is not None and m != mode: o += flush(buf, mode); buf = ""
                buf += ch; mode = m
            o += flush(buf, mode)
        elif k == "grp": o += omml(n[1])
        elif k == "frac": o += "<m:f><m:num>%s</m:num><m:den>%s</m:den></m:f>" % (omml(n[1]), omml(n[2]))
        elif k == "sqrt": o += '<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>%s</m:e></m:rad>' % omml(n[1])
        elif k == "scr":
            b, sub, sup = omml([n[1]]), n[2], n[3]
            if sub is not None and sup is not None: o += "<m:sSubSup><m:e>%s</m:e><m:sub>%s</m:sub><m:sup>%s</m:sup></m:sSubSup>" % (b, omml(sub), omml(sup))
            elif sub is not None: o += "<m:sSub><m:e>%s</m:e><m:sub>%s</m:sub></m:sSub>" % (b, omml(sub))
            else: o += "<m:sSup><m:e>%s</m:e><m:sup>%s</m:sup></m:sSup>" % (b, omml(sup))
    return o


def plain(nodes):
    o = ""
    for n in nodes:
        k = n[0]
        if k == "txt": o += n[1]
        elif k == "grp": o += plain(n[1])
        elif k == "frac": o += "(" + plain(n[1]) + ")/(" + plain(n[2]) + ")"
        elif k == "sqrt": o += "√(" + plain(n[1]) + ")"
        elif k == "scr": o += plain([n[1]]) + ("_" + plain(n[2]) if n[2] is not None else "") + ("^" + plain(n[3]) if n[3] is not None else "")
    return o


if __name__ == "__main__":
    for t in [r"M_{max}=\frac{wL^2}{8}", r"\delta=\frac{5wL^4}{384EI}", r"\sigma_1=\frac{\sigma_x+\sigma_y}{2}+\sqrt{\left(\frac{\sigma_x-\sigma_y}{2}\right)^2+\tau^2}", r"R_A=20\,kN（上向き）"]:
        print(plain(parse(t)))
