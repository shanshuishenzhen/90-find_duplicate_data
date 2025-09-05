#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
读取用户Excel文件的内容
"""

import pandas as pd
import os

def read_user_excel():
    """读取用户的Excel文件并显示内容"""
    user_file = "uploads/RLZY-3-LL-新增题目-2_查重结果.xlsx"
    
    if not os.path.exists(user_file):
        print(f"文件不存在: {user_file}")
        return
    
    try:
        # 读取Excel文件
        df = pd.read_excel(user_file)
        print(f"文件读取成功，共{len(df)}行数据")
        print(f"列名: {list(df.columns)}")
        
        # 显示前几行数据
        print("\n=== 前5行数据 ===")
        print(df.head())
        
        # 查找序号465和647的题目
        target_rows = [465, 647]
        
        print("\n=== 查找目标题目 ===")
        
        # 尝试不同的可能列名来找到序号列
        possible_index_cols = ['序号', '题号', 'index', 'ID', '编号', '行号']
        index_col = None
        
        for col in possible_index_cols:
            if col in df.columns:
                index_col = col
                print(f"找到序号列: {col}")
                break
        
        if index_col is None:
            # 如果没有找到序号列，使用行索引
            print("未找到序号列，使用行索引")
            for row_num in target_rows:
                if row_num <= len(df):
                    print(f"\n第{row_num}行数据:")
                    row = df.iloc[row_num-1]  # 行索引从0开始
                    for col_name in df.columns:
                        print(f"  {col_name}: {row[col_name]}")
                else:
                    print(f"第{row_num}行不存在")
        else:
            # 使用序号列查找
            for row_num in target_rows:
                row_data = df[df[index_col] == row_num]
                if not row_data.empty:
                    print(f"\n序号{row_num}的数据:")
                    row = row_data.iloc[0]
                    for col_name in df.columns:
                        print(f"  {col_name}: {row[col_name]}")
                else:
                    print(f"序号{row_num}未找到")
        
        # 查找题干和选项相关的列
        print("\n=== 题干和选项相关列 ===")
        question_cols = []
        option_cols = []
        
        for col in df.columns:
            if '题干' in str(col) or '题目' in str(col):
                question_cols.append(col)
            elif any(opt in str(col) for opt in ['选项A', '选项B', '选项C', '选项D', '选项E', 'A', 'B', 'C', 'D', 'E']):
                option_cols.append(col)
        
        print(f"题干相关列: {question_cols}")
        print(f"选项相关列: {option_cols}")
        
        # 如果找到了目标行，显示题干和选项内容
        if index_col:
            print("\n=== 目标题目的题干和选项 ===")
            for row_num in target_rows:
                row_data = df[df[index_col] == row_num]
                if not row_data.empty:
                    print(f"\n序号{row_num}:")
                    row = row_data.iloc[0]
                    
                    # 显示题干
                    for col in question_cols:
                        print(f"  题干({col}): {row[col]}")
                    
                    # 显示选项
                    for col in option_cols:
                        print(f"  选项({col}): {row[col]}")
        
    except Exception as e:
        print(f"读取文件失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    read_user_excel()