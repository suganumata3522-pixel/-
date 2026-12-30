# -*- coding: utf-8 -*-
"""図の関数だけを表示: python3 showfig.py <slug> <図の名前の一部> …"""
import sys, re
s = open(f"d/{sys.argv[1]}/figs.py", encoding="utf-8").read()
for nm in sys.argv[2:]:
    i = s.index('"' + nm); a = s.rfind("\ndef ", 0, i); j = s.find("\ndef ", i); j = len(s) if j < 0 else j; print(s[a:j].strip()); print("-----")
