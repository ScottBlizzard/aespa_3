param(
    [ValidateSet("4090", "a40")]
    [string]$Target = "4090"
)

$ErrorActionPreference = "Stop"

if ($Target -eq "4090") {
    $remote = "ccj@10.10.217.244"
    $root = "/home/ccj/workspace_1/aaai_3"
    $scpSource = "${remote}:${root}"
    $scpArgs = @()
} else {
    $remote = "root@10.91.11.250"
    $root = "/workspace/thymic_project/paper/aaai_3"
    $scpSource = "${remote}:${root}"
    $scpArgs = @("-P", "10008")
}

New-Item -ItemType Directory -Force -Path .\outputs, .\analysis\paper_assets | Out-Null

Write-Host "Pulling server summaries from $Target..."
scp @scpArgs "$scpSource/outputs/*_server.json" .\outputs\ 2>$null
scp @scpArgs "$scpSource/outputs/*_server.md" .\outputs\ 2>$null
scp @scpArgs "$scpSource/analysis/paper_assets/*" .\analysis\paper_assets\ 2>$null

Write-Host "Done. Raw logs are not pulled by default."
