@echo off
setlocal
pushd "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv
    if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -c "import pygame, qiskit" >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install .
    if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m quest
if errorlevel 1 goto failed
popd
exit /b 0
:failed
echo Check your Python installation and see README.md for manual setup.
popd
pause
exit /b 1
