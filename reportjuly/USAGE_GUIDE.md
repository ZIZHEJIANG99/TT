# 📊 TikTok Shop 7月数据分析仪表盘 - 使用指南

## 🚀 快速开始

### 1. 环境要求
- **Python版本**: 3.7 或更高
- **操作系统**: Windows/Linux/macOS 均可运行
- **内存**: 建议 4GB 以上
- **硬盘**: 至少 500MB 可用空间

### 2. 数据准备
请确保以下数据文件位于 `data/` 目录下：

```
data/
├── new.xlsx                    # 新订单数据（2025年7月）
├── old.xlsx                    # 历史订单数据（2025年7月）
├── USPS 7-25.xlsx             # 运费数据（USPS运费记录）
└── creator_order_all_*.xlsx   # 佣金数据文件（TikTok达人佣金明细）
```

### 3. 启动方式

#### Windows 用户
**方式一：双击启动（推荐）**
```
双击 launch_scripts/start_dashboard.bat
```

**方式二：PowerShell启动**
```powershell
# 在项目根目录下执行
./launch_scripts/start_dashboard.ps1
```

**方式三：命令行启动**
```cmd
cd reportjuly
pip install -r core_analysis_modules/requirements.txt
streamlit run core_analysis_modules/july_dashboard.py
```

#### Linux/Mac 用户
**方式一：脚本启动（推荐）**
```bash
# 添加执行权限（仅需执行一次）
chmod +x launch_scripts/start_dashboard.sh

# 启动仪表盘
./launch_scripts/start_dashboard.sh
```

**方式二：命令行启动**
```bash
cd reportjuly
pip3 install -r core_analysis_modules/requirements.txt
streamlit run core_analysis_modules/july_dashboard.py
```

### 4. 访问仪表盘
启动成功后，浏览器会自动打开或您可以手动访问：
```
http://localhost:8501
```

---

## 📊 功能模块介绍

### 1. 📊 概览仪表盘
- **关键业绩指标**: 总销售额（GMV）、订单总数、平均客单价、净利润等
- **每日销售趋势**: 每日GMV和订单量的变化趋势图
- **SKU销售排行**: 销售额和净利润TOP 10排行榜

### 2. 📈 销售分析
- **销售指标**: 可按SKU筛选的销售数据
- **每日趋势**: 可切换显示销售额、订单数、销量、净利润等指标
- **SKU对比**: 销售额占比饼图和净利润对比柱状图

### 3. 🚚 发货分析
- **履约效率指标**: 平均履约时间、24/48小时发货率、延迟发货订单数
- **履约时间分布**: 履约时间直方图和时间段分布饼图
- **每日发货趋势**: 下单vs发货对比图

### 4. 💰 物流成本分析
- **物流成本概览**: 总运费支出、运费占收入比、平均单件运费
- **SKU运费分析**: SKU运费排行和运费率对比
- **运费分布**: 运费分布直方图和区间分析
- **异常订单**: 自动识别异常高运费订单

### 5. 📊 P&L 损益分析
- **利润表瀑布图**: 从收入到净利润的完整利润构成
- **SKU盈亏分析**: 盈利/亏损SKU排行和分布
- **利润率分析**: 收入vs净利润散点图和利润率分布

### 6. 🎁 Free Sample 分析
- **样品营销概览**: 免费样品订单数、成本、ROI等指标
- **成本构成**: 样品成本构成分析（商品成本 vs 运费成本）
- **SKU样品分析**: 各SKU样品成本排行和数量分布
- **转化效果**: 整体转化率、获客成本(CAC)、LTV/CAC比值

### 7. 🎨 产品业务视图
- **业务洞察**: 产品总数、分类数、盈利/亏损产品统计
- **产品分类**: 各分类收入占比和利润对比
- **产品排行**: 收入和利润TOP 10产品
- **产品矩阵**: 收入-利润散点图分析

### 8. 📋 数据报告下载
- **订单明细**: 包含所有计算字段的完整订单数据CSV
- **SKU汇总**: SKU级别销售和利润汇总CSV
- **业务视图报告**: 完整的Excel报告（包含多个工作表）

---

## ⚙️ 配置说明

### SKU成本配置
如需修改SKU成本，请编辑 `core_analysis_modules/july_analysis.py` 中的 `sku_costs` 字典：

```python
self.sku_costs = {
    'FB0201-04': 10.00,    # 修改对应SKU的成本
    'FG0660-01': 3.96,
    # 添加新的SKU成本...
}
```

### 平台费率配置
修改 `core_analysis_modules/july_analysis.py` 中的平台费率：

```python
self.platform_fee_rate = 0.06  # 修改为实际费率（如6% = 0.06）
```

---

## 🔧 故障排除

### 常见问题

**Q1: 启动时提示"未找到Python环境"**
- **解决方案**: 请先安装Python 3.7或更高版本，并确保已添加到系统PATH

**Q2: 依赖包安装失败**
- **解决方案**: 
  ```bash
  # 尝试手动安装
  pip install --upgrade pip
  pip install streamlit pandas numpy plotly openpyxl
  ```

**Q3: 数据加载失败**
- **解决方案**: 
  - 检查数据文件是否存在于 `data/` 目录下
  - 确认文件名称与代码中一致
  - 检查Excel文件是否损坏

**Q4: 图表显示异常**
- **解决方案**: 
  - 刷新浏览器页面
  - 清除浏览器缓存
  - 尝试使用不同浏览器

**Q5: 端口占用错误**
- **解决方案**: 
  ```bash
  # 使用不同端口启动
  streamlit run core_analysis_modules/july_dashboard.py --server.port 8502
  ```

### 数据匹配率低的说明
- **运费匹配率**: 约89.3%，未匹配订单运费设为0
- **佣金匹配率**: 约45.8%，未匹配订单说明不是达人推广销售
- 这是正常现象，不影响分析结果

---

## 📝 更新日志

### v1.0.0 (2025-08-05)
- ✅ 完成完整数据分析引擎
- ✅ 实现8大功能模块
- ✅ 支持Free Sample营销分析
- ✅ 添加产品业务视图
- ✅ 一键启动脚本
- ✅ 数据导出功能

---

## 📞 技术支持

如遇到技术问题，请检查：
1. Python版本是否符合要求
2. 数据文件是否完整
3. 网络连接是否正常
4. 系统权限是否充足

**提示**: 建议在虚拟环境中运行，避免包冲突：
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r core_analysis_modules/requirements.txt
``` 