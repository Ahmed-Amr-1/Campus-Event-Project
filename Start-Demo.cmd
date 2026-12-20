@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3 -m venv .venv
if not exist .venv\Scripts\python.exe goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe deployment\demo.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Check Python, package access and MySQL Server 8.0. See RUN.md.
pause
