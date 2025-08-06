@echo off
echo ===============================================
echo TikTok Shop 7月数据分析仪表盘启动脚本
echo ===============================================
echo.

cd /d "%~dp0.."

echo 正在检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python环境，请先安装Python
    pause
    exit /b 1
)

echo 正在检查依赖包...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖包...
    pip install -r core_analysis_modules/requirements.txt
    if errorlevel 1 (
        echo 错误: 依赖包安装失败
        pause
        exit /b 1
    )
)

echo 正在检查数据文件...
if not exist "data\new.xlsx" (
    echo 警告: 未找到 data\new.xlsx
)
if not exist "data\old.xlsx" (
    echo 警告: 未找到 data\old.xlsx
)

echo.
echo 启动仪表盘...
echo 请在浏览器中访问显示的URL（通常是 http://localhost:8501）
echo 按 Ctrl+C 停止服务
echo.

streamlit run core_analysis_modules/july_dashboard.py --server.port 8501 --server.address localhost

pause 