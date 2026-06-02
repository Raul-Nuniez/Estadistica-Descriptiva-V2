Set shell = CreateObject("WScript.Shell")
Set fs = CreateObject("Scripting.FileSystemObject")
quote = Chr(34)
basePath = fs.GetParentFolderName(WScript.ScriptFullName)
venvPy = basePath & "\.venv\Scripts\python.exe"
appPath = basePath & "\app_streamlit.py"
logPath = basePath & "\streamlit.log"

If Not fs.FileExists(venvPy) Then
	shell.Popup "No se encontró el virtualenv en .venv. Ejecuta run_gui_debug.bat una vez para prepararlo.", 6, "Estadística aplicada", 48
	WScript.Quit 1
End If

command = "cmd /c " & quote & quote & venvPy & quote & " -m streamlit run " & quote & appPath & quote & " --server.headless true > " & quote & logPath & quote & " 2>&1" & quote
shell.Run command, 0, False

Set http = CreateObject("WinHttp.WinHttpRequest.5.1")
ready = False
For i = 1 To 30
	On Error Resume Next
	http.Open "GET", "http://localhost:8501", False
	http.Send
	If Err.Number = 0 Then
		If http.Status = 200 Then
			ready = True
			Exit For
		End If
	End If
	Err.Clear
	On Error GoTo 0
	WScript.Sleep 1000
Next

If ready Then
	shell.Run "http://localhost:8501", 1, False
Else
	shell.Popup "No se pudo abrir automáticamente. Revisa streamlit.log en la carpeta del proyecto.", 8, "Estadística aplicada", 48
End If
