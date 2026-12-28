$ErrorActionPreference = 'Stop'
$resourceRoot = $PSScriptRoot
$tree = Get-Content -Raw -LiteralPath "$env:TEMP/kelip-repo-tree.json" | ConvertFrom-Json
$folder = ($tree.tree | Where-Object { $_.type -eq 'tree' -and $_.path -like '17-*' -and $_.path -notmatch '/' }).path
$files = $tree.tree | Where-Object { $_.type -eq 'blob' -and $_.path.StartsWith("$folder/") }
foreach ($file in $files) {
    $relative = $file.path.Substring($folder.Length + 1)
    $target = Join-Path $resourceRoot "original/$relative"
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
    if (!(Test-Path -LiteralPath $target)) {
        $encoded = ($file.path.Split('/') | ForEach-Object { [uri]::EscapeDataString($_) }) -join '/'
        & curl.exe -s -f -L "https://raw.githubusercontent.com/skJack/-lip-/main/$encoded" -o $target
        if ($LASTEXITCODE -ne 0) { throw "Download failed: $relative" }
    }
}
Copy-Item -LiteralPath "$env:TEMP/vln-bili.json" -Destination (Join-Path $resourceRoot 'video-metadata.json')
Write-Output "Downloaded $($files.Count) source files."
