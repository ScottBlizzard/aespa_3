param(
    [ValidateSet("4090", "a40")]
    [string]$Target = "4090"
)

$ErrorActionPreference = "Stop"

if ($Target -eq "4090") {
    $remote = "ccj@10.10.217.244"
    $root = "/home/ccj/workspace_1/aaai_3"
    $sshArgs = @($remote)
    $scpArgs = @()
    $scpTarget = "${remote}:${root}"
} else {
    $remote = "root@10.91.11.250"
    $root = "/workspace/thymic_project/paper/aaai_3"
    $sshArgs = @("-p", "10008", $remote)
    $scpArgs = @("-P", "10008")
    $scpTarget = "${remote}:${root}"
}

Write-Host "Creating remote directories on $Target..."
ssh @sshArgs "mkdir -p $root/{src,scripts,configs,outputs,analysis/paper_assets}"

Write-Host "Syncing experiment code/configs to $Target..."
scp @scpArgs -r .\src .\scripts .\configs "$scpTarget/"
ssh @sshArgs "rm -f $root/scripts/make_paper_figures_polished.py"
ssh @sshArgs "find $root/src $root/scripts -type d -name __pycache__ -prune -exec rm -rf {} +"

if (Test-Path .\external\epicf) {
    Write-Host "Syncing EpiCF external data to $Target..."
    ssh @sshArgs "mkdir -p $root/external/epicf"
    scp @scpArgs .\external\epicf\data_dictionary.csv .\external\epicf\single_policy_data.csv "$scpTarget/external/epicf/"
}

Write-Host "Done. Paper drafts and PDF literature were not synced."
