# Compile, demarre Renode, lance les tests et ouvre le tableau.
Set-Location $PSScriptRoot

if (Get-NetTCPConnection -LocalPort 3456 -State Listen -ErrorAction SilentlyContinue) {
    Write-Host "Le port 3456 est deja utilise : fermez Renode puis relancez." -ForegroundColor Red
    exit 1
}

arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -O1 -g -Wall -Wextra -nostartfiles --specs=nano.specs -T stm32.ld main.c startup.c -o firmware.elf
if ($LASTEXITCODE -ne 0) { Write-Host "Echec de la compilation." -ForegroundColor Red; exit 1 }

$renode = Get-ChildItem "C:\Program Files\Renode" -Recurse -Filter renode.exe | Select-Object -First 1
if (-not $renode) { Write-Host "Renode introuvable." -ForegroundColor Red; exit 1 }

$dossier = $PSScriptRoot.Replace('\', '/')
$processus = Start-Process $renode.FullName -ArgumentList "-e `"path add @$dossier; include @banc.resc`"" -PassThru

$pret = $false
foreach ($essai in 1..60) {
    if (Get-NetTCPConnection -LocalPort 3456 -State Listen -ErrorAction SilentlyContinue) { $pret = $true; break }
    Start-Sleep -Seconds 1
}

if ($pret) {
    Start-Sleep -Seconds 2
    Remove-Item tableau.html -ErrorAction SilentlyContinue
    python test_banc.py
    if (Test-Path tableau.html) { Invoke-Item tableau.html }
} else {
    Write-Host "Renode n'a pas demarre : regardez sa fenetre." -ForegroundColor Red
}

if (-not $processus.HasExited -and $pret) { Stop-Process -Id $processus.Id }
