@echo off
title Token Get Tool
echo ========================================
echo   星辰智能体 Token 获取工具
echo ========================================
echo.
echo Starting...
echo.
echo Open browser: http://127.0.0.1:9999
echo.

where python >nul 2>nul
if %errorlevel%==0 (
    python "%~dp0get_token_tool.py"
) else (
    echo Python not found in PATH. Please install Python 3.8+
    pause
    exit /b 1
)

echo.
echo Tool exited. Press any key to close.
pause >nul