@echo off
setlocal
cd /d "%~dp0apps\api"
set "PYTHONPATH=%~dp0..\build_resume\vendor;%PYTHONPATH%"
python -m uvicorn paperbloom_api.main:create_app --factory --host 127.0.0.1 --port 8787
