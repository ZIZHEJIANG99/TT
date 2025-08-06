#!/bin/bash

# TikTok Shop 7月数据分析仪表盘启动脚本 (Linux/Mac)

echo "==============================================="
echo "TikTok Shop 7月数据分析仪表盘启动脚本"
echo "==============================================="
echo

# 切换到项目根目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
PROJECT_ROOT="$( dirname "$SCRIPT_DIR" )"
cd "$PROJECT_ROOT"

echo "当前工作目录: $(pwd)"

# 检查Python环境
echo "正在检查Python环境..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
    echo "✓ 找到Python3: $(python3 --version)"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
    echo "✓ 找到Python: $(python --version)"
else
    echo "✗ 错误: 未找到Python环境，请先安装Python"
    exit 1
fi

# 检查pip
echo "正在检查pip..."
if command -v pip3 &> /dev/null; then
    PIP_CMD="pip3"
elif command -v pip &> /dev/null; then
    PIP_CMD="pip"
else
    echo "✗ 错误: 未找到pip，请先安装pip"
    exit 1
fi

# 检查依赖包
echo "正在检查依赖包..."
if ! $PIP_CMD show streamlit &> /dev/null; then
    echo "正在安装依赖包..."
    $PIP_CMD install -r core_analysis_modules/requirements.txt
    if [ $? -ne 0 ]; then
        echo "✗ 错误: 依赖包安装失败"
        exit 1
    fi
fi
echo "✓ 依赖包检查完成"

# 检查数据文件
echo "正在检查数据文件..."
DATA_FILES=("data/new.xlsx" "data/old.xlsx" "data/USPS 7-25.xlsx")
for file in "${DATA_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "✓ 找到: $file"
    else
        echo "⚠ 警告: 未找到 $file"
    fi
done

# 检查佣金文件
COMMISSION_COUNT=$(find data -name "creator_order_all_*.xlsx" 2>/dev/null | wc -l)
if [ "$COMMISSION_COUNT" -gt 0 ]; then
    echo "✓ 找到 $COMMISSION_COUNT 个佣金文件"
else
    echo "⚠ 警告: 未找到佣金文件 (creator_order_all_*.xlsx)"
fi

echo
echo "启动仪表盘..."
echo "请在浏览器中访问显示的URL（通常是 http://localhost:8501）"
echo "按 Ctrl+C 停止服务"
echo

# 启动Streamlit
if command -v streamlit &> /dev/null; then
    streamlit run core_analysis_modules/july_dashboard.py --server.port 8501 --server.address localhost
else
    $PYTHON_CMD -m streamlit run core_analysis_modules/july_dashboard.py --server.port 8501 --server.address localhost
fi 