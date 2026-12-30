# -*- coding: utf-8 -*-
"""把 poses_js.txt（dance_data.py 生成的单一数据源）注入 web.h 的 POSES_BEGIN/END 块。"""
import os
ROOT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(ROOT, "Dance", "web.h")
JS = os.path.join(ROOT, "poses_js.txt")
A, B = "/*POSES_BEGIN*/", "/*POSES_END*/"
s = open(WEB, encoding="utf-8").read()
assert A in s and B in s
body = open(JS, encoding="utf-8").read().strip()
s = s[:s.index(A) + len(A)] + "\n" + body + "\n" + s[s.index(B):]
open(WEB, "w", encoding="utf-8", newline="\n").write(s)
print("injected", len(body), "bytes ->", WEB)
