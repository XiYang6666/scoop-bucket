param([string] $ToolsDir)

$previous = $env:IDF_TOOLS_PATH, $env:IDF_PYTHON_ENV_PATH, $env:PYTHONUTF8
try {
    $env:IDF_TOOLS_PATH = $ToolsDir
    $env:IDF_PYTHON_ENV_PATH = "$PSScriptRoot\venv"
    if (-not $env:PYTHONUTF8) { $env:PYTHONUTF8 = '1' }
    $python = "$env:IDF_PYTHON_ENV_PATH\Scripts\python.exe"
    $exports = & $python "$PSScriptRoot\sdk\tools\activate.py" --export --shell powershell.exe
    if ($LASTEXITCODE -or -not $exports) { throw 'Failed to activate ESP-IDF.' }
    . $exports
} catch {
    $env:IDF_TOOLS_PATH, $env:IDF_PYTHON_ENV_PATH, $env:PYTHONUTF8 = $previous
    throw
}

# The upstream idf.py function is local to the activation script's scope.
function global:idf.py {
    & "$env:IDF_PYTHON_ENV_PATH\Scripts\python.exe" "$env:IDF_PATH\tools\idf.py" @args
}
if ($args.Count) {
    idf.py @args
    exit $LASTEXITCODE
}
