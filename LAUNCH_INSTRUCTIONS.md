# Sarvatobhadra Chakra - Launch Instructions

## 🚀 Quick Start Options

You now have **THREE** ways to launch the Sarvatobhadra Chakra application:

### Option 1: Desktop Shortcut (RECOMMENDED - Easiest)
1. **Double-click** the `Sarvatobhadra Chakra` shortcut on your desktop
2. The server will start automatically in the background (no window)
3. Your browser will open to `http://localhost:9000` after 3 seconds
4. ✅ **This is the simplest method!**

### Option 2: HTML Launcher (Smart)
1. Open `SBC_Launcher.html` from your desktop
2. Click the "🚀 Launch Application" button
3. The launcher will:
   - Check if the server is already running
   - Start it automatically if needed
   - Show you a progress indicator
   - Open the app when ready

### Option 3: Manual Batch File
1. Navigate to `C:\Users\kanna\SARVATOBHADRA CHAKRA`
2. Double-click `start_sbc.bat`
3. A command window will open showing the server status
4. Manually open `http://localhost:9000` in your browser
5. Keep the command window open while using the app

## 📋 Files Created

| File | Purpose |
|------|---------|
| `start_sbc.bat` | Batch file to start the Streamlit server |
| `launch_sbc_silent.vbs` | Silent launcher (no command window) |
| `create_shortcut.ps1` | PowerShell script to create desktop shortcut |
| `SBC_Launcher.html` | Smart HTML launcher with auto-start |
| `Sarvatobhadra Chakra.lnk` | Desktop shortcut (on your Desktop) |

## 🛑 Stopping the Server

If you need to stop the server:
1. Open Task Manager (Ctrl+Shift+Esc)
2. Find "python.exe" processes
3. End the one running on port 9000
   - OR -
4. If you used the batch file, press Ctrl+C in the command window

## 🔧 Troubleshooting

**Problem: "This site can't be reached"**
- Solution: Wait 10-15 seconds for the server to fully start
- Or manually run `start_sbc.bat` and check for errors

**Problem: Port already in use**
- Solution: Another instance is running. Check Task Manager for python.exe

**Problem: Shortcut doesn't work**
- Solution: Right-click the shortcut → Properties → verify the path is correct

## 📍 Application URL
Once running, access the app at: **http://localhost:9000**

---
*Generated: 2026-02-05*
