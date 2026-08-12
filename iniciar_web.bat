@echo off
echo ===================================================
echo Iniciando Servidor Web do EletroArte...
echo ===================================================
echo.
cd web
start http://localhost:3000
npm run dev
