# Spring Boot project execution helper script
$ErrorActionPreference = "Stop"

$toolsDir = Join-Path $PSScriptRoot ".tools"
$jdkDest = Join-Path $toolsDir "jdk-17"
$mvnDest = Join-Path $toolsDir "maven"

# Run setup if tools are missing
if (-not (Test-Path $jdkDest) -or -not (Test-Path $mvnDest)) {
    Write-Host "Local Java environment not found. Initializing setup..." -ForegroundColor Yellow
    & (Join-Path $PSScriptRoot "setup_java.ps1")
}

# Set environment variables for the current session
$env:JAVA_HOME = $jdkDest
$env:Path = "$jdkDest\bin;$mvnDest\bin;" + $env:Path

# Check paths
Write-Host "Java Version:" -ForegroundColor Green
java -version
Write-Host "Maven Version:" -ForegroundColor Green
mvn -v

# Run the project
Write-Host "Starting Spring Boot project..." -ForegroundColor Green
mvn spring-boot:run
