param(
    [int]$Port = 5432,
    [string]$Password = "",
    [string]$Database = "student_digital_twin_db"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$pgRoot = Join-Path $repoRoot ".postgres"
$zipPath = Join-Path $pgRoot "postgresql-16.13-1-windows-x64-binaries.zip"
$pgDir = Join-Path $pgRoot "pgsql"
$binDir = Join-Path $pgDir "bin"
$dataDir = Join-Path $pgRoot "data"
$pwFile = Join-Path $pgRoot "pwfile.txt"
$downloadUrl = "https://get.enterprisedb.com/postgresql/postgresql-16.13-1-windows-x64-binaries.zip"
$requiredTools = @("postgres.exe", "initdb.exe", "pg_ctl.exe", "psql.exe", "createdb.exe")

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

if (!$Password) {
    $Password = Get-DotEnvValue -Name "POSTGRES_PASSWORD"
}
if (!$Password) {
    throw "POSTGRES_PASSWORD must be configured in .env before starting PostgreSQL."
}

function Test-Port {
    param([int]$TargetPort)
    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $async = $client.BeginConnect("127.0.0.1", $TargetPort, $null, $null)
        $connected = $async.AsyncWaitHandle.WaitOne(1500, $false)
        if ($connected) { $client.EndConnect($async) }
        $client.Close()
        return $connected
    } catch {
        return $false
    }
}

New-Item -ItemType Directory -Force -Path $pgRoot | Out-Null

function Test-PgToolsPresent {
    param([string]$ToolsDir)
    foreach ($tool in $requiredTools) {
        if (!(Test-Path (Join-Path $ToolsDir $tool))) {
            return $false
        }
    }
    return $true
}

if (!(Test-PgToolsPresent -ToolsDir $binDir)) {
    if (!(Test-Path $zipPath)) {
        Write-Host "[1/5] Downloading portable PostgreSQL 16.13 from EDB..."
        Invoke-WebRequest -Uri $downloadUrl -OutFile $zipPath -UseBasicParsing
    }
    else {
        Write-Host "[1/5] PostgreSQL zip already exists."
    }

    Write-Host "[2/5] Extracting PostgreSQL..."
    if (Test-Path $pgDir) {
        Remove-Item -LiteralPath $pgDir -Recurse -Force
    }
    Expand-Archive -LiteralPath $zipPath -DestinationPath $pgRoot -Force

    if (!(Test-PgToolsPresent -ToolsDir $binDir)) {
        throw "Portable PostgreSQL extraction is incomplete. Required binaries are missing from $binDir."
    }
}
else {
    Write-Host "[1/5] Portable PostgreSQL binaries already exist."
    Write-Host "[2/5] Extraction skipped."
}

if (!(Test-Path (Join-Path $dataDir "PG_VERSION"))) {
    Write-Host "[3/5] Initializing PostgreSQL data directory..."
    Set-Content -LiteralPath $pwFile -Value $Password -NoNewline
    & (Join-Path $binDir "initdb.exe") -D $dataDir -U postgres --encoding=UTF8 --auth=scram-sha-256 --pwfile=$pwFile
    Remove-Item -LiteralPath $pwFile -Force -ErrorAction SilentlyContinue
    if ($LASTEXITCODE -ne 0) {
        throw "initdb failed with exit code $LASTEXITCODE"
    }
}
else {
    Write-Host "[3/5] Data directory already initialized."
}

if (!(Test-Port -TargetPort $Port)) {
    Write-Host "[4/5] Starting PostgreSQL on 127.0.0.1:$Port..."
    & (Join-Path $binDir "pg_ctl.exe") -D $dataDir -o "-h 127.0.0.1 -p $Port" -l (Join-Path $pgRoot "postgres.log") start
    if ($LASTEXITCODE -ne 0) {
        throw "pg_ctl start failed with exit code $LASTEXITCODE"
    }
    Start-Sleep -Seconds 4
}
else {
    Write-Host "[4/5] Port $Port is already accepting connections."
}

$env:PGPASSWORD = $Password
$dbList = & (Join-Path $binDir "psql.exe") -h 127.0.0.1 -p $Port -U postgres -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='$Database';"
if ($dbList -ne "1") {
    Write-Host "[5/5] Creating database '$Database'..."
    & (Join-Path $binDir "createdb.exe") -h 127.0.0.1 -p $Port -U postgres $Database
    if ($LASTEXITCODE -ne 0) {
        throw "createdb failed with exit code $LASTEXITCODE"
    }
}
else {
    Write-Host "[5/5] Database '$Database' already exists."
}

Write-Host ""
Write-Host "[OK] PostgreSQL is ready."
Write-Host "Database name: $Database"
Write-Host "Connection: postgresql://postgres:***@127.0.0.1:$Port/$Database"
Write-Host "Set DATABASE_URL in .env with your local password if it is not already configured."
