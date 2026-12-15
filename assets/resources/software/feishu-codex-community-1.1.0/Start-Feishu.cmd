@echo off
if not exist "%~dp0work\feishu-venv\Scripts\python.exe" (
  echo Install first: py -3.13 bootstrap.py install
  exit /b 1
)
"%~dp0work\feishu-venv\Scripts\python.exe" -u "%~dp0outputs\feishu-codex\community_launch.py" %*
exit /b %errorlevel%
