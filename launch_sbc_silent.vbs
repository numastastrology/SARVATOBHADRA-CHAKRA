Set WshShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

' Get the directory where this script is located
strScriptPath = objFSO.GetParentFolderName(WScript.ScriptFullName)
strBatchFile = strScriptPath & "\start_sbc.bat"

' Run the batch file hidden (0 = hidden window, True = wait for it to finish starting)
WshShell.Run """" & strBatchFile & """", 0, False

' Optional: Wait a moment and then open the browser
WScript.Sleep 3000

' Open the default browser to localhost:9000
WshShell.Run "http://localhost:9000", 1, False
