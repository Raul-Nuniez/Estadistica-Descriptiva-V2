@echo off
REM Lanzador de depuración: muestra la salida de Streamlit en una ventana CMD
SETLOCAL
cd /d "%~dp0"

set VENV_DIR=%~dp0.venv
set VENV_PY=%~dp0.venv\Scripts\python.exe

IF NOT EXIST "%VENV_PY%" (
  echo No existe el virtualenv .venv. Creando uno...
  where py >nul 2>nul
  IF %ERRORLEVEL% EQU 0 (
    py -3 -m venv "%VENV_DIR%"
  ) ELSE (
    where python >nul 2>nul
    IF %ERRORLEVEL% EQU 0 (
      python -m venv "%VENV_DIR%"
    ) ELSE (
      echo No se encontro Python ni el lanzador py.
      pause
      EXIT /B 1
    )
  )
  IF ERRORLEVEL 1 (
    echo Error creando virtualenv. Abortando.
    pause
    EXIT /B 1
  )
)

echo Activando virtualenv y ejecutando Streamlit (modo debug)...
REM Usar el python del venv
"%VENV_PY%" -m pip install --upgrade pip setuptools wheel
"%VENV_PY%" -m pip install -r requirements.txt

echo Lanzando Streamlit. Verás logs en esta ventana.

rem Marcar inicialización completada para que el lanzador silencioso no vuelva a ejecutar debug
type nul > "%VENV_DIR%\.venv_initialized"

"%VENV_PY%" -m streamlit run "%~dp0app_streamlit.py" --server.headless true

echo Streamlit finalizó con código %ERRORLEVEL%.
pause
ENDLOCAL
