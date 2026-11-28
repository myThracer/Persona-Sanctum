@echo off
cd /d "%~dp0"
python build_from_clean_slate.py
python add_formulas.py
pause
