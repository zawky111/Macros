@echo off
cd /d "%~dp0"
echo ========================================
echo   Macro Manager Pro - Установка
echo ========================================
echo.
echo Устанавливаем зависимости...
echo.

pip install -r requirements.txt

echo.
echo ========================================
echo   Установка завершена!
echo ========================================
echo.
echo Для запуска используйте: run.bat
echo.
pause
