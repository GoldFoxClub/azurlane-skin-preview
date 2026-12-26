# 碧蓝航线 皮肤预览 / AzurLane Skin Preview

[![Language](https://img.shields.io/badge/language-HTML%20%7C%20Python%20%7C%20PowerShell-2b7489)](index.html) [![Spine](https://img.shields.io/badge/Spine-3.8%20%7C%204.3-blueviolet)](#动态立绘spine按版本分流) [![License](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

一个**纯本地、单页**的碧蓝航线皮肤预览器：双击 `index.html` 就能看 **Live2D** 和**动态立绘（Spine）**，不用装引擎、不用连游戏。支持搜索、动作/参数/部件面板、PNG 导出、打包 ZIP 交给 [l2d.su](https://l2d.su)。

A single-file, offline viewer for Azur Lane skins: **Live2D** and **Spine dynamic paintings**, no engine install, no game client needed. Search, motions/parameters/parts panels, PNG export, and ZIP export for l2d.su.

> 本仓库**只包含代码、工具和清单**，不包含任何游戏美术资源（`.moc3`、贴图、`.skel`、资源包、Spine 运行时）。原因见 [版权与资源政策](#版权与资源政策--assets-policy)。
> This repo contains **code, tools and manifests only** — no game art assets and no third-party runtimes. See the assets policy below.

---

## 中文

### 这是什么

- `index.html`：整个预览器。模型清单、中文皮肤名、上线日期、全部交互逻辑都内嵌在这一个文件里，离线可用。
- 数据来源两条：GitHub 社区库（在线按需取文件）+ 本地解包（国服客户端，打成 `.pack.js` 后 `file://` 也能加载）。
- 本次整理的版本收录 **293 个模型**：271 个社区库模型 + 8 个本地 Live2D + 14 个本地动态立绘，最新一批到 2026-12-24 的国服新皮。

### 做了什么

1. **统一的皮肤浏览界面**：中文名 / 拼音 / 英文搜索，按上线日期排序，左侧清单直接点开切换；换模型会彻底销毁上一个（网格、贴图、moc3/图集内存都释放），不会越点越卡。
2. **Live2D 播放**：PixiJS 6.5 + `pixi-live2d-display` 0.4，Cubism Core 5.1（CDN 不可达时回退 4.2，兼容 moc3 v5）。动作 / 参数 / 部件三个面板，参数有中文名和单参数复位，部件可逐项显隐。
3. **动态立绘（Spine）按版本分流**：
   - Spine **3.8**（2026-11 之前的皮）用 `pixi-spine-3.8`，接在同一个 PIXI 画布上。
   - Spine **4.3.23**（2026-12 起的皮）用官方 `spine-webgl@4.3.17` 渲染到离屏 WebGL canvas，再把 canvas 当作 PIXI 纹理挂回舞台——缩放、拖动、居中、动作面板全部复用原逻辑，**30 fps 稳定**。
4. **本地解包管线**（仓库根目录的脚本）：`adb pull` 拉 UnityFS → `AssetStudioModCLI` 导出 → Python 打 `.pack.js`（贴图转 WebP、动作 gzip、moc3/skel base64）→ 在 `index.html` 的 `LOCAL_MODELS` / `SPINE_MODELS` 里登记。
5. **导出**：按屏幕口径导出 PNG（1K/2K/4K，文件名带中文舰船名-皮肤名）；Live2D 还能把当前模型整包打成 ZIP，拖进 l2d.su 用它的面板继续调。
6. **踩过的坑都写进代码注释**：Spine 贴图预乘 Alpha 二次乘导致发黑、4.3 的 `TextureAtlas`/`getBounds` API 变更、内嵌浏览器 `requestAnimationFrame` 被节流等。

### 快速开始

```powershell
git clone https://github.com/GoldFoxClub/azurlane-skin-preview.git
cd azurlane-skin-preview

# 1) 取两个 Spine 运行时（仓库不附带：pixi-spine 3.8 + spine-webgl 4.3）
pwsh -File fetch-runtimes.ps1

# 2) 打开
start index.html        # 或直接双击
```

首次打开会自动向 GitHub 拉一次社区库文件树（匿名 API 限额 60 次/小时），左侧清单即可点开在线模型。**本地解包模型需要你自己生成**（见下节），否则列表里带「本地」标记的那些会加载失败。

### 自己复现本地解包

前置：一台装了国服碧蓝航线的模拟器（作者用的是雷电 14，`adb` 在 `F:\leidian\LDPlayer14\adb.exe`）、[AssetStudioModCLI](https://github.com/aelurum/AssetStudioMod)，以及 Python 3 + `pillow`。

```powershell
# Live2D：AssetBundles/live2d/<名字>
pwsh -File export_l2d_batch.ps1 -Names kongxiang_2,nuomandi_2 `
    -Adb "F:\leidian\LDPlayer14\adb.exe" -AssetStudioCli "C:\tools\AssetStudioModCLI.exe"
python build_l2d_pack.py --src _work/live2d_out --out models_local kongxiang_2 nuomandi_2

# 动态立绘：AssetBundles/spinepainting/<名字>_res（主包 <名字> 是骨架配置，也要一起拉）
pwsh -File export_spine_batch.ps1 -Names daiduo_3,fage_3 `
    -Adb "F:\leidian\LDPlayer14\adb.exe" -AssetStudioCli "C:\tools\AssetStudioModCLI.exe"
python build_spine_pack.py --src _work/spine_out --out spines_local daiduo_3 fage_3
```

然后在 `index.html` 里补三处：`NAMES`（中文名）、`RELEASE`（上线日期）、`LOCAL_MODELS` 或 `SPINE_MODELS`（模型名）。页面是按需 `<script>` 加载 `models_local/<名字>/<名字>.pack.js` 的，路径和文件名必须一致。

**"哪些是新皮"别用文件修改时间判断**：客户端批量重下会把 `spinepainting/` 的时间戳刷成同一刻。可靠做法是查 [Pelom777/AzurLaneData](https://github.com/Pelom777/AzurLaneData) 的 `public/data/new-latest.json` 提交历史，逐版本取每批新增皮肤名单，再回客户端核对资源是否存在。

### 可能遇到的问题

| 问题 | 说明 |
|---|---|
| 页面空白、模型不显示 | 内嵌浏览器/后台标签会暂停 `requestAnimationFrame`。页面已加"ticker 停摆 800ms 用定时器兜底重绘"，4.3 动态立绘直接改用 `setInterval` 驱动，但极端情况下仍建议用前台标签。 |
| 社区库没有新皮 | 上游 `bungaku-moe/AzurLaneLive2D` 最后一次提交是 2026-11-11，作者在 issue 里说明大版本更新后恢复模型很慢（单模型 2 小时+），issue #4 里统计还有 19 个 L2D 皮肤待补。**不是同步坏了，是上游没有。** 要新皮只能自己解包。 |
| `mojiaduoer_4` 只有一层纯色 | 该模型 1543 个绘制层，`pixi-live2d-display` 0.4 的遮罩/合批处理不了，属渲染器限制，不是缺文件。 |
| Spine 4.3 画面碎/黑边 | 4.3 的 `TextureAtlas` 不再接 textureLoader、`drawImages` 只画 Region 漏 Mesh、Canvas2D 三角渲染只有约 1 fps——这几条死路都试过，必须走 `spine-webgl`。 |
| 脸/眼睑发黑 | 客户端 Spine 贴图本身是预乘 Alpha，图集必须补 `pma: true`，页面创建 BaseTexture 时也强制 `alphaMode=PMA`；`SPINE_STRAIGHT_ALPHA` 用于个例反例。 |
| 打开页面就报 `PIXI.spine` / `spine is not defined` | 没跑 `fetch-runtimes.ps1`，两个本地运行时缺失；动态立绘会加载失败，Live2D 不受影响。 |
| `file://` 下取不到在线模型 | 浏览器禁止 `file://` 页面 fetch 本地文件，远程模型走网络没问题；本地模型走 `.pack.js` 注入全局变量，所以能离线。若你把页面放到子目录，注意脚本路径。 |
| 资源包很大 | 单个 Live2D 包 16–35 MB，Spine 包 2.5–13 MB（贴图 WebP + base64 膨胀约 33%）。仓库不收录，自己生成时注意磁盘。 |
| 少数皮肤客户端里没有 | `shengluyisi_g`（改造皮，无立绘）、`kasaer_2`、`qishibaoluo_2` 在客户端找不到对应资源，未收录。 |
| 导出 PNG 与原画有差异 | 贴图在打包时转过 WebP（Live2D q95 / Spine q92），导出是重采样结果，不是原始 PNG。 |

### 版权与资源政策 / Assets policy

- 本仓库**不含**任何游戏美术资源，也不含第三方运行时（`pixi-spine-3.8.umd.js`、`spine-webgl-4.3.min.js` 由 `fetch-runtimes.ps1` 从 npm/CDN 现取，PixiJS、Cubism Core、pixi-live2d-display 走 CDN）。
- 模型版权属于游戏权利方。本项目仅供个人本地欣赏，**不要商用、不要二次分发**，也不要把解包资源再传到公开仓库。
- 社区库本身也没有授予商用/再分发许可，只是提供便于研究的文件组织方式。

### 致谢

[bungaku-moe/AzurLaneLive2D](https://github.com/bungaku-moe/AzurLaneLive2D)（主库）、[Eikanya/Live2d-model](https://github.com/Eikanya/Live2d-model)（备库）、[Pelom777/AzurLaneData](https://github.com/Pelom777/AzurLaneData) 与 [AzurLaneTools/AzurLaneData](https://github.com/AzurLaneTools/AzurLaneData)（皮肤名/舰船名/上线日期）、[JforPlay/data_for_toy](https://github.com/JforPlay/data_for_toy)（背景）、[aelurum/AssetStudioMod](https://github.com/aelurum/AssetStudioMod)（解包）、PixiJS / Live2D Cubism / Esoteric Software Spine（运行时）。

---

## English

### What this is

- `index.html` — the whole viewer. Model list, Chinese skin names, release dates and all interaction logic are embedded, so it works offline.
- Two data paths: a community GitHub repo (files fetched on demand) and local unpacking (CN client bundles, packed into `.pack.js` so `file://` can load them).
- This snapshot knows **293 models**: 271 from the community repo, 8 local Live2D, 14 local Spine rigs — including CN skins up to 2026-12-24.

### What was built

1. **One skin browser**: search by Chinese name / pinyin / English, sort by release date, click to switch. Switching destroys the previous model completely (meshes, textures, moc3/atlas memory), so clicking around never leaks.
2. **Live2D playback**: PixiJS 6.5 + `pixi-live2d-display` 0.4, Cubism Core 5.1 (falls back to 4.2; moc3 v5 supported). Motions / parameters / parts panels, Chinese parameter names, per-parameter reset, per-part visibility.
3. **Spine dynamic paintings are split by runtime version**:
   - Spine **3.8** skins render through `pixi-spine-3.8` on the same PIXI canvas.
   - Spine **4.3.23** skins (from 2026-12) are rendered by the official `spine-webgl@4.3.17` into an offscreen WebGL canvas, which is then used as a PIXI texture — zoom, drag, centering and the motion panel are all reused, steady **30 fps**.
4. **Local unpacking pipeline** (根目录): `adb pull` the UnityFS bundle → export with `AssetStudioModCLI` → pack to `.pack.js` in Python (textures → WebP, motions gzipped, moc3/skel base64) → register the name in `LOCAL_MODELS` / `SPINE_MODELS`.
5. **Export**: PNG at screen-consistent sizes (1K/2K/4K, filenames carry the Chinese ship-skin name); Live2D can also be zipped whole and dragged into l2d.su.
6. **Pitfalls are documented in code comments**: double premultiplied alpha making eyes/eyelids black, Spine 4.3 API changes (`TextureAtlas`, `getBounds`), `requestAnimationFrame` throttling inside embedded browsers.

### Quick start

```powershell
git clone https://github.com/GoldFoxClub/azurlane-skin-preview.git
cd azurlane-skin-preview
pwsh -File fetch-runtimes.ps1   # two Spine runtimes are not vendored
start index.html
```

On first open the page pulls the community file tree once (anonymous GitHub API, 60 req/h). Online models work immediately; entries marked "本地 / local" need your own packs, see below.

### Reproducing the local unpacking

Prerequisites: an emulator with the CN client installed (the author used LDPlayer 14), [AssetStudioModCLI](https://github.com/aelurum/AssetStudioMod), Python 3 + `pillow`.

```powershell
# Live2D: AssetBundles/live2d/<name>
pwsh -File export_l2d_batch.ps1 -Names kongxiang_2,nuomandi_2 -Adb <adb.exe> -AssetStudioCli <AssetStudioModCLI.exe>
python build_l2d_pack.py --src _work/live2d_out --out models_local kongxiang_2 nuomandi_2

# Spine: AssetBundles/spinepainting/<name>_res (pull the <name> config bundle too)
pwsh -File export_spine_batch.ps1 -Names daiduo_3,fage_3 -Adb <adb.exe> -AssetStudioCli <AssetStudioModCLI.exe>
python build_spine_pack.py --src _work/spine_out --out spines_local daiduo_3 fage_3
```

Then add the name to `NAMES`, `RELEASE` and `LOCAL_MODELS`/`SPINE_MODELS` in `index.html`. The page loads `models_local/<name>/<name>.pack.js` on demand, so the path must match exactly.

**Do not use file mtimes to decide "which skins are new"** — the client re-downloads batches and stamps everything with the same time. Instead walk the commit history of `public/data/new-latest.json` in [Pelom777/AzurLaneData](https://github.com/Pelom777/AzurLaneData) to get each version's new skins, then verify the bundles exist in the client.

### Known issues

| Symptom | Cause |
|---|---|
| Blank page / nothing renders | Embedded or background tabs pause `requestAnimationFrame`. The page already falls back to a timer after 800 ms of ticker stall, and the 4.3 branch is driven by `setInterval`, but a foreground tab is still safest. |
| Community repo never gets new skins | Upstream `bungaku-moe/AzurLaneLive2D`'s last commit is 2026-11-11; the maintainer says restoring models after a major game update takes hours per model (issue #4 counts 19 missing L2D skins). Sync is fine — upstream is stale. Unpack them yourself if you need them. |
| `mojiaduoer_4` renders a flat color | 1543 draw layers; `pixi-live2d-display` 0.4 cannot batch/mask that. Renderer limit, not missing files. |
| Spine 4.3 looks broken | `TextureAtlas` no longer takes a texture loader, `drawImages` only draws regions (meshes vanish), Canvas2D triangle rendering runs at ~1 fps. All dead ends; `spine-webgl` is the only workable route. |
| Faces/eyelids turn black | Client Spine textures are already premultiplied; the atlas needs `pma: true` and the page forces `alphaMode=PMA`. `SPINE_STRAIGHT_ALPHA` exists for exceptions. |
| Local packs are huge | 16–35 MB per Live2D pack, 2.5–13 MB per Spine pack (WebP + base64 ≈ +33%). Not committed here by design. |
| A few skins are absent | `shengluyisi_g` (no painting), `kasaer_2`, `qishibaoluo_2` have no bundles in the client. |
| Exported PNG differs from official art | Textures are re-encoded to WebP (q95 Live2D / q92 Spine) during packing; export is a resample. |

### Assets policy

This repository contains **no game art** and **no vendored third-party runtime**. `pixi-spine-3.8.umd.js` and `spine-webgl-4.3.min.js` are downloaded by script, PixiJS / Cubism Core / pixi-live2d-display come from CDNs. Model copyright belongs to the game's rights holders: personal local viewing only, no commercial use, no redistribution — and please don't re-upload unpacked assets to public repos.

### Credits

[bungaku-moe/AzurLaneLive2D](https://github.com/bungaku-moe/AzurLaneLive2D), [Eikanya/Live2d-model](https://github.com/Eikanya/Live2d-model), [Pelom777/AzurLaneData](https://github.com/Pelom777/AzurLaneData), [AzurLaneTools/AzurLaneData](https://github.com/AzurLaneTools/AzurLaneData), [JforPlay/data_for_toy](https://github.com/JforPlay/data_for_toy), [aelurum/AssetStudioMod](https://github.com/aelurum/AssetStudioMod), PixiJS, Live2D Cubism, Esoteric Software Spine.
