param([switch]$PostOnly, [switch]$Preflight)
$ErrorActionPreference = 'Stop'
$setRoot = $PSScriptRoot
$cases = @('WT17-12','MT17-12','WT17-3','MT17-3')
$ab = (Get-Command abaqus -ErrorAction Stop).Source
Set-Location -LiteralPath $setRoot
$env:PYTHONUNBUFFERED = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'

function Event($msg) {
    $line = '[{0}] {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'),$msg
    Add-Content -LiteralPath (Join-Path $setRoot 'LINEAR_QUEUE.log') -Value $line
    Write-Host $line
}
function Run-Cmd($dir,$command,$log) {
    $proc = Start-Process -FilePath $env:ComSpec -ArgumentList $command -WorkingDirectory $dir -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $dir ($log+'.out')) -RedirectStandardError (Join-Path $dir ($log+'.err'))
    $null = $proc.Handle
    try { $proc.WaitForExit(); if ($proc.ExitCode -ne 0) { throw "$log exit code $($proc.ExitCode)" } }
    finally { $proc.Dispose() }
}
function File-Sha256([string]$path) {
    $algorithm = [Security.Cryptography.SHA256]::Create()
    try {
        $stream = [IO.File]::OpenRead($path)
        try { return [BitConverter]::ToString($algorithm.ComputeHash($stream)).Replace('-', '').ToLowerInvariant() }
        finally { $stream.Dispose() }
    } finally { $algorithm.Dispose() }
}
function Require-CompletedCase($folder) {
    # Abaqus can return zero after an incomplete controller cycle; require its terminal record.
    $run = [IO.Path]::GetFullPath((Join-Path $folder 'run'))
    $masterPath = Join-Path $run 'V77_FINAL_RESULT.json'
    $master = Get-Content -LiteralPath $masterPath -Raw | ConvertFrom-Json
    $path = $masterPath
    if ($master.status -eq 'SUCCESS_AFTER_INITIAL_31B_AUTO_REMESH_AND_V69') {
        $path = Join-Path $run 'B69\chain\FINAL\FINAL_STATUS.json'
        $final = Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
        if ($final.status -ne 'success' -or $final.final_odb -ne $master.final_odb) { throw 'Continuation final record is incomplete or mismatched.' }
        $inputPath = $final.final_input
    } elseif ($master.status -eq 'SUCCESS_IN_31B_NO_REMESH_REQUIRED') {
        $inputPath = [IO.Path]::ChangeExtension($master.final_odb, '.inp')
    } else { throw ('Incomplete controller cycle: ' + $master.status) }
    foreach ($target in @($master.final_odb, $inputPath)) {
        if (-not $target -or -not ([IO.Path]::GetFullPath($target).StartsWith($run + '\', [StringComparison]::OrdinalIgnoreCase)) -or -not (Test-Path -LiteralPath $target -PathType Leaf)) { throw 'Missing final INP/ODB in this run.' }
    }
    $sta = Get-Content -LiteralPath ([IO.Path]::ChangeExtension($master.final_odb, '.sta')) -Raw
    if ($sta -notmatch 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY') { throw 'Final solver job did not complete successfully.' }
    return $path
}

try {
    if ($PostOnly -and $Preflight) { throw 'Use either -PostOnly or -Preflight, not both.' }
    $required = @('CUMULATIVE\V58_FINAL_CUMULATIVE_ODB.py','CUMULATIVE\V58_WHOLE_HISTORY.py','CUMULATIVE\PEDI1_AZ_OUTER_S11_ONLY\CREATE_S11_OUTER.py','CUMULATIVE\PEDI1_AZ_OUTER_MEMBRANE_NPM\CREATE_MEMBRANE_NPM.py')
    foreach ($case in $cases) {
        foreach ($name in @('Job-3.inp','V58_CONFIG.json','00_RUN_LINESEARCH_KEEP_OPEN.bat','V58_MAIN.py','V58_COMMON.py','V58_FEEDBACK.py','V58_REMESH.py')) { $required += Join-Path $case $name }
    }
    foreach ($relative in $required) {
        if (-not (Test-Path -LiteralPath (Join-Path $setRoot $relative) -PathType Leaf)) { throw ('Missing runtime file: ' + $relative) }
    }
    foreach ($case in $cases) {
        $folder = Join-Path $setRoot $case
        $null = Get-Content -LiteralPath (Join-Path $folder 'V58_CONFIG.json') -Raw | ConvertFrom-Json
        if (-not ($PostOnly -or $Preflight) -and @(Get-ChildItem -LiteralPath $folder -Directory | Where-Object Name -match '^run(?:_\d+)?$').Count) { throw "Existing run in $case; use a fresh source-only copy to avoid mixing results." }
    }
    if ($Preflight) { Write-Host 'PREFLIGHT PASS: Abaqus command, four case inputs/configurations and local runtime/postprocessing files found. No jobs submitted.'; return }
    $tempRoot = Join-Path $setRoot '_TEMP'
    [IO.Directory]::CreateDirectory($tempRoot) | Out-Null
    $env:TEMP = $tempRoot
    $env:TMP = $tempRoot
    Event 'START: independent four-case set; all inputs and sources are local to this folder.'
    foreach ($case in $cases) {
        $folder = Join-Path $setRoot $case
        if ($PostOnly) { $final = Require-CompletedCase $folder; Event "$case FINAL_COMPLETE (post-only) $final"; continue }
        $waiting = $false
        for (;;) {
            if (([IO.DriveInfo]::new([IO.Path]::GetPathRoot($setRoot))).AvailableFreeSpace -lt 5GB) { throw 'Less than 5 GB free on output drive; no next case submitted.' }
            $usage = (& $ab licensing lmstat -f abaqus | Out-String)
            if ($usage -notmatch 'Total of\s+(\d+)\s+licenses issued;\s+Total of\s+(\d+)\s+licenses in use') { throw 'License server unavailable' }
            if (([int]$Matches[1]-[int]$Matches[2]) -ge 6) { break }
            if (-not $waiting) { Event "$case WAITING_FOR_6_LICENSE_TOKENS"; $waiting = $true }
            Start-Sleep -Seconds 20
        }
        Event "$case START (2 CPUs; next case waits for this case)"
        Run-Cmd $folder '/d /c "call 00_RUN_LINESEARCH_KEEP_OPEN.bat"' 'LINEAR_SOLVER'
        $final = Require-CompletedCase $folder
        Event "$case FINAL_COMPLETE $final"
    }
    $post = Join-Path $setRoot 'CUMULATIVE'
    Event 'CUMULATIVE START'
    Run-Cmd $post ('/d /c ""'+$ab+'" python V58_FINAL_CUMULATIVE_ODB.py --root "'+$setRoot+'" --output "'+(Join-Path $post 'OUTPUT')+'""') 'LINEAR_CUMULATIVE'
    $manifest = Get-Content -LiteralPath (Join-Path $post 'OUTPUT\POSTPROCESS_MANIFEST.json') -Raw | ConvertFrom-Json
    if ($manifest.case_count -ne $cases.Count -or $manifest.failure_count -ne 0 -or @($manifest.results | Where-Object {$_.source_odb_unchanged -ne $true -or 'S_ACC_APPROX' -notin $_.verified_field_output_keys}).Count) { throw 'Cumulative output is incomplete or invalid.' }
    $mem = Join-Path $post 'PEDI1_AZ_OUTER_MEMBRANE_NPM'
    Event 'MEMBRANE START'
    Run-Cmd $mem ('/d /c ""'+$ab+'" python CREATE_MEMBRANE_NPM.py"') 'LINEAR_MEMBRANE'
    $audit = Get-Content -LiteralPath (Join-Path $mem 'MEMBRANE_NPM_AUDIT.json') -Raw | ConvertFrom-Json
    if ($audit.status -ne 'PASS' -or @($audit.results).Count -ne $cases.Count -or @($audit.failures).Count -ne 0) { throw 'Membrane output is incomplete or invalid.' }
    foreach ($r in $audit.results) { if ($r.status -ne 'PASS' -or (File-Sha256 $r.output) -ne $r.output_sha256) { throw 'Membrane output hash mismatch.' } }
    Event 'COMPLETE: four solver finals, cumulative ODBs, and PEDI1/outer-AZ membrane tension ODBs generated.'
} catch {
    if (-not $Preflight) { Event ('FAILED: '+$_.Exception.Message) }
    throw
}
