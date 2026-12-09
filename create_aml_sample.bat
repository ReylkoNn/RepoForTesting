@echo off
setlocal
cd /d "%~dp0"

echo Creating an AML sample from data\aml\HI-Small_Trans.csv ...
where py >nul 2>nul
if not errorlevel 1 (
    py -3 "%~dp0make_aml_sample.py"
) else (
    python "%~dp0make_aml_sample.py"
)

echo.
echo If a Python command was not found, install Python 3 or run the script from a Python prompt.
pause
