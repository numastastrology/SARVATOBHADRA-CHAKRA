# PowerShell script to create a desktop shortcut for SBC launcher
$WshShell = New-Object -ComObject WScript.Shell
$DesktopPath = [System.Environment]::GetFolderPath('Desktop')
$ShortcutPath = Join-Path $DesktopPath "Sarvatobhadra Chakra.lnk"

$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = "C:\Users\kanna\SARVATOBHADRA CHAKRA\launch_sbc_silent.vbs"
$Shortcut.WorkingDirectory = "C:\Users\kanna\SARVATOBHADRA CHAKRA"
$Shortcut.Description = "Launch Sarvatobhadra Chakra Application"
$Shortcut.IconLocation = "C:\Windows\System32\shell32.dll,43"  # Crystal ball-like icon
$Shortcut.Save()

Write-Host "Desktop shortcut created successfully!" -ForegroundColor Green
Write-Host "You can now double-click 'Sarvatobhadra Chakra' on your desktop to launch the app." -ForegroundColor Cyan
