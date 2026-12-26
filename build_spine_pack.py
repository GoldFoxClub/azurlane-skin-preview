#!/usr/bin/env python3
"""把 AssetStudioModCLI 导出的 Spine 目录打成 .pack.js。

- 自动从 .skel 头部读出 Spine 版本号（3.8.x / 4.3.x 都会写进包，页面按版本选运行时）
- 给图集补 `pma: true`：客户端这批贴图本身是预乘 Alpha，缺了这个字段 Pixi 会二次预乘，眼睑/嘴周会发黑
- 已有 pack 里转好的贴图会复用，重复跑很快

用法:
    pip install pillow
    python build_spine_pack.py --src _work/spine_out --out spines_local daiduo_3 fage_3
"""
import argparse, base64, glob, io, json, os, re

from PIL import Image

VER_RE = re.compile(rb"(\d+\.\d+\.\d+)")


def fix_atlas(atlas):
    out = []
    for line in atlas.splitlines():
        if line.strip().startswith("pma:"):
            continue
        out.append(line)
        s = line.strip()
        if s.endswith(".png") and not line.startswith((" ", "\t")):
            out.append("pma: true")
    return "\n".join(out) + "\n"


def load_old_pages(op):
    """复用已生成 pack 里的贴图，避免重复转码"""
    if not os.path.exists(op):
        return {}
    txt = open(op, encoding="utf-8").read()
    m = re.search(r"window\.SPINE_LOCAL_PACKS\[[^\]]+\]\s*=\s*(\{.*\});\s*$", txt, re.S)
    if not m:
        return {}
    try:
        old = json.loads(m.group(1))
    except Exception:
        return {}
    return {p["key"]: p for p in old.get("pages", [])}


def build(src, out, name, quality):
    root = os.path.join(src, name + "_res")
    # 导出目录结构通常是 <out>/<name>_res/Assets/ArtResource/SpinePainting/<name>/，要递归找
    skels = glob.glob(os.path.join(root, "**", name + ".skel"), recursive=True)
    atlases = glob.glob(os.path.join(root, "**", name + ".atlas"), recursive=True)
    if not skels or not atlases:
        print("MISS", name)
        return
    skel_path, atlas_path = skels[0], atlases[0]
    d = os.path.dirname(skel_path)
    skel = open(skel_path, "rb").read()
    atlas = fix_atlas(open(atlas_path, encoding="utf-8").read())

    vm = VER_RE.search(skel[:80])
    spine_version = vm.group(1).decode() if vm else ""

    od = os.path.join(out, name)
    os.makedirs(od, exist_ok=True)
    op = os.path.join(od, name + ".pack.js")
    cached = load_old_pages(op)

    pages, missing, reused = [], [], 0
    for line in atlas.splitlines():
        s = line.strip()
        if s.endswith(".png") and not line.startswith((" ", "\t")):
            if s in cached:
                pages.append(cached[s])
                reused += 1
                continue
            p = os.path.join(d, s)
            if not os.path.exists(p):
                cand = glob.glob(os.path.join(root, "**", s), recursive=True)
                if cand:
                    p = cand[0]
                else:
                    missing.append(s)
                    continue
            im = Image.open(p).convert("RGBA")
            buf = io.BytesIO()
            im.save(buf, "WEBP", quality=quality, method=6, exact=True)
            pages.append({"key": s, "mime": "image/webp",
                          "data": base64.b64encode(buf.getvalue()).decode("ascii"),
                          "bytes": len(buf.getvalue())})

    pack = {"name": name, "version": spine_version, "spineVersion": spine_version,
            "skel": base64.b64encode(skel).decode("ascii"),
            "skelBytes": len(skel), "atlas": atlas, "pages": pages}
    with open(op, "w", encoding="utf-8") as f:
        f.write("window.SPINE_LOCAL_PACKS = window.SPINE_LOCAL_PACKS || {};\n"
                "window.SPINE_LOCAL_PACKS[" + json.dumps(name) + "] = " +
                json.dumps(pack, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("%-17s spine=%s pages=%d reused=%d missing=%s pack=%d"
          % (name, spine_version, len(pages), reused, missing, os.path.getsize(op)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="AssetStudioModCLI 输出目录（含 <name>_res/...）")
    ap.add_argument("--out", required=True, help="输出目录，通常是项目的 spines_local")
    ap.add_argument("--quality", type=int, default=92, help="贴图 WebP 质量（默认 92）")
    ap.add_argument("names", nargs="+")
    a = ap.parse_args()
    for n in a.names:
        build(a.src, a.out, n, a.quality)


if __name__ == "__main__":
    main()
