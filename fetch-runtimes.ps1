# 下载页面需要的两个本地运行时（仓库不附带，都是第三方库）
#   pixi-spine-3.8.umd.js   -> Spine 3.8 动态立绘（@pixi-spine/all-3.8 3.1.1）
#   spine-webgl-4.3.min.js  -> Spine 4.3 动态立绘（@esotericsoftware/spine-webgl 4.3.17）
# 用法: .\fetch-runtimes.ps1    （在仓库根目录执行，两个文件会落在 index.html 旁边）
param(
    [string]$Root = $PSScriptRoot
)
$jobs = @(
    @{ Url = 'https://cdn.jsdelivr.net/npm/@pixi-spine/all-3.8@3.1.1/dist/pixi-spine-3.8.umd.js'; Name = 'pixi-spine-3.8.umd.js'; Min = 400000 },
    @{ Url = 'https://unpkg.com/@esotericsoftware/spine-webgl@4.3.17/dist/iife/spine-webgl.min.js'; Name = 'spine-webgl-4.3.min.js'; Min = 200000 }
)
foreach ($j in $jobs) {
    $dest = Join-Path $Root $j.Name
    Write-Host "GET $($j.Url)"
    Invoke-WebRequest -Uri $j.Url -OutFile $dest -UseBasicParsing
    $len = (Get-Item -LiteralPath $dest).Length
    if ($len -lt $j.Min) { throw "$($j.Name) 只有 $len B，可能下到了错误页" }
    Write-Host "  -> $dest ($len B)"
}
Write-Host '两个文件名必须保持原样，index.html 里就是按这两个名字引用的。'
