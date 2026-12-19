@echo off
cd /d "%~dp0"
py -3 start_menu.py
if errorlevel 1 pause
