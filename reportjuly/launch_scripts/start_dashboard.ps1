# TikTok Shop 7月数据分析仪表盘启动脚本 (PowerShell)

Write-Host "===============================================" -ForegroundColor Green
Write-Host "TikTok Shop 7月数据分析仪表盘启动脚本" -ForegroundColor Green  
Write-Host "===============================================" -ForegroundColor Green
Write-Host ""

# 切换到项目根目录
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptPath
Set-Location $projectRoot

Write-Host "当前工作目录: $pwd" -ForegroundColor Yellow

# 检查Python环境
Write-Host "正在检查Python环境..." -ForegroundColor Cyan
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python版本: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ 错误: 未找到Python环境，请先安装Python" -ForegroundColor Red
    Read-Host "按任意键退出"
    exit 1
}

# 检查依赖包
Write-Host "正在检查依赖包..." -ForegroundColor Cyan
try {
    $streamlitCheck = pip show streamlit 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "正在安装依赖包..." -ForegroundColor Yellow
        pip install -r core_analysis_modules/requirements.txt
        if ($LASTEXITCODE -ne 0) {
            Write-Host "✗ 错误: 依赖包安装失败" -ForegroundColor Red
            Read-Host "按任意键退出"
            exit 1
        }
    }
    Write-Host "✓ 依赖包检查完成" -ForegroundColor Green
} catch {
    Write-Host "✗ 依赖包检查失败" -ForegroundColor Red
}

# 检查数据文件
Write-Host "正在检查数据文件..." -ForegroundColor Cyan
$dataFiles = @("data\new.xlsx", "data\old.xlsx", "data\USPS 7-25.xlsx")
foreach ($file in $dataFiles) {
    if (Test-Path $file) {
        Write-Host "✓ 找到: $file" -ForegroundColor Green
    } else {
        Write-Host "⚠ 警告: 未找到 $file" -ForegroundColor Yellow
    }
}

# 检查佣金文件
$commissionFiles = Get-ChildItem -Path "data" -Filter "creator_order_all_*.xlsx" -ErrorAction SilentlyContinue
if ($commissionFiles.Count -gt 0) {
    Write-Host "✓ 找到 $($commissionFiles.Count) 个佣金文件" -ForegroundColor Green
} else {
    Write-Host "⚠ 警告: 未找到佣金文件 (creator_order_all_*.xlsx)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "启动仪表盘..." -ForegroundColor Green
Write-Host "请在浏览器中访问显示的URL（通常是 http://localhost:8501）" -ForegroundColor Cyan
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Cyan
Write-Host ""

# 启动Streamlit
try {
    streamlit run core_analysis_modules/july_dashboard.py --server.port 8501 --server.address localhost
} catch {
    Write-Host "✗ 启动失败: $_" -ForegroundColor Red
    Read-Host "按任意键退出"
} 