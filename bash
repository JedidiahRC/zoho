# RUN THIS IN: D:\Dev\Projet\ZohoV3

# 1) Ensure minimal structure exists
$dirs = @("app","templates","static")
foreach ($d in $dirs) { if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d | Out-Null } }

# 2) Check required files (informative)
$requiredFiles = @("requirements.txt","Procfile","run.py","config.py","zoho_api_summary.json")
$missing = @()
foreach ($f in $requiredFiles) { if (-not (Test-Path $f)) { $missing += $f } }
if ($missing.Count -gt 0) {
  Write-Host "⚠️ Missing files (create before deploy if needed):" -ForegroundColor Yellow
  $missing | ForEach-Object { Write-Host " - $_" -ForegroundColor Yellow }
}

# 3) Static assets recommended
$staticWarn = @()
if (-not (Test-Path ".\static\zoho1.ico")) { $staticWarn += "static\zoho1.ico (favicon)" }
if (-not (Test-Path ".\static\zoho.png")) { $staticWarn += "static\zoho.png (logo UI)" }
if ($staticWarn.Count -gt 0) {
  Write-Host "ℹ️ Missing recommended assets:" -ForegroundColor Yellow
  $staticWarn | ForEach-Object { Write-Host " - $_" -ForegroundColor Yellow }
}

# 4) .gitignore
$gitignore = @"
# Python
__pycache__/
*.pyc
*.pyo
*.pyd
*.egg-info/
.venv/
venv/

# Env & secrets
.env

# OS
.DS_Store
Thumbs.db

# Logs/Cache
logs/
.cache/
"@
if (-not (Test-Path ".gitignore")) { Set-Content -Path ".gitignore" -Value $gitignore -Encoding UTF8 }

# 5) Git init / commit
if (-not (Test-Path ".git")) {
  git init
}
git add .
git commit -m "chore: initial commit for Render deployment" --allow-empty

# 6) Set main branch
git branch -M main

# 7) Set remote to your GitHub repo (create or update)
$remoteUrl = "https://github.com/JedidiahRC/zoho.git"
$existingRemote = git remote
if ($existingRemote -match "^origin$") {
  git remote set-url origin $remoteUrl
} else {
  git remote add origin $remoteUrl
}

# 8) Push to GitHub (main)
git push -u origin main


# 0) S'assurer d'être dans le bon dossier
# PS: D:\Dev\Projet\ZohoV3

# 1) Configurer votre identité Git (global)
git config --global user.name "JedidiahRC"
git config --global user.email "rabemiarintsoa.c.jedidiah@gmail.com"

# 2) Corriger le repo imbriqué 'zoho-assistant' s'il existe
if (Test-Path ".\zoho-assistant\.git") {
  Write-Host "Removing nested .git in zoho-assistant..." -ForegroundColor Yellow
  Remove-Item -Recurse -Force ".\zoho-assistant\.git"
}

# 3) Ignorer ce dossier à l’avenir
$ignoreLine = "zoho-assistant/"
if (-not (Test-Path ".gitignore")) { New-Item -ItemType File -Path ".gitignore" | Out-Null }
$gi = Get-Content ".gitignore" -ErrorAction SilentlyContinue
if ($gi -notcontains $ignoreLine) { Add-Content ".gitignore" $ignoreLine }

# 4) Réinitialiser l’index pour enlever l’ancien suivi du dossier imbriqué
git rm --cached -r zoho-assistant 2>$null

# 5) S'assurer que la branche s'appelle 'main'
git branch -M main

# 6) Stager et faire le premier commit
git add .
git commit -m "chore: initial commit for Render deployment"

# 7) Configurer/mettre à jour le remote
$remoteUrl = "https://github.com/JedidiahRC/zoho.git"
$existingRemote = git remote
if ($existingRemote -match "^origin$") {
  git remote set-url origin $remoteUrl
} else {
  git remote add origin $remoteUrl
}

# 8) Pousser sur GitHub
git push -u origin main