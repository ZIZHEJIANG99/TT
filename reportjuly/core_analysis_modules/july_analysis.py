"""
TikTok Shop 2025年7月数据分析引擎
数据处理与分析核心模块 - july_analysis.py
"""

import pandas as pd
import numpy as np
import re
from datetime import datetime, timedelta
import json
from pathlib import Path

class JulyDataAnalyzer:
    def __init__(self, data_path="data"):
        """
        初始化数据分析器
        
        Args:
            data_path: 数据文件路径
        """
        self.data_path = Path(data_path)
        self.orders_df = None
        self.commission_df = None
        self.shipping_df = None
        self.merged_df = None
        
        # SKU成本映射表（基于README中的成本信息）
        
        self.sku_costs = {
            'FB0201-04': 10.00,
            'FB0201-05': 10.00,
            'FB0201-06': 10.00,
            'FB0235-01': 0.00,
            'FG0066-01': 0.00,
            'FG0066-02': 0.00,
            'FG0066-03': 0.00,
            'FG0066-04': 0.00,
            'FG0074-04': 3.66,
            'FG0076-03': 3.94,
            'FG0076-04': 4.67,
            'FG0220-01': 0.00,
            'FG0220-02': 0.00,
            'FG0300-13': 2.61,
            'FG0300-12': 2.38,
            'FG0660-01': 3.96,
            'FG0670-01': 3.84,
            
            # 🔽 新增部分：
            'FG0030-04': 0.00,
            'FG0030-05': 0.00,
            'FG0030-06': 0.00,
            'FG0035-01': 0.00,
            'FG0035-02': 0.00,
            'FG0035-03': 0.00,
            'FG0035-04': 0.00,
            'FG0035-05': 0.00,
            'FG0035-06': 0.00,
            'FB0215-04': 0.00,
            'FB0215-05': 0.00,
            'FB0215-06': 0.00,
            'FB0215-07': 0.00,
            'FB0215-08': 0.00,
            'FB0200-04': 4.76
        }
        # 平台费率配置
        self.platform_fee_rate = 0.06
        
    def clean_tracking_id(self, tracking_id):
        """清洗Tracking ID，只保留数字字符"""
        if pd.isna(tracking_id):
            return None
        
        tracking_str = str(tracking_id).strip()
        
        # 处理各种Excel特殊格式
        # 去除Excel公式格式 ="..." 
        if tracking_str.startswith('="') and tracking_str.endswith('"'):
            tracking_str = tracking_str[2:-1]
        # 去除单引号开头（Excel文本格式）
        elif tracking_str.startswith("'"):
            tracking_str = tracking_str[1:]
        # 去除等号开头（Excel公式）
        elif tracking_str.startswith('='):
            tracking_str = tracking_str[1:]
            # 如果是带引号的公式值
            if tracking_str.startswith('"') and tracking_str.endswith('"'):
                tracking_str = tracking_str[1:-1]
        
        # 去除前后空格和特殊字符
        tracking_str = tracking_str.strip()
        
        # 只保留数字
        cleaned = re.sub(r'[^\d]', '', tracking_str)
        
        # 确保结果不为空且长度合理（USPS跟踪号通常10-22位数字）
        if cleaned and len(cleaned) >= 10 and len(cleaned) <= 22:
            return cleaned
        return None
    
    def standardize_column_names(self):
        """标准化字段名映射"""
        if self.orders_df is None:
            return
            
        # 创建字段名映射字典
        column_mapping = {}
        columns = self.orders_df.columns.tolist()
        
        for col in columns:
            col_lower = col.lower().strip()
            
            # SKU字段映射
            if any(x in col_lower for x in ['seller sku', 'product sku', 'seller_sku']):
                if 'seller' in col_lower and 'sku' in col_lower and 'discount' not in col_lower:
                    column_mapping[col] = 'Seller SKU'
            elif col_lower == 'sku':
                column_mapping[col] = 'Seller SKU'
            
            # Order ID字段映射
            elif any(x in col_lower for x in ['order id', 'orderid', 'order_id']):
                column_mapping[col] = 'Order ID'
            
            # SKU ID字段映射    
            elif any(x in col_lower for x in ['sku id', 'skuid', 'sku_id']):
                column_mapping[col] = 'SKU ID'
            
            # Tracking ID字段映射
            elif any(x in col_lower for x in ['tracking id', 'trackingid', 'tracking_id']):
                column_mapping[col] = 'Tracking ID'
            
            # 收入字段映射
            elif any(x in col_lower for x in ['sku subtotal after discount', 'subtotal', 'revenue', 'amount', 'total']):
                if 'subtotal' in col_lower and 'after' in col_lower and 'discount' in col_lower:
                    column_mapping[col] = 'SKU Subtotal After Discount'
                elif 'subtotal' in col_lower and 'before' in col_lower and 'discount' in col_lower:
                    # 不映射 Before Discount 字段，保持原名
                    pass
                elif col_lower == 'subtotal' and 'SKU Subtotal After Discount' not in self.orders_df.columns:
                    column_mapping[col] = 'SKU Subtotal After Discount'
            
            # 数量字段映射
            elif col_lower in ['quantity', 'qty', 'amount', 'count']:
                column_mapping[col] = 'Quantity'
            
            # 时间字段映射
            elif any(x in col_lower for x in ['created time', 'create time', 'order time']):
                column_mapping[col] = 'Created Time'
            elif any(x in col_lower for x in ['rts time', 'ship time', 'shipping time']):
                column_mapping[col] = 'RTS Time'
        
        # 应用映射
        if column_mapping:
            self.orders_df.rename(columns=column_mapping, inplace=True)
            print(f"字段名映射: {column_mapping}")
            print(f"映射后字段名: {list(self.orders_df.columns)}")
        
    def load_orders_data(self):
        """加载并合并订单数据"""
        print("正在加载订单数据...")
        
        # 读取新订单数据
        new_orders_path = self.data_path / "new.xlsx"
        old_orders_path = self.data_path / "old.xlsx"
        
        if new_orders_path.exists():
            # 先尝试不跳过行，如果有问题再调整
            new_df = pd.read_excel(new_orders_path, header=0)
            print(f"新订单数据: {len(new_df)} 条记录")
            print(f"新订单数据原始字段名: {list(new_df.columns)}")
        else:
            new_df = pd.DataFrame()
            print("未找到新订单数据文件")
            
        if old_orders_path.exists():
            # 先尝试不跳过行，如果有问题再调整
            old_df = pd.read_excel(old_orders_path, header=0)
            print(f"历史订单数据: {len(old_df)} 条记录")
            print(f"历史订单数据原始字段名: {list(old_df.columns)}")
        else:
            old_df = pd.DataFrame()
            print("未找到历史订单数据文件")
        
        # 合并订单数据
        if not new_df.empty and not old_df.empty:
            self.orders_df = pd.concat([new_df, old_df], ignore_index=True)
        elif not new_df.empty:
            self.orders_df = new_df.copy()
        elif not old_df.empty:
            self.orders_df = old_df.copy()
        else:
            raise ValueError("未找到任何订单数据文件")
        
        print(f"合并后订单数据: {len(self.orders_df)} 条记录")
        
        # 清洗和标准化字段名
        self.orders_df.columns = self.orders_df.columns.str.strip()
        
        # 调试：打印实际的字段名
        print(f"订单数据字段名: {list(self.orders_df.columns)}")
        
        # 标准化字段名映射
        self.standardize_column_names()
        
        # 统一Order ID数据类型为字符串
        if 'Order ID' in self.orders_df.columns:
            self.orders_df['Order ID'] = self.orders_df['Order ID'].astype(str)
        
        # 清洗Tracking ID
        if 'Tracking ID' in self.orders_df.columns:
            self.orders_df['Tracking_ID_Clean'] = self.orders_df['Tracking ID'].apply(self.clean_tracking_id)
            # 调试信息
            valid_tracking = self.orders_df['Tracking_ID_Clean'].notna() & (self.orders_df['Tracking_ID_Clean'] != '')
            print(f"订单数据中有效Tracking ID: {valid_tracking.sum()}/{len(self.orders_df)} 条")
            if valid_tracking.sum() > 0:
                print(f"订单Tracking ID 样例: {self.orders_df[valid_tracking]['Tracking_ID_Clean'].head(3).tolist()}")
        
        # 转换时间字段
        time_columns = ['Created Time', 'RTS Time']
        for col in time_columns:
            if col in self.orders_df.columns:
                self.orders_df[col] = pd.to_datetime(self.orders_df[col], errors='coerce')
        
        # 去重（基于Order ID和SKU ID）
        if 'Order ID' in self.orders_df.columns and 'SKU ID' in self.orders_df.columns:
            before_dedup = len(self.orders_df)
            self.orders_df = self.orders_df.drop_duplicates(subset=['Order ID', 'SKU ID'])
            print(f"去重后: {len(self.orders_df)} 条记录 (去除了 {before_dedup - len(self.orders_df)} 条重复记录)")
            
        return self.orders_df
    
    def load_commission_data(self):
        """加载并整合佣金数据"""
        print("正在加载佣金数据...")
        
        commission_files = list(self.data_path.glob("creator_order_all_*.xlsx"))
        commission_dfs = []
        
        for file_path in commission_files:
            try:
                df = pd.read_excel(file_path)
                commission_dfs.append(df)
                print(f"加载佣金文件: {file_path.name}, {len(df)} 条记录")
            except Exception as e:
                print(f"加载佣金文件失败 {file_path.name}: {e}")
        
        if not commission_dfs:
            print("未找到佣金数据文件")
            self.commission_df = pd.DataFrame()
            return self.commission_df
        
        # 合并所有佣金数据
        self.commission_df = pd.concat(commission_dfs, ignore_index=True)
        print(f"合并后佣金数据: {len(self.commission_df)} 条记录")
        
        # 清洗字段名
        self.commission_df.columns = self.commission_df.columns.str.strip()
        
        # 统一Order ID数据类型为字符串
        if 'Order ID' in self.commission_df.columns:
            self.commission_df['Order ID'] = self.commission_df['Order ID'].astype(str)
        
        # 聚合佣金数据（按Order ID）
        commission_cols = []
        if 'Est. standard commission payment' in self.commission_df.columns:
            commission_cols.append('Est. standard commission payment')
        if 'Est. Shop Ads commission payment' in self.commission_df.columns:
            commission_cols.append('Est. Shop Ads commission payment')
            
        if commission_cols and 'Order ID' in self.commission_df.columns:
            # 转换佣金列为数值
            for col in commission_cols:
                self.commission_df[col] = pd.to_numeric(self.commission_df[col], errors='coerce').fillna(0)
            
            # 计算总佣金
            self.commission_df['Total_Commission'] = self.commission_df[commission_cols].sum(axis=1)
            
            # 按Order ID聚合
            commission_agg = self.commission_df.groupby('Order ID')['Total_Commission'].sum().reset_index()
            self.commission_df = commission_agg
            print(f"聚合后佣金数据: {len(self.commission_df)} 个订单")
        
        return self.commission_df
    
    def load_shipping_data(self):
        """加载运费数据"""
        print("正在加载运费数据...")
        
        shipping_path = self.data_path / "USPS 7-25.xlsx"
        
        if not shipping_path.exists():
            print("未找到运费数据文件")
            self.shipping_df = pd.DataFrame()
            return self.shipping_df
        
        try:
            self.shipping_df = pd.read_excel(shipping_path)
            print(f"运费数据: {len(self.shipping_df)} 条记录")
            
            # 清洗字段名
            self.shipping_df.columns = self.shipping_df.columns.str.strip()
            
            # 调试：打印实际的字段名
            print(f"运费数据字段名: {list(self.shipping_df.columns)}")
            
            # 统一Order ID数据类型为字符串（如果存在）
            if 'Order ID' in self.shipping_df.columns:
                self.shipping_df['Order ID'] = self.shipping_df['Order ID'].astype(str)
            
            # 清洗Tracking号
            if 'Tracking #' in self.shipping_df.columns:
                self.shipping_df['Tracking_ID_Clean'] = self.shipping_df['Tracking #'].apply(self.clean_tracking_id)
                # 调试信息
                valid_tracking = self.shipping_df['Tracking_ID_Clean'].notna() & (self.shipping_df['Tracking_ID_Clean'] != '')
                print(f"运费数据中有效Tracking ID: {valid_tracking.sum()}/{len(self.shipping_df)} 条")
                if valid_tracking.sum() > 0:
                    print(f"Tracking ID 样例: {self.shipping_df[valid_tracking]['Tracking_ID_Clean'].head(3).tolist()}")
            
            # 转换运费为数值
            if 'Amount Paid' in self.shipping_df.columns:
                self.shipping_df['Amount Paid'] = pd.to_numeric(self.shipping_df['Amount Paid'], errors='coerce').fillna(0)
            
        except Exception as e:
            print(f"加载运费数据失败: {e}")
            self.shipping_df = pd.DataFrame()
            
        return self.shipping_df
    
    def merge_all_data(self):
        """整合所有数据源"""
        print("正在整合所有数据...")
        
        if self.orders_df is None:
            raise ValueError("请先加载订单数据")
        
        # 从订单数据开始
        self.merged_df = self.orders_df.copy()
        
        # 1. 合并运费数据
        if not self.shipping_df.empty:
            # 优先使用Tracking ID匹配运费（更准确，按用户要求）
            if 'Tracking_ID_Clean' in self.orders_df.columns and 'Tracking_ID_Clean' in self.shipping_df.columns:
                print("使用 Tracking ID 匹配运费...")
                
                # 处理一单多包裹情况：按Tracking ID聚合运费
                shipping_costs = self.shipping_df.groupby('Tracking_ID_Clean')['Amount Paid'].sum().reset_index()
                shipping_costs.rename(columns={'Amount Paid': 'Total_Shipping_Cost'}, inplace=True)
                
                # 移除无效的Tracking ID（空值或清洗后为空）
                shipping_costs = shipping_costs[shipping_costs['Tracking_ID_Clean'].notna()]
                shipping_costs = shipping_costs[shipping_costs['Tracking_ID_Clean'] != '']
                
                print(f"有效运费记录: {len(shipping_costs)} 条")
                
                self.merged_df = self.merged_df.merge(
                    shipping_costs, 
                    on='Tracking_ID_Clean', 
                    how='left'
                )
                self.merged_df['Total_Shipping_Cost'] = self.merged_df['Total_Shipping_Cost'].fillna(0)
                
                # 运费成本分摊到SKU级别
                self.allocate_shipping_costs()
                
                shipping_match_rate = (self.merged_df['Total_Shipping_Cost'] > 0).mean()
                print(f"运费匹配率 (Tracking ID): {shipping_match_rate:.1%}")
                
            # 备用方案：使用Order ID匹配
            elif 'Order ID' in self.shipping_df.columns and 'Order ID' in self.merged_df.columns:
                print("备用方案：使用 Order ID 匹配运费...")
                shipping_costs = self.shipping_df.groupby('Order ID')['Amount Paid'].sum().reset_index()
                shipping_costs.rename(columns={'Amount Paid': 'Total_Shipping_Cost'}, inplace=True)
                
                self.merged_df = self.merged_df.merge(
                    shipping_costs, 
                    on='Order ID', 
                    how='left'
                )
                self.merged_df['Total_Shipping_Cost'] = self.merged_df['Total_Shipping_Cost'].fillna(0)
                
                # 运费成本分摊到SKU级别
                self.allocate_shipping_costs()
                
                shipping_match_rate = (self.merged_df['Total_Shipping_Cost'] > 0).mean()
                print(f"运费匹配率 (Order ID): {shipping_match_rate:.1%}")
            else:
                self.merged_df['Total_Shipping_Cost'] = 0
                self.merged_df['Shipping_Cost'] = 0
                print("无法匹配运费数据，运费设为0")
        else:
            self.merged_df['Total_Shipping_Cost'] = 0
            self.merged_df['Shipping_Cost'] = 0
            print("未找到运费数据，运费设为0")
        
        # 2. 合并佣金数据
        if not self.commission_df.empty and 'Order ID' in self.merged_df.columns:
            self.merged_df = self.merged_df.merge(
                self.commission_df[['Order ID', 'Total_Commission']], 
                on='Order ID', 
                how='left'
            )
            self.merged_df['Total_Commission'] = self.merged_df['Total_Commission'].fillna(0)
            
            commission_match_rate = (self.merged_df['Total_Commission'] > 0).mean()
            print(f"佣金匹配率: {commission_match_rate:.1%}")
        else:
            self.merged_df['Total_Commission'] = 0
            print("未找到佣金数据，佣金设为0")
        
        # 3. 识别Free Sample订单
        self.identify_free_samples()
        
        # 4. 计算各项成本和利润指标
        self.calculate_profit_metrics()
        
        print(f"数据整合完成: {len(self.merged_df)} 条记录")
        return self.merged_df
    
    def allocate_shipping_costs(self):
        """将运费成本分摊到SKU级别"""
        print("正在分摊运费成本...")
        
        # 计算每个订单的总件数
        if 'Order ID' in self.merged_df.columns and 'Quantity' in self.merged_df.columns:
            # 确保Quantity是数值类型
            self.merged_df['Quantity'] = pd.to_numeric(self.merged_df['Quantity'], errors='coerce').fillna(0)
            
            order_quantities = self.merged_df.groupby('Order ID')['Quantity'].sum().reset_index()
            order_quantities.rename(columns={'Quantity': 'Order_Total_Quantity'}, inplace=True)
            
            self.merged_df = self.merged_df.merge(order_quantities, on='Order ID', how='left')
            
            # 确保所有用于计算的字段都是数值类型
            self.merged_df['Total_Shipping_Cost'] = pd.to_numeric(self.merged_df['Total_Shipping_Cost'], errors='coerce').fillna(0)
            self.merged_df['Order_Total_Quantity'] = pd.to_numeric(self.merged_df['Order_Total_Quantity'], errors='coerce').fillna(1)
            
            # 分摊运费：订单总运费 ÷ 订单总件数 × 该行数量
            self.merged_df['Unit_Shipping_Cost'] = (
                self.merged_df['Total_Shipping_Cost'] / 
                self.merged_df['Order_Total_Quantity'].replace(0, 1)
            )
            
            self.merged_df['Shipping_Cost'] = (
                self.merged_df['Unit_Shipping_Cost'] * 
                self.merged_df['Quantity']
            )
        else:
            self.merged_df['Shipping_Cost'] = 0
            print("缺少必要字段，无法分摊运费")
    
    def identify_free_samples(self):
        """识别免费样品订单"""
        print("正在识别免费样品订单...")
        
        # 通过收入字段 == 0识别免费样品
        revenue_col = None
        revenue_candidates = [
            'SKU Subtotal After Discount', 
            'Subtotal', 
            'Order Amount', 
            'Amount',
            'Total',
            'Revenue',
            'Price',
            'Value',
            'Line Total',
            'Item Total'
        ]
        
        print(f"查找收入字段，可用字段: {list(self.merged_df.columns)}")
        
        for col in revenue_candidates:
            if col in self.merged_df.columns:
                revenue_col = col
                print(f"找到收入字段: {revenue_col}")
                break
        
        if revenue_col:
            self.merged_df['Revenue'] = pd.to_numeric(self.merged_df[revenue_col], errors='coerce').fillna(0)
            self.merged_df['Is_Free_Sample'] = (self.merged_df['Revenue'] == 0)
            
            # 对Free Sample订单，强制佣金为0
            self.merged_df.loc[self.merged_df['Is_Free_Sample'], 'Total_Commission'] = 0
            
            free_sample_count = self.merged_df['Is_Free_Sample'].sum()
            free_sample_rate = self.merged_df['Is_Free_Sample'].mean()
            
            print(f"识别出 {free_sample_count} 个免费样品订单 ({free_sample_rate:.1%})")
        else:
            self.merged_df['Revenue'] = 0
            self.merged_df['Is_Free_Sample'] = False
            print("未找到收入字段，无法识别免费样品")
    
    def calculate_profit_metrics(self):
        """计算利润相关指标"""
        print("正在计算利润指标...")
        
        # 确保Revenue是数值类型
        if 'Revenue' in self.merged_df.columns:
            self.merged_df['Revenue'] = pd.to_numeric(self.merged_df['Revenue'], errors='coerce').fillna(0)
        else:
            self.merged_df['Revenue'] = 0
        
        # 获取SKU单位成本
        if 'Seller SKU' in self.merged_df.columns:
            self.merged_df['Unit_COGS'] = self.merged_df['Seller SKU'].map(self.sku_costs).fillna(0)
        else:
            self.merged_df['Unit_COGS'] = 0
        
        # 确保Quantity是数值类型（如果还没处理过）
        if 'Quantity' in self.merged_df.columns:
            self.merged_df['Quantity'] = pd.to_numeric(self.merged_df['Quantity'], errors='coerce').fillna(0)
            self.merged_df['COGS'] = self.merged_df['Unit_COGS'] * self.merged_df['Quantity']
        else:
            self.merged_df['COGS'] = self.merged_df['Unit_COGS']
        
        # 确保所有用于计算的字段都是数值类型
        numeric_fields = ['Total_Commission', 'Shipping_Cost']
        for field in numeric_fields:
            if field in self.merged_df.columns:
                self.merged_df[field] = pd.to_numeric(self.merged_df[field], errors='coerce').fillna(0)
        
        # 计算平台费
        self.merged_df['Platform_Fee'] = self.merged_df['Revenue'] * self.platform_fee_rate
        
        # 计算毛利润
        self.merged_df['Gross_Profit'] = self.merged_df['Revenue'] - self.merged_df['COGS']
        
        # 计算净利润
        self.merged_df['Net_Profit'] = (
            self.merged_df['Revenue'] - 
            self.merged_df['COGS'] - 
            self.merged_df['Platform_Fee'] - 
            self.merged_df['Shipping_Cost'] - 
            self.merged_df['Total_Commission']
        )
        
        # Free Sample相关成本
        self.merged_df['Free_Sample_COGS'] = np.where(
            self.merged_df['Is_Free_Sample'], 
            self.merged_df['COGS'], 
            0
        )
        
        self.merged_df['Free_Sample_Shipping'] = np.where(
            self.merged_df['Is_Free_Sample'], 
            self.merged_df['Shipping_Cost'], 
            0
        )
        
        self.merged_df['Free_Sample_Commission'] = np.where(
            self.merged_df['Is_Free_Sample'], 
            self.merged_df['Total_Commission'], 
            0
        )
        
        print("利润指标计算完成")
    
    def get_summary_metrics(self, start_date=None, end_date=None):
        """获取汇总指标"""
        if self.merged_df is None:
            return {}
        
        df = self.merged_df.copy()
        
        # 日期筛选
        if start_date and end_date and 'Created Time' in df.columns:
            # 转换日期为pandas datetime以确保类型匹配
            start_date = pd.to_datetime(start_date)
            end_date = pd.to_datetime(end_date)
            df = df[
                (df['Created Time'] >= start_date) & 
                (df['Created Time'] <= end_date)
            ]
        
        # 基础指标
        total_orders = df['Order ID'].nunique() if 'Order ID' in df.columns else len(df)
        total_revenue = df['Revenue'].sum()
        total_quantity = df['Quantity'].sum() if 'Quantity' in df.columns else len(df)
        
        # 成本指标
        total_cogs = df['COGS'].sum()
        total_shipping = df['Shipping_Cost'].sum()
        total_commission = df['Total_Commission'].sum()
        total_platform_fee = df['Platform_Fee'].sum()
        
        # 利润指标
        total_gross_profit = df['Gross_Profit'].sum()
        total_net_profit = df['Net_Profit'].sum()
        
        # Free Sample指标
        free_sample_orders = df['Is_Free_Sample'].sum()
        free_sample_cost = df['Free_Sample_COGS'].sum() + df['Free_Sample_Shipping'].sum()
        
        # 计算比率
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        gross_margin = total_gross_profit / total_revenue if total_revenue > 0 else 0
        net_margin = total_net_profit / total_revenue if total_revenue > 0 else 0
        free_sample_rate = free_sample_orders / total_orders if total_orders > 0 else 0
        
        return {
            'total_orders': total_orders,
            'total_revenue': total_revenue,
            'total_quantity': total_quantity,
            'avg_order_value': avg_order_value,
            'total_cogs': total_cogs,
            'total_shipping': total_shipping,
            'total_commission': total_commission,
            'total_platform_fee': total_platform_fee,
            'total_gross_profit': total_gross_profit,
            'total_net_profit': total_net_profit,
            'gross_margin': gross_margin,
            'net_margin': net_margin,
            'free_sample_orders': free_sample_orders,
            'free_sample_cost': free_sample_cost,
            'free_sample_rate': free_sample_rate
        }
    
    def get_daily_trends(self):
        """获取每日趋势数据"""
        if self.merged_df is None or 'Created Time' not in self.merged_df.columns:
            return pd.DataFrame()
        
        df = self.merged_df.copy()
        df['Date'] = df['Created Time'].dt.date
        
        daily_trends = df.groupby('Date').agg({
            'Order ID': 'nunique',
            'Revenue': 'sum',
            'Quantity': 'sum',
            'Net_Profit': 'sum',
            'Is_Free_Sample': 'sum'
        }).reset_index()
        
        daily_trends.columns = ['Date', 'Orders', 'Revenue', 'Quantity', 'Net_Profit', 'Free_Samples']
        
        return daily_trends
    
    def get_sku_summary(self):
        """获取SKU级别汇总"""
        if self.merged_df is None:
            return pd.DataFrame()
        
        # 检查必要字段是否存在
        if 'Seller SKU' not in self.merged_df.columns:
            print(f"警告: 未找到 'Seller SKU' 字段，可用字段: {list(self.merged_df.columns)}")
            return pd.DataFrame()
        
        # 动态构建聚合字典，只包含存在的字段
        agg_dict = {}
        
        # 基础字段
        if 'Order ID' in self.merged_df.columns:
            agg_dict['Order ID'] = 'nunique'
        if 'Quantity' in self.merged_df.columns:
            agg_dict['Quantity'] = 'sum'
        if 'Revenue' in self.merged_df.columns:
            agg_dict['Revenue'] = 'sum'
        if 'COGS' in self.merged_df.columns:
            agg_dict['COGS'] = 'sum'
        if 'Shipping_Cost' in self.merged_df.columns:
            agg_dict['Shipping_Cost'] = 'sum'
        if 'Total_Commission' in self.merged_df.columns:
            agg_dict['Total_Commission'] = 'sum'
        if 'Platform_Fee' in self.merged_df.columns:
            agg_dict['Platform_Fee'] = 'sum'
        if 'Gross_Profit' in self.merged_df.columns:
            agg_dict['Gross_Profit'] = 'sum'
        if 'Net_Profit' in self.merged_df.columns:
            agg_dict['Net_Profit'] = 'sum'
        if 'Is_Free_Sample' in self.merged_df.columns:
            agg_dict['Is_Free_Sample'] = 'sum'
        
        if not agg_dict:
            print("警告: 没有找到可聚合的字段")
            return pd.DataFrame()
        
        # 检查是否有Product Name字段用于分组
        group_cols = ['Seller SKU']
        if 'Product Name' in self.merged_df.columns:
            # 为每个SKU获取第一个产品名称（通常SKU对应唯一的产品名称）
            agg_dict['Product Name'] = 'first'
            
        sku_summary = self.merged_df.groupby('Seller SKU').agg(agg_dict).reset_index()
        
        # 计算利润率（如果相关字段存在）
        if 'Gross_Profit' in sku_summary.columns and 'Revenue' in sku_summary.columns:
            sku_summary['Gross_Margin'] = sku_summary['Gross_Profit'] / sku_summary['Revenue'].replace(0, 1)
        
        if 'Net_Profit' in sku_summary.columns and 'Revenue' in sku_summary.columns:
            sku_summary['Net_Margin'] = sku_summary['Net_Profit'] / sku_summary['Revenue'].replace(0, 1)
        
        # 排序（如果Net_Profit存在）
        if 'Net_Profit' in sku_summary.columns:
            return sku_summary.sort_values('Net_Profit', ascending=False)
        elif 'Revenue' in sku_summary.columns:
            return sku_summary.sort_values('Revenue', ascending=False)
        else:
            return sku_summary
    
    def run_full_analysis(self):
        """运行完整分析流程"""
        print("开始完整数据分析...")
        
        # 加载所有数据
        self.load_orders_data()
        self.load_commission_data()
        self.load_shipping_data()
        
        # 整合数据
        self.merge_all_data()
        
        print("数据分析完成！")
        return self.merged_df

# 便捷函数
def load_and_analyze_data(data_path="data"):
    """便捷函数：加载并分析数据"""
    analyzer = JulyDataAnalyzer(data_path)
    return analyzer.run_full_analysis(), analyzer 