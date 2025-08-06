"""
TikTok Shop 2025年7月数据分析仪表盘
Streamlit 前端界面 - july_dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import io
import sys
from pathlib import Path

# 添加模块路径
sys.path.append(str(Path(__file__).parent))

from july_analysis import JulyDataAnalyzer, load_and_analyze_data
from business_view import ProductBusinessView

# 页面配置
st.set_page_config(
    page_title="TikTok Shop 7月数据分析仪表盘",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main {
        padding-top: 2rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        border-radius: 5px;
        padding: 10px;
        border-left: 5px solid #1f77b4;
    }
    .metric-container {
        display: flex;
        justify-content: space-between;
        margin-bottom: 20px;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    h1 {
        color: #1f77b4;
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 10px;
    }
    h2 {
        color: #2c3e50;
        margin-top: 30px;
    }
    .dataframe {
        font-size: 12px;
    }
</style>
""", unsafe_allow_html=True)

class TikTokDashboard:
    def __init__(self):
        """初始化仪表盘"""
        self.analyzer = None
        self.data = None
        self.business_view = ProductBusinessView()
        
    @st.cache_data
    def load_data(_self):
        """加载和缓存数据"""
        try:
            with st.spinner("正在加载数据，请稍候..."):
                data_path = "data"
                data, analyzer = load_and_analyze_data(data_path)
                return data, analyzer
        except Exception as e:
            st.error(f"数据加载失败: {e}")
            return None, None
    
    def format_currency(self, value):
        """格式化货币显示"""
        if pd.isna(value):
            return "$0.00"
        return f"${value:,.2f}"
    
    def format_percentage(self, value):
        """格式化百分比显示"""
        if pd.isna(value):
            return "0.0%"
        return f"{value:.1%}"
    
    def create_waterfall_chart(self, metrics):
        """创建瀑布图展示P&L"""
        categories = ['收入', '商品成本', '运费', '佣金', '平台费', '净利润']
        values = [
            metrics.get('total_revenue', 0),
            -metrics.get('total_cogs', 0),
            -metrics.get('total_shipping', 0),
            -metrics.get('total_commission', 0),
            -metrics.get('total_platform_fee', 0),
            metrics.get('total_net_profit', 0)
        ]
        
        fig = go.Figure(go.Waterfall(
            name="P&L分析",
            orientation="v",
            measure=["absolute", "relative", "relative", "relative", "relative", "total"],
            x=categories,
            textposition="outside",
            text=[self.format_currency(v) for v in values],
            y=values,
            connector={"line": {"color": "rgb(63, 63, 63)"}},
            increasing={"marker": {"color": "green"}},
            decreasing={"marker": {"color": "red"}},
            totals={"marker": {"color": "blue"}}
        ))
        
        fig.update_layout(
            title="利润表瀑布图",
            showlegend=False,
            height=500
        )
        
        return fig
    
    def display_overview_dashboard(self):
        """显示概览仪表盘"""
        st.title("📊 TikTok Shop 7月数据概览")
        
        if self.data is None:
            st.warning("请先加载数据")
            return
        
        # 日期筛选器
        # 固定分析时间范围：7.1-7.25
        import datetime
        start_date = datetime.date(2025, 7, 1)
        end_date = datetime.date(2025, 7, 25)
        
        # 显示固定的分析时间范围
        st.info(f"📅 分析时间范围：{start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}")
        
        # 获取汇总指标
        metrics = self.analyzer.get_summary_metrics(start_date, end_date)
        
        # 关键指标展示
        st.subheader("📈 关键业绩指标")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="总销售额 (GMV)",
                value=self.format_currency(metrics.get('total_revenue', 0)),
                delta=None
            )
        
        with col2:
            st.metric(
                label="订单总数",
                value=f"{metrics.get('total_orders', 0):,}",
                delta=None
            )
        
        with col3:
            st.metric(
                label="平均订单金额",
                value=self.format_currency(metrics.get('avg_order_value', 0)),
                delta=None
            )
        
        with col4:
            st.metric(
                label="净利润",
                value=self.format_currency(metrics.get('total_net_profit', 0)),
                delta=f"利润率: {self.format_percentage(metrics.get('net_margin', 0))}"
            )
        
        # 第二行指标
        col5, col6, col7, col8 = st.columns(4)
        
        with col5:
            st.metric(
                label="总销量",
                value=f"{metrics.get('total_quantity', 0):,}",
                delta=None
            )
        
        with col6:
            st.metric(
                label="免费样品订单",
                value=f"{metrics.get('free_sample_orders', 0):,}",
                delta=f"占比: {self.format_percentage(metrics.get('free_sample_rate', 0))}"
            )
        
        with col7:
            st.metric(
                label="毛利润",
                value=self.format_currency(metrics.get('total_gross_profit', 0)),
                delta=f"毛利率: {self.format_percentage(metrics.get('gross_margin', 0))}"
            )
        
        with col8:
            st.metric(
                label="营销成本",
                value=self.format_currency(metrics.get('free_sample_cost', 0)),
                delta=None
            )
        
        # 趋势图表
        daily_trends = self.analyzer.get_daily_trends()
        if not daily_trends.empty:
            st.subheader("📈 每日销售趋势")
            
            # 创建双轴图表
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            
            # 添加收入折线
            fig.add_trace(
                go.Scatter(
                    x=daily_trends['Date'],
                    y=daily_trends['Revenue'],
                    mode='lines+markers',
                    name='每日收入',
                    line=dict(color='blue', width=3)
                ),
                secondary_y=False
            )
            
            # 添加订单量柱状图
            fig.add_trace(
                go.Bar(
                    x=daily_trends['Date'],
                    y=daily_trends['Orders'],
                    name='每日订单数',
                    opacity=0.7,
                    marker_color='lightblue'
                ),
                secondary_y=True
            )
            
            # 设置轴标签
            fig.update_xaxes(title_text="日期")
            fig.update_yaxes(title_text="收入 ($)", secondary_y=False)
            fig.update_yaxes(title_text="订单数", secondary_y=True)
            
            fig.update_layout(
                title="每日销售额与订单量趋势",
                hovermode='x unified',
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # SKU销售排行
        sku_summary = self.analyzer.get_sku_summary()
        if not sku_summary.empty:
            st.subheader("🏆 TOP SKU 销售排行")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**销售额TOP 10**")
                top_revenue = sku_summary.nlargest(10, 'Revenue')[['Seller SKU', 'Product Name', 'Revenue', 'Quantity']]
                top_revenue['Revenue'] = top_revenue['Revenue'].apply(self.format_currency)
                st.dataframe(top_revenue, use_container_width=True, hide_index=True)
            
            with col2:
                st.write("**净利润TOP 10**")
                top_profit = sku_summary.nlargest(10, 'Net_Profit')[['Seller SKU', 'Product Name', 'Net_Profit', 'Net_Margin']]
                top_profit['Net_Profit'] = top_profit['Net_Profit'].apply(self.format_currency)
                top_profit['Net_Margin'] = top_profit['Net_Margin'].apply(self.format_percentage)
                st.dataframe(top_profit, use_container_width=True, hide_index=True)
    
    def display_sales_analysis(self):
        """显示销售分析页面"""
        st.title("📈 销售深度分析")
        
        if self.data is None:
            st.warning("请先加载数据")
            return
        
        # SKU筛选器
        if 'Seller SKU' in self.data.columns:
            all_skus = ['全部'] + sorted(self.data['Seller SKU'].unique().tolist())
            selected_sku = st.selectbox("选择SKU", all_skus)
            
            if selected_sku != '全部':
                filtered_data = self.data[self.data['Seller SKU'] == selected_sku]
            else:
                filtered_data = self.data
        else:
            filtered_data = self.data
        
        # 销售指标卡片
        col1, col2, col3 = st.columns(3)
        
        total_revenue = filtered_data['Revenue'].sum() if 'Revenue' in filtered_data.columns else 0
        total_orders = filtered_data['Order ID'].nunique() if 'Order ID' in filtered_data.columns else len(filtered_data)
        total_quantity = filtered_data['Quantity'].sum() if 'Quantity' in filtered_data.columns else 0
        
        with col1:
            st.metric("筛选后销售额", self.format_currency(total_revenue))
        with col2:
            st.metric("筛选后订单数", f"{total_orders:,}")
        with col3:
            st.metric("筛选后销量", f"{total_quantity:,}")
        
        # 每日趋势详细分析
        if 'Created Time' in filtered_data.columns:
            st.subheader("每日销售详细趋势")
            
            daily_data = filtered_data.copy()
            daily_data['Date'] = pd.to_datetime(daily_data['Created Time']).dt.date
            
            daily_summary = daily_data.groupby('Date').agg({
                'Order ID': 'nunique',
                'Revenue': 'sum',
                'Quantity': 'sum',
                'Net_Profit': 'sum'
            }).reset_index()
            
            # 指标选择器
            metric_options = {
                'Revenue': '销售额',
                'Order ID': '订单数',
                'Quantity': '销量',
                'Net_Profit': '净利润'
            }
            
            selected_metric = st.selectbox("选择显示指标", list(metric_options.keys()), format_func=lambda x: metric_options[x])
            
            fig = px.line(
                daily_summary,
                x='Date',
                y=selected_metric,
                title=f"每日{metric_options[selected_metric]}趋势",
                markers=True
            )
            
            fig.update_layout(height=400, xaxis_title="日期", yaxis_title=metric_options[selected_metric])
            st.plotly_chart(fig, use_container_width=True)
        
        # SKU对比分析
        st.subheader("SKU对比分析")
        
        if 'Seller SKU' not in filtered_data.columns:
            st.warning(f"未找到 'Seller SKU' 字段，无法进行SKU对比分析。可用字段: {list(filtered_data.columns)}")
            return
        
        # 动态构建聚合字典
        agg_dict = {}
        if 'Revenue' in filtered_data.columns:
            agg_dict['Revenue'] = 'sum'
        if 'Quantity' in filtered_data.columns:
            agg_dict['Quantity'] = 'sum'
        if 'Net_Profit' in filtered_data.columns:
            agg_dict['Net_Profit'] = 'sum'
        
        if not agg_dict:
            st.warning("没有找到可用于聚合的字段")
            return
        
        sku_summary = filtered_data.groupby('Seller SKU').agg(agg_dict).reset_index()
        
        if len(sku_summary) > 1:
            col1, col2 = st.columns(2)
            
            with col1:
                # 销售额饼图
                fig_pie = px.pie(
                    sku_summary,
                    values='Revenue',
                    names='Seller SKU',
                    title="SKU销售额占比"
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # 净利润柱状图
                fig_bar = px.bar(
                    sku_summary.sort_values('Net_Profit', ascending=True),
                    x='Net_Profit',
                    y='Seller SKU',
                    orientation='h',
                    title="SKU净利润对比",
                    color='Net_Profit',
                    color_continuous_scale='RdYlGn'
                )
                st.plotly_chart(fig_bar, use_container_width=True)
    
    def display_shipping_analysis(self):
        """显示发货分析页面"""
        st.title("🚚 发货效率分析")
        
        if self.data is None:
            st.warning("请先加载数据")
            return
        
        # 检查必要字段
        required_cols = ['Created Time', 'RTS Time']
        missing_cols = [col for col in required_cols if col not in self.data.columns]
        
        if missing_cols:
            st.error(f"缺少必要字段: {', '.join(missing_cols)}")
            return
        
        # 计算履约时间
        shipping_data = self.data.copy()
        shipping_data['Created Time'] = pd.to_datetime(shipping_data['Created Time'])
        shipping_data['RTS Time'] = pd.to_datetime(shipping_data['RTS Time'])
        
        # 筛选有效数据
        valid_shipping = shipping_data.dropna(subset=['Created Time', 'RTS Time'])
        valid_shipping = valid_shipping[valid_shipping['RTS Time'] >= valid_shipping['Created Time']]
        
        if valid_shipping.empty:
            st.warning("没有有效的发货时间数据")
            return
        
        # 计算履约时间（小时）
        valid_shipping['Fulfillment_Hours'] = (
            valid_shipping['RTS Time'] - valid_shipping['Created Time']
        ).dt.total_seconds() / 3600
        
        # 履约指标
        avg_fulfillment = valid_shipping['Fulfillment_Hours'].mean()
        orders_24h = (valid_shipping['Fulfillment_Hours'] <= 24).sum()
        orders_48h = (valid_shipping['Fulfillment_Hours'] <= 48).sum()
        total_valid_orders = len(valid_shipping)
        
        rate_24h = orders_24h / total_valid_orders if total_valid_orders > 0 else 0
        rate_48h = orders_48h / total_valid_orders if total_valid_orders > 0 else 0
        
        # 履约指标展示
        st.subheader("📊 履约效率指标")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("平均履约时间", f"{avg_fulfillment:.1f} 小时")
        
        with col2:
            st.metric("24小时发货率", self.format_percentage(rate_24h))
        
        with col3:
            st.metric("48小时发货率", self.format_percentage(rate_48h))
        
        with col4:
            delayed_orders = total_valid_orders - orders_48h
            st.metric("延迟发货订单", f"{delayed_orders:,}")
        
        # 履约时间分布
        st.subheader("履约时间分布")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # 履约时间直方图
            fig_hist = px.histogram(
                valid_shipping,
                x='Fulfillment_Hours',
                nbins=30,
                title="履约时间分布",
                labels={'Fulfillment_Hours': '履约时间(小时)', 'count': '订单数量'}
            )
            
            # 添加24小时和48小时参考线
            fig_hist.add_vline(x=24, line_dash="dash", line_color="red", annotation_text="24小时")
            fig_hist.add_vline(x=48, line_dash="dash", line_color="orange", annotation_text="48小时")
            
            st.plotly_chart(fig_hist, use_container_width=True)
        
        with col2:
            # 履约时间段占比
            fulfillment_ranges = pd.cut(
                valid_shipping['Fulfillment_Hours'],
                bins=[0, 12, 24, 48, 72, float('inf')],
                labels=['12小时内', '12-24小时', '24-48小时', '48-72小时', '72小时以上']
            )
            
            range_counts = fulfillment_ranges.value_counts()
            
            fig_pie = px.pie(
                values=range_counts.values,
                names=range_counts.index,
                title="履约时间段分布"
            )
            
            st.plotly_chart(fig_pie, use_container_width=True)
        
        # 每日发货趋势
        st.subheader("每日发货趋势")
        
        # 按下单日期和发货日期分别统计
        valid_shipping['Order_Date'] = valid_shipping['Created Time'].dt.date
        valid_shipping['Ship_Date'] = valid_shipping['RTS Time'].dt.date
        
        order_daily = valid_shipping.groupby('Order_Date').size().reset_index()
        order_daily.columns = ['Date', 'Orders_Created']
        
        ship_daily = valid_shipping.groupby('Ship_Date').size().reset_index()
        ship_daily.columns = ['Date', 'Orders_Shipped']
        
        # 合并数据
        daily_comparison = pd.merge(order_daily, ship_daily, on='Date', how='outer').fillna(0)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=daily_comparison['Date'],
            y=daily_comparison['Orders_Created'],
            mode='lines+markers',
            name='每日下单',
            line=dict(color='blue')
        ))
        
        fig.add_trace(go.Scatter(
            x=daily_comparison['Date'],
            y=daily_comparison['Orders_Shipped'],
            mode='lines+markers',
            name='每日发货',
            line=dict(color='green')
        ))
        
        fig.update_layout(
            title="每日下单vs发货对比",
            xaxis_title="日期",
            yaxis_title="订单数量",
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_logistics_analysis(self):
        """显示物流成本分析页面"""
        st.title("💰 物流成本分析")
        
        if self.data is None:
            st.warning("请先加载数据")
            return
        
        # 物流成本概览
        total_shipping = self.data['Shipping_Cost'].sum() if 'Shipping_Cost' in self.data.columns else 0
        total_revenue = self.data['Revenue'].sum() if 'Revenue' in self.data.columns else 0
        shipping_rate = total_shipping / total_revenue if total_revenue > 0 else 0
        
        avg_shipping = self.data['Shipping_Cost'].mean() if 'Shipping_Cost' in self.data.columns else 0
        
        st.subheader("💵 物流成本概览")
        
        # 计算tracking ID匹配率
        total_orders = len(self.data)
        matched_shipping = (self.data['Shipping_Cost'] > 0).sum() if 'Shipping_Cost' in self.data.columns else 0
        tracking_match_rate = matched_shipping / total_orders if total_orders > 0 else 0
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("总运费支出", self.format_currency(total_shipping))
        
        with col2:
            st.metric("运费占收入比", self.format_percentage(shipping_rate))
        
        with col3:
            st.metric("平均单件运费", self.format_currency(avg_shipping))
            
        with col4:
            st.metric("运费匹配率", self.format_percentage(tracking_match_rate))
        
        # SKU运费分析
        if 'Seller SKU' in self.data.columns and 'Shipping_Cost' in self.data.columns:
            st.subheader("SKU运费成本分析")
            
            # 动态构建聚合字典
            agg_dict = {
                'Shipping_Cost': ['sum', 'mean', 'count']
            }
            
            if 'Revenue' in self.data.columns:
                agg_dict['Revenue'] = 'sum'
                
            if 'Product Name' in self.data.columns:
                agg_dict['Product Name'] = 'first'
            
            sku_shipping = self.data.groupby('Seller SKU').agg(agg_dict).round(2)
            
            # 扁平化列名
            column_names = []
            for col in sku_shipping.columns:
                if col[0] == 'Shipping_Cost':
                    if col[1] == 'sum':
                        column_names.append('总运费')
                    elif col[1] == 'mean':
                        column_names.append('平均运费')
                    elif col[1] == 'count':
                        column_names.append('订单数')
                elif col[0] == 'Revenue':
                    column_names.append('总收入')
                elif col[0] == 'Product Name':
                    column_names.append('Product Name')
            
            sku_shipping.columns = column_names
            sku_shipping = sku_shipping.reset_index()
            
            # 计算运费率（如果有收入数据）
            if '总收入' in sku_shipping.columns:
                sku_shipping['运费率'] = sku_shipping['总运费'] / sku_shipping['总收入']
                sku_shipping['运费率'] = sku_shipping['运费率'].fillna(0)
            
            # 按总运费排序
            sku_shipping = sku_shipping.sort_values('总运费', ascending=False)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**SKU运费排行 (总运费)**")
                display_df = sku_shipping.head(10).copy()
                display_df['总运费'] = display_df['总运费'].apply(self.format_currency)
                display_df['平均运费'] = display_df['平均运费'].apply(self.format_currency)
                
                # 只格式化存在的列
                if '总收入' in display_df.columns:
                    display_df['总收入'] = display_df['总收入'].apply(self.format_currency)
                if '运费率' in display_df.columns:
                    display_df['运费率'] = display_df['运费率'].apply(self.format_percentage)
                
                st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            with col2:
                # 运费率柱状图（如果有运费率数据）
                if '运费率' in sku_shipping.columns:
                    top_10_shipping = sku_shipping.head(10)
                    fig_bar = px.bar(
                        top_10_shipping,
                        x='Seller SKU',
                        y='运费率',
                        title="TOP 10 SKU 运费率",
                        color='运费率',
                        color_continuous_scale='Reds'
                    )
                    fig_bar.update_xaxes(tickangle=45)
                    st.plotly_chart(fig_bar, use_container_width=True)
                else:
                    st.info("缺少收入数据，无法计算运费率")
        
        # 运费分布分析
        if 'Shipping_Cost' in self.data.columns:
            st.subheader("运费分布分析")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # 运费分布直方图
                fig_hist = px.histogram(
                    self.data[self.data['Shipping_Cost'] > 0],
                    x='Shipping_Cost',
                    nbins=30,
                    title="单件运费分布",
                    labels={'Shipping_Cost': '运费 ($)', 'count': '订单数量'}
                )
                st.plotly_chart(fig_hist, use_container_width=True)
            
            with col2:
                # 运费区间统计
                shipping_ranges = pd.cut(
                    self.data['Shipping_Cost'],
                    bins=[0, 5, 10, 15, 20, float('inf')],
                    labels=['$0-5', '$5-10', '$10-15', '$15-20', '$20+']
                )
                
                range_counts = shipping_ranges.value_counts()
                
                fig_pie = px.pie(
                    values=range_counts.values,
                    names=range_counts.index,
                    title="运费区间分布"
                )
                st.plotly_chart(fig_pie, use_container_width=True)
        
        # 异常运费订单
        if 'Shipping_Cost' in self.data.columns:
            st.subheader("🚨 异常运费订单")
            
            # 计算运费的四分位数
            q75 = self.data['Shipping_Cost'].quantile(0.75)
            q25 = self.data['Shipping_Cost'].quantile(0.25)
            iqr = q75 - q25
            upper_bound = q75 + 1.5 * iqr
            
            high_shipping = self.data[self.data['Shipping_Cost'] > upper_bound]
            
            if not high_shipping.empty:
                st.write(f"**异常高运费订单 (运费 > ${upper_bound:.2f})**")
                
                display_cols = ['Order ID', 'Seller SKU', 'Shipping_Cost', 'Revenue']
                available_cols = [col for col in display_cols if col in high_shipping.columns]
                
                if available_cols:
                    display_data = high_shipping[available_cols].copy()
                    if 'Shipping_Cost' in display_data.columns:
                        display_data['Shipping_Cost'] = display_data['Shipping_Cost'].apply(self.format_currency)
                    if 'Revenue' in display_data.columns:
                        display_data['Revenue'] = display_data['Revenue'].apply(self.format_currency)
                    
                    st.dataframe(display_data.head(20), use_container_width=True, hide_index=True)
            else:
                st.info("未发现异常高运费订单")
    
    def display_pnl_analysis(self):
        """显示P&L损益分析页面"""
        st.title("📊 P&L 损益分析")
        
        if self.data is None:
            st.warning("请先加载数据")
            return
        
        # 获取汇总指标 - 固定时间范围7.1-7.25
        import datetime
        start_date = datetime.date(2025, 7, 1)
        end_date = datetime.date(2025, 7, 25)
        metrics = self.analyzer.get_summary_metrics(start_date, end_date)
        
        # P&L汇总表
        st.subheader("💰 利润表汇总")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # 瀑布图
            waterfall_fig = self.create_waterfall_chart(metrics)
            st.plotly_chart(waterfall_fig, use_container_width=True)
        
        with col2:
            # P&L表格
            pnl_data = {
                '项目': ['总收入', '商品成本', '毛利润', '运费', '佣金', '平台费', '营销成本', '净利润'],
                '金额': [
                    metrics.get('total_revenue', 0),
                    -metrics.get('total_cogs', 0),
                    metrics.get('total_gross_profit', 0),
                    -metrics.get('total_shipping', 0),
                    -metrics.get('total_commission', 0),
                    -metrics.get('total_platform_fee', 0),
                    -metrics.get('free_sample_cost', 0),
                    metrics.get('total_net_profit', 0)
                ],
                '占收入比': [
                    1.0,
                    metrics.get('total_cogs', 0) / metrics.get('total_revenue', 1),
                    metrics.get('total_gross_profit', 0) / metrics.get('total_revenue', 1),
                    metrics.get('total_shipping', 0) / metrics.get('total_revenue', 1),
                    metrics.get('total_commission', 0) / metrics.get('total_revenue', 1),
                    metrics.get('total_platform_fee', 0) / metrics.get('total_revenue', 1),
                    metrics.get('free_sample_cost', 0) / metrics.get('total_revenue', 1),
                    metrics.get('total_net_profit', 0) / metrics.get('total_revenue', 1)
                ]
            }
            
            pnl_df = pd.DataFrame(pnl_data)
            pnl_df['金额'] = pnl_df['金额'].apply(self.format_currency)
            pnl_df['占收入比'] = pnl_df['占收入比'].apply(self.format_percentage)
            
            st.dataframe(pnl_df, use_container_width=True, hide_index=True)
        
        # SKU盈亏分析
        st.subheader("🎯 SKU盈亏分析")
        
        sku_summary = self.analyzer.get_sku_summary()
        
        if not sku_summary.empty:
            # 盈亏分类
            profitable_skus = sku_summary[sku_summary['Net_Profit'] > 0]
            loss_skus = sku_summary[sku_summary['Net_Profit'] <= 0]
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("盈利SKU数量", f"{len(profitable_skus):,}")
            
            with col2:
                st.metric("亏损SKU数量", f"{len(loss_skus):,}")
            
            with col3:
                total_skus = len(sku_summary)
                profitable_rate = len(profitable_skus) / total_skus if total_skus > 0 else 0
                st.metric("盈利SKU占比", self.format_percentage(profitable_rate))
            
            # SKU盈亏排行
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**最盈利SKU TOP 10**")
                top_profitable = profitable_skus.head(10)[['Seller SKU', 'Product Name', 'Net_Profit', 'Net_Margin', 'Revenue']]
                top_profitable['Net_Profit'] = top_profitable['Net_Profit'].apply(self.format_currency)
                top_profitable['Net_Margin'] = top_profitable['Net_Margin'].apply(self.format_percentage)
                top_profitable['Revenue'] = top_profitable['Revenue'].apply(self.format_currency)
                st.dataframe(top_profitable, use_container_width=True, hide_index=True)
            
            with col2:
                st.write("**最亏损SKU TOP 10**")
                if not loss_skus.empty:
                    top_loss = loss_skus.tail(10)[['Seller SKU', 'Product Name', 'Net_Profit', 'Net_Margin', 'Revenue']]
                    top_loss['Net_Profit'] = top_loss['Net_Profit'].apply(self.format_currency)
                    top_loss['Net_Margin'] = top_loss['Net_Margin'].apply(self.format_percentage)
                    top_loss['Revenue'] = top_loss['Revenue'].apply(self.format_currency)
                    st.dataframe(top_loss, use_container_width=True, hide_index=True)
                else:
                    st.info("所有SKU都是盈利的！")
            
            # 利润率分布
            st.subheader("利润率分布分析")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # 净利润分布散点图
                fig_scatter = px.scatter(
                    sku_summary,
                    x='Revenue',
                    y='Net_Profit',
                    size='Quantity',
                    hover_data=['Seller SKU'],
                    title="SKU收入 vs 净利润",
                    labels={'Revenue': '收入 ($)', 'Net_Profit': '净利润 ($)'}
                )
                fig_scatter.add_hline(y=0, line_dash="dash", line_color="red")
                st.plotly_chart(fig_scatter, use_container_width=True)
            
            with col2:
                # 利润率分布直方图
                fig_hist = px.histogram(
                    sku_summary[sku_summary['Net_Margin'].between(-2, 2)],  # 限制范围以便可视化
                    x='Net_Margin',
                    nbins=20,
                    title="净利润率分布",
                    labels={'Net_Margin': '净利润率', 'count': 'SKU数量'}
                )
                fig_hist.add_vline(x=0, line_dash="dash", line_color="red")
                st.plotly_chart(fig_hist, use_container_width=True)
    
    def display_free_sample_analysis(self):
        """显示Free Sample分析页面"""
        st.title("🎁 Free Sample 营销分析")
        
        if self.data is None:
            st.warning("请先加载数据")
            return
        
        # Free Sample概览
        if 'Is_Free_Sample' not in self.data.columns:
            st.error("数据中缺少免费样品标识")
            return
        
        free_samples = self.data[self.data['Is_Free_Sample'] == True]
        paid_orders = self.data[self.data['Is_Free_Sample'] == False]
        
        total_orders = len(self.data)
        free_sample_count = len(free_samples)
        paid_order_count = len(paid_orders)
        
        free_sample_rate = free_sample_count / total_orders if total_orders > 0 else 0
        
        # 样品成本计算
        free_sample_cogs = free_samples['COGS'].sum() if 'COGS' in free_samples.columns else 0
        free_sample_shipping = free_samples['Shipping_Cost'].sum() if 'Shipping_Cost' in free_samples.columns else 0
        total_sample_cost = free_sample_cogs + free_sample_shipping
        
        # 付费订单收入
        paid_revenue = paid_orders['Revenue'].sum() if 'Revenue' in paid_orders.columns else 0
        paid_profit = paid_orders['Net_Profit'].sum() if 'Net_Profit' in paid_orders.columns else 0
        
        st.subheader("📊 样品营销概览")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("免费样品订单", f"{free_sample_count:,}", f"占比: {self.format_percentage(free_sample_rate)}")
        
        with col2:
            st.metric("样品总成本", self.format_currency(total_sample_cost))
        
        with col3:
            roi = paid_profit / total_sample_cost if total_sample_cost > 0 else 0
            st.metric("营销ROI", f"{roi:.2f}x", f"投入产出比")
        
        with col4:
            avg_sample_cost = total_sample_cost / free_sample_count if free_sample_count > 0 else 0
            st.metric("平均样品成本", self.format_currency(avg_sample_cost))
        
        # 成本构成分析
        st.subheader("💰 样品成本构成")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # 成本构成饼图
            cost_data = {
                '成本类型': ['商品成本', '运费成本'],
                '金额': [free_sample_cogs, free_sample_shipping]
            }
            
            fig_pie = px.pie(
                cost_data,
                values='金额',
                names='成本类型',
                title="样品成本构成"
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # 样品vs付费订单对比
            comparison_data = {
                '订单类型': ['免费样品', '付费订单'],
                '订单数量': [free_sample_count, paid_order_count],
                '总价值': [total_sample_cost, paid_revenue]
            }
            
            fig_bar = px.bar(
                comparison_data,
                x='订单类型',
                y='订单数量',
                title="样品vs付费订单数量对比",
                color='订单类型'
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        
        # SKU样品分析
        if not free_samples.empty and 'Seller SKU' in free_samples.columns:
            st.subheader("🎯 样品SKU分析")
            
            # 动态构建聚合字典
            agg_dict = {}
            if 'Order ID' in free_samples.columns:
                agg_dict['Order ID'] = 'nunique'
            if 'Quantity' in free_samples.columns:
                agg_dict['Quantity'] = 'sum'
            if 'COGS' in free_samples.columns:
                agg_dict['COGS'] = 'sum'
            if 'Shipping_Cost' in free_samples.columns:
                agg_dict['Shipping_Cost'] = 'sum'
            if 'Product Name' in free_samples.columns:
                agg_dict['Product Name'] = 'first'
            
            if not agg_dict:
                st.warning("没有找到可聚合的字段")
            else:
                sample_sku_summary = free_samples.groupby('Seller SKU').agg(agg_dict).reset_index()
                
                # 计算总成本（只有相关字段存在时）
                if 'COGS' in sample_sku_summary.columns and 'Shipping_Cost' in sample_sku_summary.columns:
                    sample_sku_summary['Total_Sample_Cost'] = (
                        sample_sku_summary['COGS'] + sample_sku_summary['Shipping_Cost']
                    )
                elif 'COGS' in sample_sku_summary.columns:
                    sample_sku_summary['Total_Sample_Cost'] = sample_sku_summary['COGS']
                elif 'Shipping_Cost' in sample_sku_summary.columns:
                    sample_sku_summary['Total_Sample_Cost'] = sample_sku_summary['Shipping_Cost']
                else:
                    sample_sku_summary['Total_Sample_Cost'] = 0
                
                sample_sku_summary = sample_sku_summary.sort_values('Total_Sample_Cost', ascending=False)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**样品SKU成本排行**")
                    display_df = sample_sku_summary.copy()
                    
                    # 只格式化存在的列
                    if 'COGS' in display_df.columns:
                        display_df['COGS'] = display_df['COGS'].apply(self.format_currency)
                    if 'Shipping_Cost' in display_df.columns:
                        display_df['Shipping_Cost'] = display_df['Shipping_Cost'].apply(self.format_currency)
                    if 'Total_Sample_Cost' in display_df.columns:
                        display_df['Total_Sample_Cost'] = display_df['Total_Sample_Cost'].apply(self.format_currency)
                    
                    st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            with col2:
                # 样品数量分布
                fig_bar = px.bar(
                    sample_sku_summary.head(10),
                    x='Seller SKU',
                    y='Quantity',
                    title="样品SKU数量分布 TOP 10",
                    color='Total_Sample_Cost',
                    color_continuous_scale='Reds'
                )
                fig_bar.update_xaxes(tickangle=45)
                st.plotly_chart(fig_bar, use_container_width=True)
        
        # 时间趋势分析
        if 'Created Time' in free_samples.columns:
            st.subheader("📈 样品发放趋势")
            
            # 每日样品订单趋势
            free_samples_daily = free_samples.copy()
            free_samples_daily['Date'] = pd.to_datetime(free_samples_daily['Created Time']).dt.date
            
            daily_sample_summary = free_samples_daily.groupby('Date').agg({
                'Order ID': 'nunique',
                'COGS': 'sum',
                'Shipping_Cost': 'sum'
            }).reset_index()
            
            daily_sample_summary['Total_Cost'] = (
                daily_sample_summary['COGS'] + daily_sample_summary['Shipping_Cost']
            )
            
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            
            # 样品订单数
            fig.add_trace(
                go.Bar(
                    x=daily_sample_summary['Date'],
                    y=daily_sample_summary['Order ID'],
                    name='每日样品订单',
                    opacity=0.7
                ),
                secondary_y=False
            )
            
            # 每日样品成本
            fig.add_trace(
                go.Scatter(
                    x=daily_sample_summary['Date'],
                    y=daily_sample_summary['Total_Cost'],
                    mode='lines+markers',
                    name='每日样品成本',
                    line=dict(color='red', width=3)
                ),
                secondary_y=True
            )
            
            fig.update_xaxes(title_text="日期")
            fig.update_yaxes(title_text="样品订单数", secondary_y=False)
            fig.update_yaxes(title_text="样品成本 ($)", secondary_y=True)
            
            fig.update_layout(
                title="每日样品发放趋势",
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # 转化效果分析
        st.subheader("🔄 转化效果评估")
        
        conversion_rate = paid_order_count / total_orders if total_orders > 0 else 0
        cac = total_sample_cost / paid_order_count if paid_order_count > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("整体转化率", self.format_percentage(conversion_rate), help="付费订单占总订单比例")
        
        with col2:
            st.metric("获客成本 (CAC)", self.format_currency(cac), help="样品成本/付费客户数")
        
        with col3:
            ltv_cac_ratio = (paid_revenue / paid_order_count) / cac if cac > 0 and paid_order_count > 0 else 0
            st.metric("LTV/CAC比值", f"{ltv_cac_ratio:.2f}", help="客户生命周期价值/获客成本")
        
        # 营销效果总结
        with st.expander("📋 营销效果总结"):
            st.write(f"""
            **样品营销活动总结:**
            
            - **样品投放规模**: 共发放 {free_sample_count:,} 个免费样品，占总订单的 {self.format_percentage(free_sample_rate)}
            - **投入成本**: 总计 {self.format_currency(total_sample_cost)}，其中商品成本 {self.format_currency(free_sample_cogs)}，运费成本 {self.format_currency(free_sample_shipping)}
            - **转化效果**: 获得 {paid_order_count:,} 个付费订单，转化率 {self.format_percentage(conversion_rate)}
            - **收入回报**: 付费订单产生收入 {self.format_currency(paid_revenue)}，净利润 {self.format_currency(paid_profit)}
            - **ROI表现**: 投资回报率 {roi:.2f}x，获客成本 {self.format_currency(cac)}
            
            **建议**: {'样品营销效果良好，建议继续优化' if roi > 2 else '建议优化样品策略以提高转化率'}
            """)
    
    def display_product_business_view(self):
        """显示产品业务视图页面"""
        st.title("🎨 产品业务视图")
        
        if self.data is None:
            st.warning("请先加载数据")
            return
        
        # 生成产品汇总
        product_summary = self.business_view.generate_product_summary(self.data)
        
        if product_summary.empty:
            st.warning("无法生成产品业务视图，请检查数据")
            return
        
        # 业务洞察
        insights = self.business_view.generate_business_insights(self.data)
        
        st.subheader("🔍 业务洞察概览")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("产品线总数", f"{len(product_summary):,}")
        
        with col2:
            total_revenue = product_summary['Revenue'].sum() if 'Revenue' in product_summary.columns else 0
            st.metric("总收入", self.format_currency(total_revenue))
        
        with col3:
            profitable_products = (product_summary['Net_Profit'] > 0).sum() if 'Net_Profit' in product_summary.columns else 0
            st.metric("盈利产品线", f"{profitable_products:,}")
        
        with col4:
            loss_products = (product_summary['Net_Profit'] <= 0).sum() if 'Net_Profit' in product_summary.columns else 0
            st.metric("亏损产品线", f"{loss_products:,}")
        
        # 产品线概览
        if not product_summary.empty:
            st.subheader("📊 产品线表现")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # 产品线收入占比
                fig_pie = px.pie(
                    product_summary,
                    values='Revenue',
                    names='Product_Line',
                    title="各产品线收入占比"
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # 产品线利润对比
                fig_bar = px.bar(
                    product_summary.sort_values('Net_Profit', ascending=True),
                    x='Net_Profit',
                    y='Product_Line',
                    orientation='h',
                    title="各产品线净利润对比",
                    color='Net_Profit',
                    color_continuous_scale='RdYlGn'
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            
            # 产品线详细数据
            st.write("**产品线详细数据**")
            display_summary = product_summary.copy()
            for col in ['Revenue', 'COGS', 'Net_Profit']:
                if col in display_summary.columns:
                    display_summary[col] = display_summary[col].apply(self.format_currency)
            
            for col in ['Gross_Margin', 'Net_Margin']:
                if col in display_summary.columns:
                    display_summary[col] = display_summary[col].apply(self.format_percentage)
            
            st.dataframe(display_summary, use_container_width=True, hide_index=True)
        
        # 产品表现排行
        st.subheader("🏆 产品表现排行")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**收入TOP 10产品**")
            top_revenue = product_summary.nlargest(10, 'Revenue')[
                ['Product_Line', 'Revenue', 'Quantity', 'Order ID']
            ]
            display_df = top_revenue.copy()
            display_df['Revenue'] = display_df['Revenue'].apply(self.format_currency)
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        with col2:
            st.write("**利润TOP 10产品**")
            top_profit = product_summary.nlargest(10, 'Net_Profit')[
                ['Product_Line', 'Net_Profit', 'Net_Margin']
            ]
            display_df = top_profit.copy()
            display_df['Net_Profit'] = display_df['Net_Profit'].apply(self.format_currency)
            display_df['Net_Margin'] = display_df['Net_Margin'].apply(self.format_percentage)
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # 产品矩阵分析
        st.subheader("📈 产品收入-利润矩阵")
        
        fig_scatter = px.scatter(
            product_summary,
            x='Revenue',
            y='Net_Profit',
            size='Quantity',
            color='Product_Line',
            hover_data=['Product_Line'],
            title="产品收入vs利润分布",
            labels={'Revenue': '收入 ($)', 'Net_Profit': '净利润 ($)'}
        )
        
        # 添加参考线
        fig_scatter.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="盈亏平衡线")
        
        if not product_summary.empty and 'Revenue' in product_summary.columns:
            median_revenue = product_summary['Revenue'].median()
            fig_scatter.add_vline(x=median_revenue, line_dash="dash", line_color="blue", annotation_text="收入中位数")
        
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        # 免费样品产品分析
        sample_analysis = self.business_view.analyze_free_sample_products(self.data)
        if not sample_analysis.empty:
            st.subheader("🎁 免费样品产品分析")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**样品产品成本排行**")
                display_df = sample_analysis.copy()
                display_df['COGS'] = display_df['COGS'].apply(self.format_currency)
                display_df['Shipping_Cost'] = display_df['Shipping_Cost'].apply(self.format_currency)
                display_df['Total_Sample_Cost'] = display_df['Total_Sample_Cost'].apply(self.format_currency)
                st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            with col2:
                # 样品成本分布
                fig_bar = px.bar(
                    sample_analysis,
                    x='Product_Line',
                    y='Total_Sample_Cost',
                    color='Product_Line',
                    title="样品产品成本分布"
                )
                fig_bar.update_xaxes(tickangle=45)
                st.plotly_chart(fig_bar, use_container_width=True)
    
    def display_data_export(self):
        """显示数据导出页面"""
        st.title("📋 数据报告导出")
        
        if self.data is None:
            st.warning("请先加载数据")
            return
        
        st.subheader("📊 可导出的报告")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**📈 订单明细报告**")
            st.write("包含所有计算字段的完整订单数据")
            
            if st.button("下载订单明细", key="download_orders"):
                # 创建下载数据
                csv_buffer = io.StringIO()
                self.data.to_csv(csv_buffer, index=False)
                csv_data = csv_buffer.getvalue()
                
                st.download_button(
                    label="点击下载 CSV",
                    data=csv_data,
                    file_name=f"tiktok_orders_detailed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        with col2:
            st.write("**📊 SKU汇总报告**")
            st.write("SKU级别的销售和利润汇总")
            
            if st.button("下载SKU汇总", key="download_sku"):
                sku_summary = self.analyzer.get_sku_summary()
                
                csv_buffer = io.StringIO()
                sku_summary.to_csv(csv_buffer, index=False)
                csv_data = csv_buffer.getvalue()
                
                st.download_button(
                    label="点击下载 CSV",
                    data=csv_data,
                    file_name=f"tiktok_sku_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        # 业务视图报告
        st.write("**🎨 产品业务视图报告**")
        st.write("包含产品汇总、分类汇总和免费样品分析的完整Excel报告")
        
        if st.button("生成业务视图报告", key="generate_business_report"):
            with st.spinner("正在生成报告..."):
                try:
                    # 生成Excel文件
                    output_buffer = io.BytesIO()
                    
                    with pd.ExcelWriter(output_buffer, engine='openpyxl') as writer:
                        # 产品汇总
                        product_summary = self.business_view.generate_product_summary(self.data)
                        if not product_summary.empty:
                            product_summary.to_excel(writer, sheet_name='Product Summary', index=False)
                        
                        # 分类汇总
                        category_summary = self.business_view.generate_category_summary(self.data)
                        if not category_summary.empty:
                            category_summary.to_excel(writer, sheet_name='Category Summary', index=False)
                        
                        # SKU汇总
                        sku_summary = self.analyzer.get_sku_summary()
                        if not sku_summary.empty:
                            sku_summary.to_excel(writer, sheet_name='SKU Summary', index=False)
                        
                        # 免费样品分析
                        sample_analysis = self.business_view.analyze_free_sample_products(self.data)
                        if not sample_analysis.empty:
                            sample_analysis.to_excel(writer, sheet_name='Free Sample Analysis', index=False)
                        
                        # 每日趋势
                        daily_trends = self.analyzer.get_daily_trends()
                        if not daily_trends.empty:
                            daily_trends.to_excel(writer, sheet_name='Daily Trends', index=False)
                        
                        # 带产品映射的详细数据
                        detailed_data = self.business_view.add_product_mapping_to_dataframe(self.data)
                        detailed_data.to_excel(writer, sheet_name='Detailed Data', index=False)
                    
                    excel_data = output_buffer.getvalue()
                    
                    st.download_button(
                        label="下载完整业务报告 (Excel)",
                        data=excel_data,
                        file_name=f"tiktok_business_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                    
                    st.success("报告生成成功！")
                    
                except Exception as e:
                    st.error(f"报告生成失败: {e}")
        
        # 数据概览
        st.subheader("📊 当前数据概览")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("总记录数", f"{len(self.data):,}")
        
        with col2:
            unique_orders = self.data['Order ID'].nunique() if 'Order ID' in self.data.columns else 0
            st.metric("唯一订单数", f"{unique_orders:,}")
        
        with col3:
            unique_skus = self.data['Seller SKU'].nunique() if 'Seller SKU' in self.data.columns else 0
            st.metric("SKU种类", f"{unique_skus:,}")
        
        with col4:
            if 'Created Time' in self.data.columns:
                date_range = pd.to_datetime(self.data['Created Time'], errors='coerce')
                min_date = date_range.min().strftime('%Y-%m-%d') if not date_range.isna().all() else "N/A"
                max_date = date_range.max().strftime('%Y-%m-%d') if not date_range.isna().all() else "N/A"
                st.metric("数据时间范围", f"{min_date} 至 {max_date}")
    
    def run_dashboard(self):
        """运行仪表盘主程序"""
        # 侧边栏导航
        st.sidebar.title("📊 导航菜单")
        st.sidebar.markdown("---")
        
        # 页面选择
        pages = {
            "📊 概览仪表盘": self.display_overview_dashboard,
            "📈 销售分析": self.display_sales_analysis,
            "🚚 发货分析": self.display_shipping_analysis,
            "💰 物流成本分析": self.display_logistics_analysis,
            "📊 P&L 损益分析": self.display_pnl_analysis,
            "🎁 Free Sample 分析": self.display_free_sample_analysis,
            "🎨 产品业务视图": self.display_product_business_view,
            "📋 数据报告下载": self.display_data_export
        }
        
        selected_page = st.sidebar.radio("选择分析模块", list(pages.keys()))
        
        st.sidebar.markdown("---")
        
        # 数据加载状态
        if st.sidebar.button("🔄 重新加载数据"):
            st.cache_data.clear()
            st.rerun()
        
        # 加载数据
        if self.data is None:
            with st.sidebar:
                with st.spinner("初始化数据..."):
                    self.data, self.analyzer = self.load_data()
        
        if self.data is not None:
            # 应用固定日期范围过滤：7.1-7.25
            import datetime
            start_date = datetime.date(2025, 7, 1)
            end_date = datetime.date(2025, 7, 25)
            
            if 'Created Time' in self.data.columns:
                # 转换日期为pandas datetime以确保类型匹配
                start_date_pd = pd.to_datetime(start_date)
                end_date_pd = pd.to_datetime(end_date)
                
                # 过滤数据到固定时间范围
                original_count = len(self.data)
                self.data = self.data[
                    (self.data['Created Time'] >= start_date_pd) & 
                    (self.data['Created Time'] <= end_date_pd)
                ]
                filtered_count = len(self.data)
                
                # 同时更新分析器的数据，确保所有分析都基于过滤后的数据
                if self.analyzer and hasattr(self.analyzer, 'merged_df'):
                    self.analyzer.merged_df = self.data
                
                st.sidebar.success(f"✅ 数据加载成功")
                st.sidebar.info(f"📊 {filtered_count:,} 条记录 (7.1-7.25)")
                st.sidebar.caption(f"原始数据: {original_count:,} 条记录")
            else:
                st.sidebar.success(f"✅ 数据加载成功")
                st.sidebar.info(f"📊 {len(self.data):,} 条记录")
                st.sidebar.warning("⚠️ 未找到时间字段，无法应用日期过滤")
            
            # 显示选中的页面
            pages[selected_page]()
        else:
            st.error("❌ 数据加载失败，请检查数据文件")
            st.info("请确保数据文件位于 ../data 目录下：")
            st.code("""
            data/
            ├── new.xlsx
            ├── old.xlsx  
            ├── USPS 7-25.xlsx
            └── creator_order_all_*.xlsx
            """)

# 主程序入口
if __name__ == "__main__":
    dashboard = TikTokDashboard()
    dashboard.run_dashboard() 