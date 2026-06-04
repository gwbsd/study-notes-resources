param(
    [string]$WorkbookPath = "$env:USERPROFILE\Desktop\论文笔记.xlsx",
    [string]$CommitMessage = "Update paper notes",
    [switch]$NoPush
)

$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host "==> $Message"
}

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$exportScript = Join-Path $PSScriptRoot "export_paper_notes.py"
$outputDir = Join-Path $repoRoot "papers"

if (-not (Test-Path -LiteralPath $WorkbookPath)) {
    throw "Workbook not found: $WorkbookPath"
}

if (-not (Test-Path -LiteralPath $exportScript)) {
    throw "Export script not found: $exportScript"
}

Write-Step "Exporting paper notes from $WorkbookPath"
python $exportScript $WorkbookPath --output $outputDir

Write-Step "Checking git changes"
$status = git -C $repoRoot status --porcelain
if (-not $status) {
    Write-Host "No changes to sync."
    exit 0
}

Write-Host $status

Write-Step "Creating commit"
git -C $repoRoot add README.md papers scripts
git -C $repoRoot commit -m $CommitMessage

if ($NoPush) {
    Write-Host "Created commit locally. Skipped push because -NoPush was set."
    exit 0
}

Write-Step "Pushing to GitHub"
git -C $repoRoot push origin main

Write-Host "Done."
