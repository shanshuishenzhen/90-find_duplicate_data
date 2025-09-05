#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查用户数据和智能匹配算法
"""

import pandas as pd
import sys
import os
from find_duplicate import DuplicateChecker

def check_user_data():
    """检查用户数据中序号465和647的题目"""
    try:
        # 读取用户的原始文件
        file_path = "uploads/RLZY-3-LL-新增题目-2_查重结果.xlsx"
        if not os.path.exists(file_path):
            print(f"文件不存在: {file_path}")
            return
        
        df = pd.read_excel(file_path)
        print(f"文件读取成功，共{len(df)}行数据")
        print(f"列名: {list(df.columns)}")
        
        # 查找序号465和647的题目
        target_rows = [465, 647]
        
        for row_num in target_rows:
            # 尝试不同的可能列名
            possible_index_cols = ['序号', '题号', 'index', 'ID', '编号']
            found = False
            
            for col in possible_index_cols:
                if col in df.columns:
                    row_data = df[df[col] == row_num]
                    if not row_data.empty:
                        print(f"\n=== 序号{row_num}的题目 ===")
                        print(row_data.to_string())
                        found = True
                        break
            
            if not found:
                # 如果没有找到序号列，尝试按行号查找
                if row_num <= len(df):
                    print(f"\n=== 第{row_num}行的题目 ===")
                    print(df.iloc[row_num-1].to_string())
                else:
                    print(f"\n序号{row_num}未找到")
        
        return df
        
    except Exception as e:
        print(f"读取文件时出错: {e}")
        return None

def test_smart_match_algorithm():
    """测试智能匹配算法"""
    print("\n=== 测试智能匹配算法 ===")
    
    try:
        # 创建测试数据
        test_data = {
            '题干': [
                '以下关于Python编程语言的描述，正确的是（）',
                '以下关于Java编程语言的描述，正确的是（）'
            ],
            'A': ['Python是解释型语言', 'Java是编译型语言'],
            'B': ['Python是编译型语言', 'Java是解释型语言'],
            'C': ['Python不支持面向对象', 'Java不支持面向对象'],
            'D': ['Python语法复杂', 'Java语法简单'],
            '答案': ['A', 'A']
        }
        
        df = pd.DataFrame(test_data)
        
        # 测试不同模式
        modes = ['question_only', 'options_only', 'full', 'smart_match']
        thresholds = [70, 80, 90]
        
        for mode in modes:
            for threshold in thresholds:
                print(f"\n--- 模式: {mode}, 阈值: {threshold}% ---")
                
                config = {
                    'mode': mode,
                    'threshold': threshold,
                    'question_threshold': threshold,
                    'options_threshold': threshold
                }
                
                try:
                    # 创建新的查重器实例
                    finder = DuplicateChecker(config)
                    
                    # 保存测试数据到临时文件
                    temp_file = 'temp_test_data.xlsx'
                    df.to_excel(temp_file, index=False)
                    
                    # 加载数据
                    if finder.load_data(temp_file):
                        # 执行查重
                        if finder.find_duplicates():
                            summary = finder.get_summary()
                            print(f"发现重复题目: {summary['duplicate_pairs']}对")
                            print(f"重复行数: {summary['duplicate_rows']}")
                            print(f"重复率: {summary['duplicate_rate']}")
                            
                            # 查看结果数据
                            repeat_col = f'重复标记_{threshold}%'
                            if repeat_col in finder.df.columns:
                                duplicates = finder.df[finder.df[repeat_col] == '重复']
                                if len(duplicates) > 0:
                                    print("重复题目详情:")
                                    for idx, row in duplicates.iterrows():
                                        print(f"  行{idx}: {row['题干'][:50]}...")
                        else:
                            print("查重执行失败")
                    else:
                        print("数据加载失败")
                    
                    # 清理临时文件
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                        
                except Exception as e:
                    print(f"测试模式{mode}时出错: {e}")
                    import traceback
                    traceback.print_exc()
        
    except Exception as e:
        print(f"测试智能匹配算法时出错: {e}")

def check_gui_modes():
    """检查GUI中的模式选项"""
    print("\n=== 检查GUI模式选项 ===")
    
    try:
        with open('main_gui.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        # 查找模式选项
        if 'smart_match' in content:
            print("✓ GUI中包含smart_match模式")
        else:
            print("✗ GUI中缺少smart_match模式")
            
        if '智能匹配' in content:
            print("✓ GUI中包含智能匹配选项")
        else:
            print("✗ GUI中缺少智能匹配选项")
            
        # 查找模式映射
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'mode_mapping' in line or '模式映射' in line:
                print(f"第{i+1}行: {line.strip()}")
                # 显示接下来几行
                for j in range(1, 6):
                    if i+j < len(lines):
                        print(f"第{i+j+1}行: {lines[i+j].strip()}")
                break
                
    except Exception as e:
        print(f"检查GUI文件时出错: {e}")

if __name__ == "__main__":
    print("开始检查用户数据和智能匹配算法...")
    
    # 检查用户数据
    df = check_user_data()
    
    # 测试智能匹配算法
    test_smart_match_algorithm()
    
    # 检查GUI模式
    check_gui_modes()
    
    print("\n检查完成！")