$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $repoRoot

function Get-DotEnvValue {
    param([string]$Name)
    $envPath = Join-Path $repoRoot ".env"
    if (!(Test-Path $envPath)) {
        return $null
    }
    foreach ($rawLine in Get-Content -LiteralPath $envPath) {
        $line = $rawLine.Trim()
        if (!$line -or $line.StartsWith("#") -or !$line.Contains("=")) {
            continue
        }
        $parts = $line.Split("=", 2)
        $key = $parts[0].Trim().TrimStart([char]0xFEFF)
        if ($key -eq $Name) {
            return $parts[1].Trim().Trim('"').Trim("'")
        }
    }
    return $null
}

$password = Get-DotEnvValue -Name "POSTGRES_PASSWORD"
if (!$password) {
    throw "POSTGRES_PASSWORD must be configured in .env."
}

& powershell -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "setup_portable_postgres.ps1")
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

$env:PGPASSWORD = $password
Write-Host ""
Write-Host "Opening PostgreSQL database: student_digital_twin_db"
Write-Host "Useful commands:"
Write-Host "  \dt                         list tables"
Write-Host "  select * from users;         show users"
Write-Host "  \q                          quit"
Write-Host ""
& (Join-Path $repoRoot ".postgres\pgsql\bin\psql.exe") -h 127.0.0.1 -p 5432 -U postgres -d student_digital_twin_db
