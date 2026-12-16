Set shell = CreateObject("WScript.Shell")
shell.CurrentDirectory = "C:\Users\cc\Downloads\Aria"
shell.Run "cmd /c for /f ""tokens=5"" %a in ('netstat -aon ^| findstr :7860 ^| findstr LISTENING') do taskkill /f /pid %a", 0, True
shell.Run """" & shell.CurrentDirectory & "\.venv\Scripts\pythonw.exe"" app_janela.py", 0, False