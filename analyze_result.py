#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析查重结果文件
查看实际使用的配置参数和结果
"""

import pandas as pd
import os

def analyze_duplicate_result():
    """
    分析查重结果文件
    """
    result_file = r"d:\90-find_duplicate_data\uploads\RLZY-3-LL-新增题目-2_查重结果.xlsx"
    
    if not os.path.exists(result_file):
        print(f"文件不存在: {result_file}")
        return
    
    try:
        # 读取Excel文件的所有工作表
        excel_file = pd.ExcelFile(result_file)
        print(f"工作表列表: {excel_file.sheet_names}")
        
        # 读取主要工作表
        for sheet_name in excel_file.sheet_names:
            print(f"\n{'='*60}")
            print(f"工作表: {sheet_name}")
            print(f"{'='*60}")
            
            df = pd.read_excel(result_file, sheet_name=sheet_name)
            print(f"行数: {len(df)}")
            print(f"列数: {len(df.columns)}")
            print(f"列名: {list(df.columns)}")
            
            # 查看前几行数据
            print("\n前5行数据:")
            print(df.head())
            
            # 查找包含阈值信息的列
            threshold_cols = [col for col in df.columns if '阈值' in str(col) or '%' in str(col)]
            if threshold_cols:
                print(f"\n包含阈值信息的列: {threshold_cols}")
            
            # 查找匹配相关的列
            match_cols = [col for col in df.columns if '匹配' in str(col) or '重复' in str(col)]
            if match_cols:
                print(f"\n匹配相关的列: {match_cols}")
                
                # 统计匹配状态
                for col in match_cols:
                    if col in df.columns:
                        print(f"\n{col} 的值分布:")
                        print(df[col].value_counts())
            
            # 查找序号465和647的数据
            if '序号' in df.columns:
                target_rows = df[df['序号'].isin([465, 647])]
                if not target_rows.empty:
                    print(f"\n找到目标题目 (序号465和647):")
                    print(target_rows[['序号', '试题（题干）']].to_string())
                    
                    # 查看这两道题的匹配状态
                    for col in match_cols:
                        if col in target_rows.columns:
                            print(f"\n{col}:")
                            for idx, row in target_rows.iterrows():
                                print(f"序号{row['序号']}: {row[col]}")
            
            print("\n" + "-"*60)
            
    except Exception as e:
        print(f"读取文件时出错: {e}")
        import traceback
        traceback.print_exc()

def find_config_info():
    """
    从结果文件中推断配置信息
    """
    print("\n" + "="*80)
    print("推断配置信息")
    print("="*80)
    
    result_file = r"d:\90-find_duplicate_data\uploads\RLZY-3-LL-新增题目-2_查重结果.xlsx"
    
    try:
        # 读取第一个工作表
        df = pd.read_excel(result_file, sheet_name=0)
        
        # 从列名中提取阈值信息
        for col in df.columns:
            if '%' in str(col):
                print(f"发现阈值相关列: {col}")
                # 尝试从列名中提取阈值
                import re
                threshold_match = re.search(r'(\d+)%', str(col))
                if threshold_match:
                    threshold = threshold_match.group(1)
                    print(f"推断的阈值: {threshold}%")
        
        # 查看是否有模式信息
        mode_keywords = ['question_only', 'options_only', 'full', '题干', '选项', '完整']
        for col in df.columns:
            for keyword in mode_keywords:
                if keyword in str(col).lower():
                    print(f"可能的模式信息: {col}")
                    
    except Exception as e:
        print(f"推断配置信息时出错: {e}")

if __name__ == "__main__":
    analyze_duplicate_result()
    find_config_info()