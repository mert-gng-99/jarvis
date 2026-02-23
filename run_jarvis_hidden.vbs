Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\mertp\jarvis"
WshShell.Run chr(34) & "C:\Users\mertp\jarvis\venv\Scripts\pythonw.exe" & chr(34) & " " & chr(34) & "C:\Users\mertp\jarvis\main.py" & chr(34), 0
Set WshShell = Nothing
