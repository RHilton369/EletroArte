@echo off
echo ===================================================
echo Encerrando Servidor EletroArte (Porta 3000)...
echo ===================================================
echo.

FOR /F "tokens=5" %%T IN ('netstat -ano ^| findstr :3000') DO (
    IF NOT "%%T"=="0" (
        echo Encerrando processo Node.js (PID: %%T)...
        taskkill /F /PID %%T >nul 2>&1
    )
)

echo.
echo Servidor encerrado com sucesso!
pause
