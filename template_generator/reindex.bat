@echo off
cd /d "%~dp0"
python reindex_layout.py %*
echo.
pause
