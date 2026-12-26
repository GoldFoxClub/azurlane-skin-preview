# Requires: LDPlayer (or any adb) + AssetStudioModCLI (https://github.com/aelurum/AssetStudioMod)
# Usage example:
#   .\export_l2d_batch.ps1 -Names nabulesi_3,moluotuofu_2 -Adb "C:\LDPlayer\LDPlayer14\adb.exe" `
#       -AssetStudioCli "C:\tools\AssetStudioModCLI\AssetStudioModCLI.exe"
param(
    [Parameter(Mandatory = $true)][string[]]$Names,
    [Parameter(Mandatory = $true)][string]$Adb,
    [Parameter(Mandatory = $true)][string]$AssetStudioCli,
    [string]$Work = (Join-Path $PSScriptRoot '_work'),
    [string]$Package = 'com.bilibili.azurlane',
    [string]$UnityVersion = '2022.3.0f1'
)

$dl = Join-Path $Work 'dl\live2d'
New-Item -ItemType Directory -Force -Path $dl | Out-Null

foreach ($n in $Names) {
    $local = Join-Path $dl $n
    if (-not (Test-Path -LiteralPath $local)) {
        & $Adb pull "/sdcard/Android/data/$Package/files/AssetBundles/live2d/$n" $local | Out-Null
    }
    if (-not (Test-Path -LiteralPath $local)) { Write-Output "MISS $n (bundle not pulled)"; continue }

    $out = Join-Path $Work "live2d_out\$n"
    $t0 = Get-Date
    & $AssetStudioCli $local -m live2d -o $out --l2d-group-option modelName --l2d-search-by-filename --unity-version $UnityVersion 2>&1 | Out-Null

    $m3 = Get-ChildItem -LiteralPath $out -Recurse -Filter "$n.model3.json" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($m3) {
        Write-Output ("OK   {0,-18} bundle={1,11:N0}  {2}s" -f $n, (Get-Item -LiteralPath $local).Length, [int]((Get-Date) - $t0).TotalSeconds)
    } else {
        Write-Output ("FAIL {0}  (no model3.json under {1})" -f $n, $out)
    }
}
