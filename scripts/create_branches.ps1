Param(
    [string]$Remote = "origin"
)

Write-Host "Initializing git repository and creating branches..."

if (-not (Test-Path -Path .git)) {
    git init
    git add .
    git commit -m "chore: initial repo files"
} else {
    Write-Host ".git already exists; skipping git init."
}

# Ensure main branch exists
git branch -M main 2>$null || Write-Host "Set main branch"

# Create develop and init branches
if (-not (git rev-parse --verify develop 2>$null)) {
    git checkout -b develop
} else {
    git checkout develop
}

if (-not (git rev-parse --verify init 2>$null)) {
    git checkout -b init
} else {
    git checkout init
}

Write-Host "Branches created locally: main, develop, init."
Write-Host "To push to remote run: git push -u $Remote main develop init"
