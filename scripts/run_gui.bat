@echo off
REM Lanzador para la app Streamlit en Windows
REM Este script crea un virtualenv (.venv) si no existe, instala dependencias
REM la primera vez y arranca la app en el navegador sin requerir que el usuario abra una terminal.

SETLOCAL
REM Mover al directorio donde está este .bat
cd /d "%~dp0"
set VENV_DIR=%~dp0.venv
set VENV_PY=%VENV_DIR%\Scripts\python.exe
set MARKER=%VENV_DIR%\.venv_initialized
set LOGFILE=%~dp0streamlit.log
set APP=%~dp0app_streamlit.py

REM Crear virtualenv si no existe
IF NOT EXIST "%VENV_PY%" (
  echo Creando entorno virtual (.venv)...
  where py >nul 2>nul
  IF %ERRORLEVEL% EQU 0 (
    py -3 -m venv "%VENV_DIR%"
  ) ELSE (
    where python >nul 2>nul
    IF %ERRORLEVEL% EQU 0 (
      python -m venv "%VENV_DIR%"
    ) ELSE (
      echo No se encontro Python ni el lanzador py. Instale Python o habilite el ejecutable py.
      pause
      EXIT /B 1
    )
  )
  IF ERRORLEVEL 1 (
    echo Error creando el virtualenv.
    pause
    EXIT /B 1
  )
)

REM Usar el python del venv para instalar dependencias si es la primera vez
IF NOT EXIST "%MARKER%" (
  echo Instalando dependencias (esto puede tardar)...
  rem Para la primera ejecución, delegamos al lanzador de depuración visible
  echo Primera ejecución: abriremos la ventana de depuración para instalar dependencias y mostrar logs.
  start "Streamlit - Debug" cmd /k "%~dp0run_gui_debug.bat"
  EXIT /B 0
)

REM Ejecutar Streamlit en una ventana CMD minimizada y redirigir salida a log
echo Iniciando Streamlit (logs en %LOGFILE%)...

if exist "%VENV_PY%" (
  rem Ejecutar en ventana minimizada y guardar stdout/stderr
  start "Streamlit" /min cmd /c ""%VENV_PY%" -m streamlit run "%APP%" --server.headless true > "%LOGFILE%" 2>&1"
) else (
  echo No se encuentra %VENV_PY%. Asegurate que el virtualenv fue creado.
  pause
  EXIT /B 1
)

REM Esperar hasta 30 segundos a que el servidor responda y abrir el navegador de forma fiable
powershell -NoProfile -WindowStyle Hidden -Command "$ok = $false; for ($i = 0; $i -lt 30; $i++) { try { Invoke-WebRequest -Uri 'http://localhost:8501' -UseBasicParsing -TimeoutSec 2 | Out-Null; $ok = $true; break } catch { Start-Sleep -Seconds 1 } }; Start-Process 'http://localhost:8501'"
IF ERRORLEVEL 1 (
  echo No se pudo abrir el navegador automaticamente. Abriendo log para diagnóstico...
  start notepad "%LOGFILE%"
)

ENDLOCAL
