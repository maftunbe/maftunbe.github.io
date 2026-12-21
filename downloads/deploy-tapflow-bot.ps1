# TapFlow Studio 24/7 Sales Bot — 1-Command Windows VPS Auto-Installer
# Run in Windows PowerShell (as Administrator):
#   irm https://maftunbe.github.io/downloads/deploy-tapflow-bot.ps1 | iex

$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

Write-Host "`n⚡ TapFlow Studio — 24/7 VPS Bot O'rnatuvchisi" -ForegroundColor Cyan

# 1. Locate kwork\bots directory
if (Test-Path "C:\Users\Administrator\kwork\bots") {
    $KworkDir = "C:\Users\Administrator\kwork"
} elseif (Test-Path "$HOME\kwork\bots") {
    $KworkDir = "$HOME\kwork"
} else {
    $KworkDir = "C:\Users\Administrator\kwork"
}
$BotsRoot = Join-Path $KworkDir "bots"
$BotDir   = Join-Path $BotsRoot "tapflow-sales-bot"
$Runner   = Join-Path $BotsRoot "run-bot.ps1"

New-Item -ItemType Directory -Force -Path $BotDir | Out-Null

# 2. Ensure run-bot.ps1 exists
if (-not (Test-Path $Runner)) {
    $runnerCode = @'
param([Parameter(Mandatory)][string]$Dir)
$py = if (Test-Path "C:\Program Files\Python312\python.exe") { "C:\Program Files\Python312\python.exe" } else { "python" }
$log = Join-Path $Dir "bot.log"
Set-Location $Dir
while ($true) {
    "[$(Get-Date -Format s)] starting" | Out-File $log -Append -Encoding utf8
    & $py -u bot.py *>> $log
    "[$(Get-Date -Format s)] exited with $LASTEXITCODE, restarting in 10s" | Out-File $log -Append -Encoding utf8
    Start-Sleep 10
}
'@
    [System.IO.File]::WriteAllText($Runner, $runnerCode, (New-Object System.Text.UTF8Encoding($false)))
}

# 3. Download bot.py and TapFlow launch files (UTF-8 without BOM)
$BaseUrl = "https://maftunbe.github.io/downloads"
Write-Host "📥 bot.py va TapFlow fayllari yuklanmoqda..." -ForegroundColor Yellow
Invoke-WebRequest -Uri "$BaseUrl/tapflow-sales-bot.py" -OutFile (Join-Path $BotDir "bot.py") -UseBasicParsing
Invoke-WebRequest -Uri "$BaseUrl/tapflow-launch-kit.md" -OutFile (Join-Path $KworkDir "tapflow-launch-kit.md") -UseBasicParsing
Invoke-WebRequest -Uri "$BaseUrl/tapflow-leads-crm.csv" -OutFile (Join-Path $KworkDir "tapflow-leads-crm.csv") -UseBasicParsing

# 4. Configure .env securely on VPS (UTF-8 without BOM!)
$EnvPath = Join-Path $BotDir ".env"
$NeedToken = $true
if (Test-Path $EnvPath) {
    $existing = Get-Content $EnvPath -Raw
    if ($existing -match "BOT_TOKEN=\d+:[A-Za-z0-9_-]+") {
        $NeedToken = $false
        Write-Host "✅ Mavjud .env topildi." -ForegroundColor Green
    }
}

if ($NeedToken) {
    $tok = (Read-Host "🔑 @BotFather bergan @TapFlowStudioBot TOKEN ni joylang (Paste) va Enter bosing").Trim()
    if (-not $tok) {
        throw "BOT_TOKEN kiritilmadi! Qaytadan ishga tushirib tokenni kiriting."
    }
    $adm = (Read-Host "🆔 Shaxsiy Telegram ID raqamingiz (ixtiyoriy — bo'sh qoldirib Enter bossangiz ham @maftunbek_dev avtomatik ulanadi)").Trim()
    $envText = "BOT_TOKEN=$tok`nADMIN_ID=$adm`nOWNER_HANDLE=@maftunbek_dev`nPORTFOLIO_URL=https://maftunbe.github.io`n"
    [System.IO.File]::WriteAllText($EnvPath, $envText, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host "✅ .env xavfsiz saqlandi ($EnvPath)" -ForegroundColor Green
}

# 5. Check Python dependencies (aiogram + python-dotenv)
$PyExe = if (Test-Path "C:\Program Files\Python312\python.exe") { "C:\Program Files\Python312\python.exe" } else { "python" }
& $PyExe -c "import aiogram, dotenv" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "📦 aiogram va python-dotenv o'rnatilmoqda..." -ForegroundColor Yellow
    & $PyExe -m pip install --quiet aiogram python-dotenv
}

# 6. Register & start 24/7 Windows Scheduled Task
$TaskName = "Bot-tapflow-sales-bot"
Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like "*tapflow-sales-bot*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

$Action   = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$Runner`" -Dir `"$BotDir`""
$Trigger  = New-ScheduledTaskTrigger -AtStartup
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -User "SYSTEM" -RunLevel Highest -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName

Write-Host "⏳ Bot ishga tushirilmoqda (4 soniya)..." -ForegroundColor Yellow
Start-Sleep -Seconds 4

$LogFile = Join-Path $BotDir "bot.log"
if (Test-Path $LogFile) {
    Write-Host "`n--- bot.log oxirgi qatorlari ---" -ForegroundColor DarkCyan
    Get-Content $LogFile -Tail 8
}
Write-Host "`n🎉 TAYYOR! @TapFlowStudioBot endi Windows VPS'ingizda 24/7 uzluksiz ishlayapti!" -ForegroundColor Green
Write-Host "📂 Papka: $BotDir`n" -ForegroundColor Gray
