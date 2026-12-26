# 同步碧蓝航线 Live2D 模型清单
# 用法：右键“使用 PowerShell 运行”，或在终端执行 .\同步清单.ps1
param(
    [string]$Repo = "bungaku-moe/AzurLaneLive2D",
    [string]$Branch = "main"
)

$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$htmlPath = Join-Path $here "index.html"
$jsonPath = Join-Path $here "manifest.json"

Write-Host "拉取 $Repo 的文件树…"
$headers = @{ "User-Agent" = "Mozilla/5.0"; "Accept" = "application/vnd.github+json" }
$tree = Invoke-RestMethod -Uri "https://api.github.com/repos/$Repo/git/trees/$Branch`?recursive=1" -Headers $headers -TimeoutSec 60

$models = $tree.tree |
    Where-Object { $_.path -match '^Live2D/[^/]+/[^/]+\.model3\.json$' } |
    ForEach-Object { ($_.path -split '/')[1] } |
    Sort-Object -Unique

if (-not $models) { throw "没拿到模型清单，可能是 API 限流，稍后再试。" }

# 本地解包的模型不在 GitHub 仓库里，同步时保留，避免被清单覆盖掉
$localModels = @("nabulesi_3", "moluotuofu_2", "kongxiang_2", "nuomandi_2", "aerbien_5", "makesi_2", "aersasi_4", "waerpalaisuo_3")
# 动态立绘（Spine）独立维护：不写进 MODELS，页面用 SPINE_MODELS 合并，避免被 GitHub 清单冲掉
$spineModels = @("banerwei_4", "xinaoerliang_3", "keliaopeitela_3", "daiduo_3", "daofeng_8", "yuekechengii_5", "kongxiang_3", "shengnvzhende_4", "qiaozhilaige_2", "fage_3", "dengken_2", "gaoliang_2", "aersasi_5", "baofengyu_2")
$models = @($models + $localModels | Sort-Object -Unique)

$old = @()
if (Test-Path -LiteralPath $jsonPath) {
    try { $old = (Get-Content -LiteralPath $jsonPath -Raw | ConvertFrom-Json).models } catch { }
}
$added = $models | Where-Object { $_ -notin $old }
$removed = $old | Where-Object { $_ -notin $models }

$payload = [ordered]@{
    count     = (@($models + $spineModels) | Sort-Object -Unique).Count
    source    = $Repo
    branch    = $Branch
    synced_at = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    models    = @($models)
    local     = @($localModels)
    spine     = @($spineModels)
} | ConvertTo-Json -Depth 5
[IO.File]::WriteAllText($jsonPath, $payload, [Text.UTF8Encoding]::new($false))

# 把清单写回 index.html 的 const MODELS = [...]，这样离线打开也是最新的
$arr = ($models | ForEach-Object { '"' + $_ + '"' }) -join ","
$html = Get-Content -LiteralPath $htmlPath -Raw
$pattern = "(?s)(const MODELS = )\[\];"
$replacement = '${1}[' + $arr + '];'
if ($html -match "const MODELS = \[[\s\S]*?\];") {
    $html = [regex]::Replace($html, "const MODELS = \[[\s\S]*?\];", "const MODELS = [" + $arr + "];", 1)
} else {
    throw "index.html 里没找到 const MODELS 定义，未改动。"
}
[IO.File]::WriteAllText($htmlPath, $html, [Text.UTF8Encoding]::new($false))

Write-Host ("完成：Live2D {0} 个 + 动态立绘 {1} 个，共 {2} 个" -f $models.Count, $spineModels.Count, ($models.Count + $spineModels.Count))
if ($added.Count)   { Write-Host ("新增 {0} 个：{1}" -f $added.Count, ($added -join ", ")) }
if ($removed.Count) { Write-Host ("移除 {0} 个：{1}" -f $removed.Count, ($removed -join ", ")) }
if (-not $added.Count -and -not $removed.Count) { Write-Host "没有变化。" }

