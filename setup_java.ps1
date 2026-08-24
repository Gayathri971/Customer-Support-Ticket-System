# Self-contained Java & Maven setup script for Windows PowerShell
$ErrorActionPreference = "Stop"

$toolsDir = Join-Path $PSScriptRoot ".tools"
if (-not (Test-Path $toolsDir)) {
    New-Item -ItemType Directory -Path $toolsDir | Out-Null
}

$jdkDest = Join-Path $toolsDir "jdk-17"
$mvnDest = Join-Path $toolsDir "maven"

# 1. Download and extract OpenJDK 17
if (-not (Test-Path $jdkDest)) {
    Write-Host "Downloading OpenJDK 17..." -ForegroundColor Cyan
    $jdkUrl = "https://github.com/adoptium/temurin17-binaries/releases/download/jdk-17.0.12%2B7/OpenJDK17U-jdk_x64_windows_hotspot_17.0.12_7.zip"
    $jdkZip = Join-Path $toolsDir "openjdk17.zip"
    
    # Download
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $jdkUrl -OutFile $jdkZip
    
    Write-Host "Extracting OpenJDK 17..." -ForegroundColor Cyan
    # Extract to a temp folder first
    $tempExtract = Join-Path $toolsDir "temp_jdk"
    Expand-Archive -Path $jdkZip -DestinationPath $tempExtract
    
    # Locate the inner folder (e.g., jdk-17.0.12+7)
    $innerFolder = Get-ChildItem -Path $tempExtract -Directory | Select-Object -First 1
    Move-Item -Path $innerFolder.FullName -Destination $jdkDest
    
    # Clean up
    Remove-Item -Path $tempExtract -Recurse -Force
    Remove-Item -Path $jdkZip -Force
    Write-Host "OpenJDK 17 setup completed successfully!" -ForegroundColor Green
} else {
    Write-Host "OpenJDK 17 is already configured." -ForegroundColor Green
}

# 2. Download and extract Maven
if (-not (Test-Path $mvnDest)) {
    Write-Host "Downloading Apache Maven..." -ForegroundColor Cyan
    $mvnUrl = "https://archive.apache.org/dist/maven/maven-3/3.9.6/binaries/apache-maven-3.9.6-bin.zip"
    $mvnZip = Join-Path $toolsDir "maven.zip"
    
    # Download
    Invoke-WebRequest -Uri $mvnUrl -OutFile $mvnZip
    
    Write-Host "Extracting Apache Maven..." -ForegroundColor Cyan
    # Extract to a temp folder first
    $tempExtract = Join-Path $toolsDir "temp_mvn"
    Expand-Archive -Path $mvnZip -DestinationPath $tempExtract
    
    # Locate the inner folder (e.g., apache-maven-3.9.6)
    $innerFolder = Get-ChildItem -Path $tempExtract -Directory | Select-Object -First 1
    Move-Item -Path $innerFolder.FullName -Destination $mvnDest
    
    # Clean up
    Remove-Item -Path $tempExtract -Recurse -Force
    Remove-Item -Path $mvnZip -Force
    Write-Host "Apache Maven setup completed successfully!" -ForegroundColor Green
} else {
    Write-Host "Apache Maven is already configured." -ForegroundColor Green
}

Write-Host "Environment preparation completed!" -ForegroundColor Green
