Set objShell = CreateObject("WScript.Shell")
appDir = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)

objShell.Run """" & appDir & "\venv\Scripts\pythonw.exe"" """ & appDir & "\app.py""", 0, False
WScript.Sleep 1500
objShell.Run """C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"" --app=http://127.0.0.1:5000 --window-size=480,860", 1, False
