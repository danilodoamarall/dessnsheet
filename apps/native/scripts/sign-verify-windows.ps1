# Called after Microsoft Artifact Signing on a fresh GitHub-hosted Windows runner.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

if ([string]::IsNullOrWhiteSpace($env:WINDOWS_PUBLISHER_SUBJECT)) {
    throw 'Set WINDOWS_PUBLISHER_SUBJECT to the expected full certificate subject.'
}

$sdk = Join-Path ${env:ProgramFiles(x86)} 'Windows Kits\10\bin'
$tool = Get-ChildItem -LiteralPath $sdk -Directory |
    Where-Object { $_.Name -match '^\d+\.\d+\.\d+\.\d+$' } |
    Sort-Object { [version]$_.Name } -Descending |
    ForEach-Object { Join-Path $_.FullName 'x64\signtool.exe' } |
    Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } |
    Select-Object -First 1
if (-not $tool) { throw 'No x64 SignTool in the Windows SDK.' }

# Copy only the two expected executables. No candidate scripts run on this machine.
$destination = New-Item -ItemType Directory -Path 'dist/Compound Design'
foreach ($name in 'Compound Design.exe','compound-design-mcp.exe') {
    $path = Join-Path $destination.FullName $name
    Copy-Item -LiteralPath (Join-Path 'candidate' $name) -Destination $path
    & $tool verify /pa /all /tw /v $path
    if ($LASTEXITCODE -ne 0) { throw "SignTool reported an error or warning for $name" }

    $signature = Get-AuthenticodeSignature -LiteralPath $path
    if ($signature.Status -ne 'Valid' -or $signature.SignatureType -ne 'Authenticode' -or
        $null -eq $signature.TimeStamperCertificate -or
        $signature.SignerCertificate.Subject -cne $env:WINDOWS_PUBLISHER_SUBJECT) {
        throw "Invalid Authenticode signature, timestamp or publisher for $name"
    }
}
