param([string]$CabPath = (Join-Path $PSScriptRoot 'webview2-x64.cab'))

$ErrorActionPreference = 'Stop'
$cab = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($CabPath)
Set-Location $PSScriptRoot
$assets = Join-Path $PWD 'build/webview2'
$expected = 'CB4612CE79A62A0BE094301A72F73CF91BB250F5E83DC51886F66A083FC0694F'
if (!(Test-Path $cab)) {
    curl.exe --fail --location --output "$cab.download" 'https://msedge.sf.dl.delivery.mp.microsoft.com/filestreamingservice/files/074c0930-36ad-4756-9d04-dfe0e503bd94/Microsoft.WebView2.FixedVersionRuntime.156.0.4314.42.x64.cab'
    if ($LASTEXITCODE -ne 0) { throw 'WebView2 download failed.' }
    Move-Item -LiteralPath "$cab.download" -Destination $cab
}
if ((Get-FileHash -LiteralPath $cab -Algorithm SHA256).Hash -ne $expected) {
    throw 'Unexpected WebView2 CAB checksum.'
}
New-Item -ItemType Directory -Force $assets | Out-Null
expand.exe $cab '-F:*' $assets
if ($LASTEXITCODE -ne 0) { throw 'WebView2 extraction failed.' }
$runtime = (Get-ChildItem $assets -Recurse -Filter msedgewebview2.exe | Select-Object -First 1).DirectoryName
if (!$runtime) { throw 'WebView2 executable missing.' }

python -m PyInstaller --noconfirm --onefile --windowed --noupx --name Spiralgarten-x64 `
    --add-data "${PSScriptRoot}/threejs/web:web" --add-data "${runtime}:webview2" `
    --collect-all webview --hidden-import clr --hidden-import pythonnet --hidden-import clr_loader `
    --specpath build --workpath build/pyinstaller threejs/main.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed.' }
