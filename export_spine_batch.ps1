# Requires: LDPlayer (or any adb) + AssetStudioModCLI (https://github.com/aelurum/AssetStudioMod)
# Each dynamic skin has two bundles: <name> (skeleton config) and <name>_res (skel / atlas / textures).
# Usage example:
#   .\export_spine_batch.ps1 -Names daiduo_3,fage_3 -Adb "C:\LDPlayer\LDPlayer14\adb.exe" `
#       -AssetStudioCli "C:\tools\AssetStudioModCLI\AssetStudioModCLI.exe"
param(
    [Parameter(Mandatory = $true)][string[]]$Names,
    [Parameter(Mandatory = $true)][string]$Adb,
    [Parameter(Mandatory = $true)][string]$AssetStudioCli,
    [string]$Work = (Join-Path $PSScriptRoot '_work'),
    [string]$Package = 'com.bilibili.azurlane',
    [string]$UnityVersion = '2022.3.0f1'
)

$dl = Join-Path $Work 'dl\spine'
New-Item -ItemType Directory -Force -Path $dl | Out-Null

foreach ($n in $Names) {
    $res = "${n}_res"
    $local = Join-Path $dl $res
    if (-not (Test-Path -LiteralPath $local)) {
        & $Adb pull "/sdcard/Android/data/$Package/files/AssetBundles/spinepainting/$res" $local | Out-Null
    }
    if (-not (Test-Path -LiteralPath $local)) { Write-Output "MISS $res (bundle not pulled)"; continue }

    $out = Join-Path $Work "spine_out\$res"
    $t0 = Get-Date
    & $AssetStudioCli $local -m export -t textAsset,tex2d --image-format png --unity-version $UnityVersion -o $out 2>&1 | Out-Null

    $sk = Get-ChildItem -LiteralPath $out -Recurse -Filter "$n.skel" -ErrorAction SilentlyContinue | Select-Object -First 1
    $at = Get-ChildItem -LiteralPath $out -Recurse -Filter "$n.atlas" -ErrorAction SilentlyContinue | Select-Object -First 1
    $pngs = @(Get-ChildItem -LiteralPath $out -Recurse -Filter *.png -ErrorAction SilentlyContinue)
    if ($sk -and $at) {
        Write-Output ("OK   {0,-18} skel={1,10:N0} png={2}  {3}s" -f $n, $sk.Length, $pngs.Count, [int]((Get-Date) - $t0).TotalSeconds)
    } else {
        Write-Output ("FAIL {0}  skel={1} atlas={2}" -f $n, [bool]$sk, [bool]$at)
    }
}
