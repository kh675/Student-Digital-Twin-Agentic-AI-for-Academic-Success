$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $repoRoot

function Test-Port {
    param(
        [string]$HostName = "127.0.0.1",
        [int]$Port = 5432
    )
    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $async = $client.BeginConnect($HostName, $Port, $null, $null)
        $connected = $async.AsyncWaitHandle.WaitOne(1500, $false)
        if ($connected) {
            $client.EndConnect($async)
        }
        $client.Close()
        return $connected
    } catch {
        return $false
    }
}

if (Test-Port) {
    Write-Host "[OK] PostgreSQL is reachable on 127.0.0.1:5432."
    exit 0
}

$docker = Get-Command docker -ErrorAction SilentlyContinue
if ($docker) {
    Write-Host "[INFO] Docker found. Starting the postgres service from docker-compose..."
    docker compose up -d db
    Start-Sleep -Seconds 5
    if (Test-Port) {
        Write-Host "[OK] PostgreSQL is now reachable on 127.0.0.1:5432."
        exit 0
    }
}

$portableSetup = Join-Path $PSScriptRoot "setup_portable_postgres.ps1"
if (Test-Path $portableSetup) {
    Write-Host "[INFO] Trying portable PostgreSQL bundled in this project..."
    & powershell -ExecutionPolicy Bypass -File $portableSetup
    if ($LASTEXITCODE -eq 0 -and (Test-Port)) {
        exit 0
    }
}

$pgService = Get-Service -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -match "postgres|pgsql" -or $_.DisplayName -match "PostgreSQL|pgsql" } |
    Select-Object -First 1

if ($pgService) {
    if ($pgService.Status -ne "Running") {
        Write-Host "[INFO] PostgreSQL service found. Trying to start: $($pgService.Name)"
        Start-Service -Name $pgService.Name
        Start-Sleep -Seconds 5
    }
    if (Test-Port) {
        Write-Host "[OK] PostgreSQL is now reachable on 127.0.0.1:5432."
        exit 0
    }
}

Write-Host ""
Write-Host "[ERROR] PostgreSQL is not reachable on 127.0.0.1:5432."
Write-Host ""
Write-Host "Install and start PostgreSQL, then create a database named student_digital_twin_db."
Write-Host "Recommended Windows installer: https://www.postgresql.org/download/windows/"
Write-Host ""
Write-Host "After installation, configure DATABASE_URL and SESSION_SECRET/SECRET_KEY in .env."
Write-Host ""
Write-Host "Then run the backend again."
exit 1
