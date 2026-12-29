# Run in a test account. Refuse to touch an existing registration, directory or shortcut.
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $Artifacts,
    [Parameter(Mandatory)] [string] $TestRoot
)
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath($TestRoot)
$destination = Join-Path $root 'Compound Design QA'
$registry = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\CompoundDesignPilot'
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Compound Design 2.0 (Piloto).lnk'
if ((Test-Path -LiteralPath $registry) -or (Test-Path -LiteralPath $shortcut) -or (Test-Path -LiteralPath $root)) {
    throw 'A registration, shortcut or test folder already exists. Use a clean test account and fresh folder.'
}
$setup = @(Get-ChildItem -LiteralPath $Artifacts -File -Filter '*-windows-x64-Setup.exe')
$portable = @(Get-ChildItem -LiteralPath $Artifacts -File -Filter '*-windows-x64.zip')
if ($setup.Count -ne 1 -or $portable.Count -ne 1) { throw 'Expected one installer and one portable ZIP' }
$sums = Get-Content -LiteralPath (Join-Path $Artifacts 'SHA256SUMS.txt')
foreach ($artifact in @($setup[0], $portable[0])) {
    $hash = (Get-FileHash -LiteralPath $artifact.FullName -Algorithm SHA256).Hash
    if ($sums -notcontains "$hash  $($artifact.Name)") { throw "Hash mismatch for $($artifact.Name)" }
}
function Invoke-PilotInstaller {
    # NSIS requires /D to be the final parameter, without quotes even for a path with spaces.
    $process = Start-Process -FilePath $setup[0].FullName -ArgumentList "/S /D=$destination" -WindowStyle Hidden -Wait -PassThru
    if ($process.ExitCode -ne 0) { throw "Installation failed with exit code $($process.ExitCode)" }
    if ((Get-ItemPropertyValue -LiteralPath $registry -Name InstallLocation) -ne $destination) {
        throw 'Wrong uninstall registration'
    }
    $link = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcut)
    if ($link.TargetPath -ne (Join-Path $destination 'Compound Design.exe')) { throw 'Wrong Start menu shortcut' }
}

New-Item -Path $root -ItemType Directory | Out-Null
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [IO.Compression.ZipFile]::OpenRead($portable[0].FullName)
try {
    Invoke-PilotInstaller
    foreach ($entry in $archive.Entries) {
        if (-not $entry.FullName.StartsWith('Compound Design/')) { throw 'Unexpected ZIP path' }
        $path = Join-Path $destination $entry.FullName.Substring('Compound Design/'.Length)
        $stream = $entry.Open()
        try { $hash = (Get-FileHash -InputStream $stream -Algorithm SHA256).Hash }
        finally { $stream.Dispose() }
        if ($hash -ne (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash) { throw "Installed file differs: $path" }
    }
    Write-Output "Verified $($archive.Entries.Count) files, registration and Start menu shortcut"
    $sentinel = Join-Path $destination 'user-created.txt'
    Set-Content -LiteralPath $sentinel -Value 'preserve this file' -Encoding ascii
    # Force a late failure, after the first files have already been swapped.
    $probe = Join-Path $destination 'LEIA-ME.txt'
    $readmeHash = (Get-FileHash -LiteralPath $probe).Hash
    Set-Content -LiteralPath $probe -Value 'rollback-check' -Encoding ascii
    $lock = [IO.File]::Open((Join-Path $destination 'Painel.html'), 'Open', 'Read', 'None')
    try {
        $attempt = Start-Process -FilePath $setup[0].FullName -ArgumentList "/S /D=$destination" -WindowStyle Hidden -Wait -PassThru
        if ($attempt.ExitCode -eq 0 -or (Get-Content -LiteralPath $probe) -ne 'rollback-check') {
            throw 'A failed update did not roll back the previous installation'
        }
        $uninstall = Join-Path $destination 'Desinstalar.exe'
        Start-Process -FilePath $uninstall -ArgumentList '/S' -WindowStyle Hidden -Wait
        if (-not (Test-Path -LiteralPath $registry) -or -not (Test-Path -LiteralPath $uninstall) -or
            -not (Test-Path -LiteralPath (Join-Path $destination 'Compound Design.exe')) -or
            (Get-Content -LiteralPath $probe) -ne 'rollback-check') { throw 'Locked uninstall removed files' }
        Write-Output 'Verified update rollback and uninstall refusal with a locked file'
    } finally {
        $lock.Dispose()
    }
    Invoke-PilotInstaller
    if ((Get-FileHash -LiteralPath $probe).Hash -ne $readmeHash) { throw 'Reinstall did not restore the file' }
    if ((Get-Content -LiteralPath $sentinel) -ne 'preserve this file') { throw 'Reinstall changed user data' }
    Write-Output 'Verified reinstall'
} finally {
    $archive.Dispose()
    $uninstall = Join-Path $destination 'Desinstalar.exe'
    if ((Test-Path -LiteralPath $uninstall) -and (Test-Path -LiteralPath $registry) -and
        (Get-ItemPropertyValue -LiteralPath $registry -Name InstallLocation) -eq $destination) {
        $process = Start-Process -FilePath $uninstall -ArgumentList '/S' -WindowStyle Hidden -Wait -PassThru
        if ($process.ExitCode -ne 0) { throw 'Uninstall failed' }
    }
}
if ((Test-Path -LiteralPath $registry) -or (Test-Path -LiteralPath $shortcut) -or
    (Get-Content -LiteralPath $sentinel) -ne 'preserve this file' -or
    @(Get-ChildItem -LiteralPath $destination -Force).Count -ne 1) { throw 'Unexpected state after uninstall' }
Write-Output 'Verified uninstall and preservation of user-created files'
