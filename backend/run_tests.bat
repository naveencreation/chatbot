@echo off
cd %~dp0
..\.venv\Scripts\python.exe -m pytest tests/unit/test_services.py -v > test_output.txt 2>&1
