param(
    [Parameter(Mandatory)] [string] $InstallDir,
    [Parameter(Mandatory)] [string] $ToolsDir,
    [Parameter(Mandatory)] [string] $Version
)

$ErrorActionPreference = 'Stop'
if (-not (Get-Command git.exe -ErrorAction SilentlyContinue)) {
    throw 'ESP-IDF requires Git on PATH. Install Git or MinGit first.'
}
if ($InstallDir -match '\s' -or $ToolsDir -match '\s') {
    throw 'ESP-IDF requires a Scoop installation path without spaces.'
}

$previous = $env:UV_PYTHON_INSTALL_DIR, $env:IDF_TOOLS_PATH, $env:IDF_PATH, $env:IDF_PYTHON_ENV_PATH
$previousIndex = $env:PIP_INDEX_URL
try {
    $env:UV_PYTHON_INSTALL_DIR = "$ToolsDir\python"
    $env:IDF_TOOLS_PATH = $ToolsDir
    $env:IDF_PATH = "$InstallDir\sdk"
    $env:IDF_PYTHON_ENV_PATH = "$InstallDir\venv"
    if (-not $env:PIP_INDEX_URL) { $env:PIP_INDEX_URL = 'https://pypi.org/simple' }

    uv python install 3.13 --no-config --no-bin --no-registry
    if ($LASTEXITCODE) { throw 'Failed to install Python 3.13 for ESP-IDF.' }
    $python = uv python find 3.13 --no-config --managed-python --system
    if ($LASTEXITCODE) { throw 'Could not locate the managed Python interpreter.' }

    # 7-Zip rejects a relative Unix symlink in the official archive on Windows.
    $archive = "$InstallDir\esp-idf.archive"
    & $python -m zipfile -e $archive $InstallDir
    if ($LASTEXITCODE) { throw 'Failed to extract the ESP-IDF release.' }
    # Windows can briefly keep files open after scanning the extracted tree.
    for ($attempt = 1; ; $attempt++) {
        try {
            Rename-Item -LiteralPath "$InstallDir\esp-idf-v$Version" -NewName 'sdk'
            break
        } catch [System.IO.IOException] {
            if ($attempt -ge 5) { throw }
            Start-Sleep -Milliseconds 500
        }
    }
    Remove-Item -LiteralPath $archive

    # Match a Windows checkout in the bundled repository and its submodules.
    Get-ChildItem -LiteralPath "$env:IDF_PATH\.git" -Filter config -File -Recurse -Force | ForEach-Object {
        git config --file $_.FullName core.fileMode false
        if ($LASTEXITCODE) { throw "Could not configure file modes in $($_.FullName)." }
        git config --file $_.FullName core.symlinks false
        if ($LASTEXITCODE) { throw "Could not configure symlinks in $($_.FullName)." }
    }

    $installer = "$env:IDF_PATH\tools\idf_tools.py"
    & $python $installer install --targets=all
    if ($LASTEXITCODE) { throw 'Failed to install ESP-IDF tools.' }
    New-Item -ItemType Directory -Path $env:IDF_PYTHON_ENV_PATH -Force | Out-Null
    & $python $installer install-python-env --features=core
    if ($LASTEXITCODE) { throw 'Failed to install ESP-IDF Python dependencies.' }
    Copy-Item -LiteralPath "$PSScriptRoot\esp-idf.ps1" -Destination $InstallDir
} finally {
    $env:PIP_INDEX_URL = $previousIndex
    $env:UV_PYTHON_INSTALL_DIR, $env:IDF_TOOLS_PATH, $env:IDF_PATH, $env:IDF_PYTHON_ENV_PATH = $previous
}
