$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
$Python = if (Get-Command python -ErrorAction SilentlyContinue) { "python" } else { "py" }
& $Python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $Python plugins/codex-sci-ppt/skills/codex-sci-ppt/scripts/doctor.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $Python plugins/codex-sci-ppt/skills/codex-sci-ppt/scripts/install_skill.py @args
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "Codex Sci-PPT installed successfully."
