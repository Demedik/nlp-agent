#!/usr/bin/env pwsh
# PowerShell updater for NLP-agent (Windows, macOS, Linux).
# Upgrades OpenCode v1, OpenCode v2, Claude Code, and/or Pi (https://pi.dev/)
# installations and migrates ./nlp-spec/ task workspaces.

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$UpdatePy = Join-Path $ScriptDir "update.py"

if (Get-Command python3 -ErrorAction SilentlyContinue) {
    & python3 -I $UpdatePy @args
    exit $LASTEXITCODE
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python -I $UpdatePy @args
    exit $LASTEXITCODE
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -I $UpdatePy @args
    exit $LASTEXITCODE
} else {
    Write-Error "Python 3 (python3, python, or py -3) is required to run update.ps1."
    exit 1
}
