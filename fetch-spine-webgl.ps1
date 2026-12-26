# 下载 Spine 4.3 官方 WebGL 运行时到项目根目录（页面里 4.3 动态立绘要用）
# 仓库里不放这个文件：它是 Esoteric Software 的第三方运行时，按上游许可自行获取。
# 用法: .\fetch-spine-webgl.ps1
param(
    [string]$Version = '4.3.17',
    [string]$Dest = (Join-Path (Split-Path -Parent $PSScriptRoot) 'spine-webgl-4.3.min.js')
)
$url = "https://unpkg.com/@esotericsoftware/spine-webgl@$Version/dist/iife/spine-webgl.min.js"
Write-Host "GET $url"
Invoke-WebRequest -Uri $url -OutFile $Dest -UseBasicParsing
$len = (Get-Item -LiteralPath $Dest).Length
if ($len -lt 100000) { throw "下载文件偏小（$len B），可能拿到了错误页" }
Write-Host "saved $Dest ($len B)"
Write-Host '文件名保持 spine-webgl-4.3.min.js，index.html 里引用的就是这个名字，不用改。'
