@echo off
setlocal
title Herramientas DIGSI 4 a DIGSI 5
cd /d "%~dp0"

rem --- 1. Python disponible
where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] No se encontro Python. Instala Python 3.11 o superior desde https://www.python.org
    echo         y marca la opcion "Add python.exe to PATH".
    pause
    exit /b 1
)

rem --- 2. Entorno virtual (solo la primera vez)
if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual por primera vez...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
)

rem --- 3. Dependencias: se instalan si es la primera vez o si cambio requirements.txt
fc /b requirements.txt ".venv\requirements.instalado" >nul 2>nul
if errorlevel 1 (
    echo Instalando o actualizando dependencias...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip -q
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt -q
    if errorlevel 1 (
        echo [ERROR] Fallo la instalacion de dependencias. Revisa tu conexion a internet.
        pause
        exit /b 1
    )
    copy /y requirements.txt ".venv\requirements.instalado" >nul
)

rem --- 4. Claves de IA (opcional): se leen del archivo .env de esta carpeta
rem     GOOGLE_API_KEY (y GOOGLE_API_KEY_2, _3, ... de respaldo: se rotan al agotar la cuota diaria)
rem     MISTRAL_API_KEY (proveedor alternativo, PLANOS_IA=mistral)
rem     Sin planos ni claves la migracion igual funciona: toma todo del .dex.
if not exist ".env" (
    echo [AVISO] No hay archivo .env: la lectura de planos con IA no estara disponible.
    echo         Crea .env con:  GOOGLE_API_KEY=...  ^(y opcional GOOGLE_API_KEY_2=..., MISTRAL_API_KEY=...^)
) else (
    set /a NCLAVES=0
    for /f "delims==" %%K in ('findstr /r /b /c:"GOOGLE_API_KEY" /c:"GEMINI_API_KEY" ".env"') do set /a NCLAVES+=1
    call echo Claves de Gemini configuradas: %%NCLAVES%%
)

rem --- 5. Puerto libre (si la app ya esta abierta, solo se abre el navegador)
netstat -ano | findstr /r /c:":8501 .*LISTENING" >nul
if not errorlevel 1 (
    echo La app ya esta en ejecucion. Abriendo http://localhost:8501 ...
    start "" http://localhost:8501
    exit /b 0
)

rem --- 6. Iniciar la app (se abre en el navegador; cerrar esta ventana detiene la app)
echo.
echo Iniciando la app en http://localhost:8501 ...
echo Cada migracion o comparacion queda en: %CD%\trabajos
echo Para detenerla, cierra esta ventana o presiona Ctrl+C.
echo.
".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501 --browser.gatherUsageStats false
pause
