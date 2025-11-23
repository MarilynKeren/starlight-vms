<#
Initialize a local git repo, commit, and publish to GitHub.

Usage:
  # From project root, run in PowerShell
  .\scripts\publish_to_github.ps1 -RepoName "starlight-vms" -Public

Requirements:
  - git must be installed
  - (optional) GitHub CLI `gh` installed and authenticated (recommended)
#>

param(
    [string]$RepoName = $(throw 'Provide -RepoName'),
    [switch]$Public
)

function Run($cmd) { Write-Host "> $cmd"; iex $cmd }

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Error "git is not installed or not on PATH. Install git first."
    exit 1
}

if (-not (Test-Path .git)) {
    Run 'git init'
}

Run 'git add -A'
if ((git status --porcelain) -ne '') {
    Run 'git commit -m "Initial commit: Starlight VMS"'
} else {
    Write-Host 'No changes to commit.'
}

# If GitHub CLI is available, create remote and push
if (Get-Command gh -ErrorAction SilentlyContinue) {
    $scope = $Public.IsPresent ? '--public' : '--private'
    Write-Host "Creating GitHub repo '$RepoName' ($scope) using gh..."
    Run "gh repo create $RepoName $scope --source=. --push --confirm"
    Write-Host "Repository created and pushed."
} else {
    Write-Host "gh CLI not found. Please create a repository on GitHub named '$RepoName' and then run:"
    Write-Host "  git remote add origin https://github.com/<your-username>/$RepoName.git"
    Write-Host "  git branch -M main"
    Write-Host "  git push -u origin main"
}
