@echo off
if not exist "%~dp0work\feishu-venv\Scripts\python.exe" (
  echo Python environment missing. Run: py -3.13 setup.py install
  exit /b 1
)
"%~dp0work\feishu-venv\Scripts\python.exe" -u "%~dp0outputs\feishu-codex\launch.py" %*
exit /b %errorlevel%
