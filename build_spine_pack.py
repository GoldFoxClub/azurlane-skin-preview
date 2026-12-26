"""重打 2026-12 这批 Spine 4.3 包：
- 逐页检测图集是直通 Alpha 还是预乘 Alpha（采样半透明像素，看 RGB 是否超过 A）
- 直通的先真正预乘一次（RGB *= A/255），再存 WebP；atlas 统一写 pma: true
- 不复用旧 pack 里的贴图缓存（旧的按直通存过，必须重编码）
"""
import base64, glob, io, json, os, re

import numpy as np
from PIL import Image

SRC = r"C:\Users\Administrator\Doubao\chats\2026-11-22\new-chat-2\_work\spine_out2"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-11-22\new-chat-1\碧蓝航线L2D预览\spines_local"

NAMES = ["daiduo_3", "daofeng_8", "yuekechengii_5", "kongxiang_3", "shengnvzhende_4",
         "qiaozhilaige_2", "fage_3", "dengken_2", "gaoliang_2", "aersasi_5", "baofengyu_2"]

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


def alpha_kind(im, step=3, limit=400000):
    """返回 (类型, 超标比例)。超标 = 半透明像素里 max(R,G,B) > A+8 的占比。"""
    a = np.asarray(im.getchannel("A"), dtype=np.uint8)[::step, ::step]
    rgb = np.asarray(im.convert("RGB"), dtype=np.uint8)[::step, ::step]
    semi = (a > 0) & (a < 255)
    n = int(semi.sum())
    if n < 50:
        return "unknown", 0.0
    over = (rgb.max(axis=2).astype(np.int16) - a.astype(np.int16) > 8) & semi
    ratio = float(over.sum()) / n
    # 预乘数据在数学上不可能出现 RGB 明显大于 A；只要有一成以上像素超标就是直通
    return ("straight" if ratio > 0.10 else "premultiplied"), ratio


def premultiply(im):
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32)
    a = arr[:, :, 3:4] / 255.0
    arr[:, :, :3] = np.clip(arr[:, :, :3] * a, 0, 255)
    return Image.fromarray(arr.round().astype(np.uint8), "RGBA")


for name in NAMES:
    root = os.path.join(SRC, name + "_res")
    skels = glob.glob(os.path.join(root, "**", name + ".skel"), recursive=True)
    atlases = glob.glob(os.path.join(root, "**", name + ".atlas"), recursive=True)
    if not skels or not atlases:
        print("MISS", name)
        continue
    skel_path, atlas_path = skels[0], atlases[0]
    d = os.path.dirname(skel_path)
    skel = open(skel_path, "rb").read()
    atlas = fix_atlas(open(atlas_path, encoding="utf-8").read())

    vm = VER_RE.search(skel[:80])
    spine_version = vm.group(1).decode() if vm else ""

    od = os.path.join(OUT, name)
    os.makedirs(od, exist_ok=True)
    op = os.path.join(od, name + ".pack.js")

    pages, notes = [], []
    for line in atlas.splitlines():
        s = line.strip()
        if not (s.endswith(".png") and not line.startswith((" ", "\t"))):
            continue
        p = os.path.join(d, s)
        if not os.path.exists(p):
            cand = glob.glob(os.path.join(root, "**", s), recursive=True)
            if not cand:
                notes.append(s + ":缺失")
                continue
            p = cand[0]
        im = Image.open(p).convert("RGBA")
        kind, ratio = alpha_kind(im)
        if kind == "straight":
            im = premultiply(im)
            _, after = alpha_kind(im)
            notes.append("%s:直通(%.0f%%)->已预乘(残留%.1f%%)" % (s, ratio * 100, after * 100))
        else:
            notes.append("%s:%s(%.0f%%)->原样" % (s, kind, ratio * 100))
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=92, method=6, exact=True)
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
    print("%-16s spine=%s pages=%d %s pack=%.1fMB"
          % (name, spine_version, len(pages), " | ".join(notes), os.path.getsize(op) / 1048576))
