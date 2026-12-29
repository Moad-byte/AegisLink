@echo off
setlocal
cd /d "%~dp0"
set "PYC=py -3"
py -3 -c "import tkinter,sys;assert sys.version_info >= (3,9)" >nul 2>&1
if errorlevel 1 set "PYC=python"
%PYC% -c "import tkinter,sys;assert sys.version_info >= (3,9)" >nul 2>&1
if errorlevel 1 (
 echo Install Python 3.9 or newer with Tcl/Tk from https://www.python.org/downloads/windows/
 pause
 exit /b 1
)
%PYC% -m unittest discover -s tests -v
pause
