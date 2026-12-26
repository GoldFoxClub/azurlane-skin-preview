#!/usr/bin/env python3
"""把 AssetStudioModCLI 导出的 Live2D 目录打成一个浏览器可直接加载的 .pack.js。

用法:
    pip install pillow
    python build_l2d_pack.py --src _work/live2d_out --out models_local kongxiang_2 nuomandi_2
"""
import argparse, base64, gzip, io, json, os, glob

from PIL import Image


def build(src, out, name, quality):
    cands = glob.glob(os.path.join(src, name, "**", name + ".model3.json"), recursive=True)
    if not cands:
        print("MISS", name)
        return
    mp = cands[0]
    d = os.path.dirname(mp)
    m3 = json.load(open(mp, encoding="utf-8"))
    fr = m3["FileReferences"]

    moc = open(os.path.join(d, fr["Moc"]), "rb").read()

    textures, tex_names = [], []
    for rel in fr["Textures"]:
        p = os.path.join(d, rel.replace("/", os.sep))
        im = Image.open(p).convert("RGBA")
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=quality, method=6, exact=True)
        textures.append(base64.b64encode(buf.getvalue()).decode("ascii"))
        tex_names.append(os.path.basename(rel))
        print("   tex", tex_names[-1], im.size, "->", len(buf.getvalue()))

    motions, order = {}, []
    for group, items in fr["Motions"].items():
        rel = items[0]["File"]
        motions[group] = json.load(open(os.path.join(d, rel.replace("/", os.sep)), encoding="utf-8"))
        order.append(group)
    raw = json.dumps(motions, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    gz = gzip.compress(raw, compresslevel=9, mtime=0)

    physics = None
    if fr.get("Physics"):
        physics = json.load(open(os.path.join(d, fr["Physics"]), encoding="utf-8"))
    cdi = None
    if fr.get("DisplayInfo"):
        cdi = json.load(open(os.path.join(d, fr["DisplayInfo"]), encoding="utf-8"))

    pack = {
        "name": name,
        "moc3": base64.b64encode(moc).decode("ascii"),
        "textures": textures,
        "motionsGz": base64.b64encode(gz).decode("ascii"),
        "physics": physics,
        "cdi": cdi,
        "groups": m3.get("Groups", []),
        "motionOrder": order,
        "textureNames": tex_names,
    }
    od = os.path.join(out, name)
    os.makedirs(od, exist_ok=True)
    op = os.path.join(od, name + ".pack.js")
    js = ("window.L2D_LOCAL_PACKS=window.L2D_LOCAL_PACKS||{};\n"
          "window.L2D_LOCAL_PACKS[" + json.dumps(name) + "]=" +
          json.dumps(pack, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with open(op, "w", encoding="utf-8") as f:
        f.write(js)
    print(name, "moc", len(moc), "texs", len(textures), "motions", len(order),
          "pack", os.path.getsize(op))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="AssetStudioModCLI 输出目录（含 <name>/.../<name>.model3.json）")
    ap.add_argument("--out", required=True, help="输出目录，通常是项目的 models_local")
    ap.add_argument("--quality", type=int, default=95, help="贴图 WebP 质量（默认 95）")
    ap.add_argument("names", nargs="+")
    a = ap.parse_args()
    for n in a.names:
        build(a.src, a.out, n, a.quality)


if __name__ == "__main__":
    main()
