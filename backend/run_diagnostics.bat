@echo off
cd %~dp0
..\.venv\Scripts\python.exe scripts/diagnostics.py > diagnostics_output.txt 2>&1
