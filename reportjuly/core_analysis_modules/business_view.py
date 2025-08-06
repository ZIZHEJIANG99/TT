"""
产品业务视图生成模块 - business_view.py
处理SKU与产品映射，生成产品线级别的业务视图
"""

import pandas as pd
import json
from pathlib import Path

class ProductBusinessView:
    def __init__(self):
        """初始化产品业务视图生成器"""
        
        # SKU到产品的映射关系
        # 基于常见的产品命名规律构建映射
        self.sku_to_product_mapping = {
            # Milkflow系列
            'FG0660-01': 'MilkFlow Softchews, Fenugreek, Chocolate Raspberry 28 ct',
            'FG0670-01': 'MilkFlow Softchews, Fenugreek, Berry, 28 ct',
            
            # 其他产品系列
            'FB0201-04': 'MF Orange Mango (FG0076-03) + (x2) MF Berry Chew (FG0670-01)', 
            'FB0201-05': 'MF Orange Mango (FG0076-03) +  MF Berry Chew (FG0670-01) + Duck Toy (FP0047-01)',
            'FB0201-06': 'MF Orange Mango (FG0076-03) +  MF Berry Chew (FG0670-01) +Tote Bag (FP0046-01)',
            'FB0235-01': 'Milkflow Softchews, Fenugreek, Choc Raspberry 28 ct (2)',
            
            'FG0066-01': 'Shrinkx Belly (S/M) Nude - Poly Bag',
            'FG0066-02': 'Shrinkx Belly (L/XL) Nude - Poly Bag', 
            'FG0066-03': 'Shrinkx Belly (S/M) Black - Poly Bag',
            'FG0066-04': 'Shrinkx Belly (L/XL) Black - Poly Bag',
            
            'FG0074-04': 'Milkflow, Fenugreek-Free Moringa+, (16-Pack), Drink Mix, Elderberry Lemonade, (Immunity)',
            'FG0076-03': 'Milkflow Drink Mix, Fenugreek, (16-Pack), Orange Mango, (Immunity)',
            'FG0076-04': 'Milkflow Drink Mix, Fenugreek, (16-Pack), Chocolate, (Energy)',
            
            'FG0220-01': 'Shrinkx Belly Bamboo, (S/M) 25" - 44", 9" Item, Black, Retail Carton',
            'FG0220-02': 'Shrinkx Belly Bamboo, (L/XL) 45" - 52”, 9" Item, Black, Retail Carton',
            
            'FG0300-13': 'UpSpring, Stomach Settle Morning Sickness, Lemon Ginger, Hard Drops, 28 Count, Retail Pouch --- (4-Pack Master Only)',
            'FG0300-12': 'Stomach Settle® Nausea Relief Drops, Mint, 28',
            'FG0030-04': 'S/M (pant size 2-8) - Black',
            'FG0030-05': 'L/XL (pant size 10-16) - Black',
            'FG0030-06': '1X/2X (pant size 18-24) - Black',

        }
        
        # 产品分类
        self.product_categories = {
            'Milkflow Softchews': 'Lactation Support',
            'Milkflow Plus': 'Lactation Support',
            'Belly Boost Bundle 4-pack': 'Digestive Health',
            'Belly Boost Bundle 5-pack': 'Digestive Health', 
            'Belly Boost Bundle 6-pack': 'Digestive Health',
            'Free Sample Pack': 'Marketing',
            'Free Sample - Basic': 'Marketing',
            'Free Sample - Standard': 'Marketing',
            'Free Sample - Premium': 'Marketing',
            'Free Sample - Deluxe': 'Marketing',
            'Digestive Support': 'Digestive Health',
            'Immune Boost 3-pack': 'Immune Support',
            'Immune Boost 4-pack': 'Immune Support', 
            'Prenatal Support Base': 'Prenatal Care',
            'Prenatal Support Plus': 'Prenatal Care',
            'Energy Mix Light': 'Energy & Nutrition',
            'Energy Mix Standard': 'Energy & Nutrition'
        }
        
    def classify_product_by_sku(self, seller_sku, product_name=""):
        """基于SKU前缀和产品名称的动态分类逻辑"""
        if pd.isna(seller_sku):
            return "Other Products"
        
        seller_sku_upper = str(seller_sku).upper().strip()
        product_name_lower = str(product_name).lower() if product_name else ""
        
        # 基于SKU前缀的分类逻辑
        if seller_sku_upper.startswith('FG0076') or seller_sku_upper.startswith('FG0074'):
            return "MilkFlow Drink Mix"
        elif seller_sku_upper.startswith('FG0660') or seller_sku_upper.startswith('FG0670') or seller_sku_upper.startswith('FB0235'):
            return "MilkFlow Soft Chews"
        elif seller_sku_upper.startswith('FG0030'):
            return "C-Panty"
        elif seller_sku_upper.startswith('FG0220') or seller_sku_upper.startswith('FG0066') or seller_sku_upper.startswith('FB0215'):
            return "Shrinkx Belly Wrap"
        elif seller_sku_upper.startswith('FG0300') or seller_sku_upper.startswith('FG0538'):
            return "Stomach Settle"
        elif "pick up your free gift" in product_name_lower:
            return "Bundle"
        else:
            return "Other Products"
    
    def get_product_category(self, product_line):
        """根据产品线获取产品分类"""
        category_mapping = {
            "MilkFlow Drink Mix": "Lactation Support",
            "MilkFlow Soft Chews": "Lactation Support", 
            "C-Panty": "Maternity Wear",
            "Shrinkx Belly Wrap": "Postpartum Care",
            "Stomach Settle": "Digestive Health",
            "Bundle": "Marketing",
            "Other Products": "Other"
        }
        return category_mapping.get(product_line, "Other")
        
    def add_product_mapping_to_dataframe(self, df):
        """为数据框添加产品映射信息"""
        if 'Seller SKU' not in df.columns:
            print("警告: 数据框中缺少 'Seller SKU' 列")
            return df
            
        df_mapped = df.copy()
        
        # 使用动态分类逻辑确定产品线
        # 检查是否有Product Name列用于辅助分类
        product_name_col = None
        for col in ['Product Name', 'Product_Name', 'product_name']:
            if col in df_mapped.columns:
                product_name_col = col
                break
        
        if product_name_col:
            df_mapped['Product_Line'] = df_mapped.apply(
                lambda row: self.classify_product_by_sku(row['Seller SKU'], row[product_name_col]), 
                axis=1
            )
        else:
            df_mapped['Product_Line'] = df_mapped['Seller SKU'].apply(
                lambda sku: self.classify_product_by_sku(sku)
            )
        
        # 添加产品分类
        df_mapped['Product_Category'] = df_mapped['Product_Line'].apply(self.get_product_category)
        
        # 保持向后兼容性：Product_Name = Product_Line
        df_mapped['Product_Name'] = df_mapped['Product_Line']
        
        return df_mapped
    
    def generate_product_summary(self, df):
        """生成产品级别的业务汇总"""
        if df is None or df.empty:
            return pd.DataFrame()
        
        # 先添加产品映射
        df_with_products = self.add_product_mapping_to_dataframe(df)
        
        # 按产品分组汇总
        product_columns = {
            'Order ID': 'nunique',
            'Quantity': 'sum',
            'Revenue': 'sum',
            'COGS': 'sum',
            'Shipping_Cost': 'sum',
            'Total_Commission': 'sum',
            'Platform_Fee': 'sum',
            'Gross_Profit': 'sum',
            'Net_Profit': 'sum',
            'Is_Free_Sample': 'sum'
        }
        
        # 检查列是否存在
        available_columns = {k: v for k, v in product_columns.items() if k in df_with_products.columns}
        
        if not available_columns:
            print("警告: 没有找到可用于汇总的列")
            return pd.DataFrame()
        
        product_summary = df_with_products.groupby(['Product_Line']).agg(available_columns).reset_index()
        
        # 重命名列
        new_column_names = []
        for col in product_summary.columns:
            if isinstance(col, tuple):
                new_column_names.append(col[0])
            else:
                new_column_names.append(col)
        product_summary.columns = new_column_names
        
        # 计算利润率
        if 'Revenue' in product_summary.columns and 'Gross_Profit' in product_summary.columns:
            product_summary['Gross_Margin'] = product_summary['Gross_Profit'] / product_summary['Revenue'].replace(0, 1)
        
        if 'Revenue' in product_summary.columns and 'Net_Profit' in product_summary.columns:
            product_summary['Net_Margin'] = product_summary['Net_Profit'] / product_summary['Revenue'].replace(0, 1)
        
        # 按净利润排序
        if 'Net_Profit' in product_summary.columns:
            product_summary = product_summary.sort_values('Net_Profit', ascending=False)
        
        return product_summary
    
    def generate_category_summary(self, df):
        """生成产品分类级别的业务汇总"""
        if df is None or df.empty:
            return pd.DataFrame()
        
        # 先添加产品映射
        df_with_products = self.add_product_mapping_to_dataframe(df)
        
        # 按产品分类分组汇总
        category_columns = {
            'Order ID': 'nunique',
            'Quantity': 'sum', 
            'Revenue': 'sum',
            'COGS': 'sum',
            'Shipping_Cost': 'sum',
            'Total_Commission': 'sum',
            'Platform_Fee': 'sum',
            'Gross_Profit': 'sum',
            'Net_Profit': 'sum',
            'Is_Free_Sample': 'sum'
        }
        
        # 检查列是否存在
        available_columns = {k: v for k, v in category_columns.items() if k in df_with_products.columns}
        
        if not available_columns:
            return pd.DataFrame()
        
        category_summary = df_with_products.groupby('Product_Category').agg(available_columns).reset_index()
        
        # 重命名列
        new_column_names = []
        for col in category_summary.columns:
            if isinstance(col, tuple):
                new_column_names.append(col[0])
            else:
                new_column_names.append(col)
        category_summary.columns = new_column_names
        
        # 计算利润率和占比
        if 'Revenue' in category_summary.columns:
            total_revenue = category_summary['Revenue'].sum()
            category_summary['Revenue_Share'] = category_summary['Revenue'] / total_revenue if total_revenue > 0 else 0
            
            if 'Gross_Profit' in category_summary.columns:
                category_summary['Gross_Margin'] = category_summary['Gross_Profit'] / category_summary['Revenue'].replace(0, 1)
            
            if 'Net_Profit' in category_summary.columns:
                category_summary['Net_Margin'] = category_summary['Net_Profit'] / category_summary['Revenue'].replace(0, 1)
        
        # 按收入占比排序
        if 'Revenue' in category_summary.columns:
            category_summary = category_summary.sort_values('Revenue', ascending=False)
        
        return category_summary
    
    def get_top_products(self, df, metric='Revenue', top_n=10):
        """获取表现最好的产品"""
        product_summary = self.generate_product_summary(df)
        
        if product_summary.empty or metric not in product_summary.columns:
            return pd.DataFrame()
        
        return product_summary.nlargest(top_n, metric)
    
    def get_bottom_products(self, df, metric='Net_Profit', bottom_n=5):
        """获取表现最差的产品"""
        product_summary = self.generate_product_summary(df)
        
        if product_summary.empty or metric not in product_summary.columns:
            return pd.DataFrame()
        
        return product_summary.nsmallest(bottom_n, metric)
    
    def analyze_free_sample_products(self, df):
        """分析免费样品产品的表现"""
        if df is None or df.empty:
            return pd.DataFrame()
        
        # 先添加产品映射
        df_with_products = self.add_product_mapping_to_dataframe(df)
        
        # 筛选免费样品
        if 'Is_Free_Sample' not in df_with_products.columns:
            return pd.DataFrame()
        
        free_sample_df = df_with_products[df_with_products['Is_Free_Sample'] == True]
        
        if free_sample_df.empty:
            return pd.DataFrame()
        
        # 按产品汇总免费样品数据
        sample_summary = free_sample_df.groupby(['Product_Line']).agg({
            'Order ID': 'nunique',
            'Quantity': 'sum',
            'COGS': 'sum',
            'Shipping_Cost': 'sum'
        }).reset_index()
        
        # 计算样品总成本
        sample_summary['Total_Sample_Cost'] = sample_summary['COGS'] + sample_summary['Shipping_Cost']
        
        # 按总成本排序
        sample_summary = sample_summary.sort_values('Total_Sample_Cost', ascending=False)
        
        return sample_summary
    
    def generate_business_insights(self, df):
        """生成业务洞察"""
        insights = {}
        
        # 产品汇总
        product_summary = self.generate_product_summary(df)
        category_summary = self.generate_category_summary(df)
        
        if not product_summary.empty:
            insights['total_products'] = len(product_summary)
            
            if 'Revenue' in product_summary.columns:
                insights['top_revenue_product'] = product_summary.iloc[0]['Product_Line']
                insights['top_revenue_amount'] = product_summary.iloc[0]['Revenue']
            
            if 'Net_Profit' in product_summary.columns:
                profitable_products = product_summary[product_summary['Net_Profit'] > 0]
                insights['profitable_products_count'] = len(profitable_products)
                insights['loss_making_products_count'] = len(product_summary) - len(profitable_products)
        
        if not category_summary.empty:
            insights['total_categories'] = len(category_summary)
            
            if 'Revenue' in category_summary.columns:
                insights['top_category'] = category_summary.iloc[0]['Product_Category']
                insights['top_category_revenue'] = category_summary.iloc[0]['Revenue']
                insights['top_category_share'] = category_summary.iloc[0]['Revenue_Share'] if 'Revenue_Share' in category_summary.columns else 0
        
        # 免费样品分析
        sample_analysis = self.analyze_free_sample_products(df)
        if not sample_analysis.empty:
            insights['free_sample_products'] = len(sample_analysis)
            insights['total_sample_cost'] = sample_analysis['Total_Sample_Cost'].sum()
            insights['top_sample_product'] = sample_analysis.iloc[0]['Product_Line']
        
        return insights
    
    def export_business_view(self, df, output_path="business_view_report.xlsx"):
        """导出完整的业务视图报告"""
        if df is None or df.empty:
            print("没有数据可导出")
            return
        
        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # 产品汇总
                product_summary = self.generate_product_summary(df)
                if not product_summary.empty:
                    product_summary.to_excel(writer, sheet_name='Product Summary', index=False)
                
                # 分类汇总
                category_summary = self.generate_category_summary(df)
                if not category_summary.empty:
                    category_summary.to_excel(writer, sheet_name='Category Summary', index=False)
                
                # 免费样品分析
                sample_analysis = self.analyze_free_sample_products(df)
                if not sample_analysis.empty:
                    sample_analysis.to_excel(writer, sheet_name='Free Sample Analysis', index=False)
                
                # 带产品映射的明细数据
                df_with_products = self.add_product_mapping_to_dataframe(df)
                df_with_products.to_excel(writer, sheet_name='Detailed Data', index=False)
                
            print(f"业务视图报告已导出至: {output_path}")
            
        except Exception as e:
            print(f"导出失败: {e}")

def create_business_view(df):
    """便捷函数：创建业务视图"""
    bv = ProductBusinessView()
    return bv.generate_product_summary(df), bv.generate_category_summary(df), bv 