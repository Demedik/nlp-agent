#!/usr/bin/env pwsh
# PowerShell installer for NLP-agent (Windows, macOS, Linux).
# Supports OpenCode v1 (--opencode-v1), OpenCode v2 (--opencode-v2 / default),
# Claude Code (--claude), Pi (https://pi.dev/, --pi), and all (--all).

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallPy = Join-Path $ScriptDir "install.py"

if (Get-Command python3 -ErrorAction SilentlyContinue) {
    & python3 -I $InstallPy @args
    exit $LASTEXITCODE
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python -I $InstallPy @args
    exit $LASTEXITCODE
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -I $InstallPy @args
    exit $LASTEXITCODE
} else {
    Write-Error "Python 3 (python3, python, or py -3) is required to run install.ps1."
    exit 1
}
