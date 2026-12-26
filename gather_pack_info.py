# -*- coding: utf-8 -*-
"""统计 spines_local / models_local 里各个 pack.js 的体积与内部结构，供文档表格使用。"""
import json, os, re

P = r"C:\Users\Administrator\Doubao\chats\2026-11-22\new-chat-1\碧蓝航线L2D预览"

def read_pack(path):
    txt = open(path, "r", encoding="utf-8").read()
    m = list(re.finditer(r'\]\s*=\s*\{', txt))
    start = m[-1].end() - 1 if m else txt.find("{")
    j = txt.rfind("}")
    return json.loads(txt[start:j + 1])

print("=== SPINE ===")
sp_root = os.path.join(P, "spines_local")
for name in sorted(os.listdir(sp_root)):
    d = os.path.join(sp_root, name)
    if not os.path.isdir(d):
        continue
    p = os.path.join(d, name + ".pack.js")
    if not os.path.exists(p):
        continue
    pk = read_pack(p)
    pix = sum(x.get("bytes", 0) for x in pk.get("pages", []))
    print(json.dumps({
        "name": name, "ver": pk.get("spineVersion"),
        "skel": pk.get("skelBytes"), "pages": len(pk.get("pages", [])),
        "pixbytes": pix, "pack": os.path.getsize(p),
    }, ensure_ascii=False))

print("=== L2D ===")
lp = os.path.join(P, "models_local")
for name in sorted(os.listdir(lp)):
    d = os.path.join(lp, name)
    if not os.path.isdir(d):
        continue
    p = os.path.join(d, name + ".pack.js")
    if not os.path.exists(p):
        continue
    pk = read_pack(p)
    print(json.dumps({
        "name": name, "tex": len(pk.get("textures", [])),
        "motions": len(pk.get("motionOrder", []) or []),
        "pack": os.path.getsize(p),
    }, ensure_ascii=False))
