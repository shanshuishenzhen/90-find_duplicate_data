#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试用户实际数据的查重功能
"""

import pandas as pd
import sys
import os
from find_duplicate import DuplicateChecker

def test_user_data_with_smart_match():
    """测试用户数据的智能匹配功能"""
    print("=== 测试用户数据的智能匹配功能 ===")
    
    user_file = "uploads/RLZY-3-LL-新增题目-2_查重结果.xlsx"
    
    if not os.path.exists(user_file):
        print(f"文件不存在: {user_file}")
        return
    
    # 读取用户数据
    try:
        df = pd.read_excel(user_file)
        print(f"文件读取成功，共{len(df)}行数据")
        print(f"列名: {list(df.columns)}")
        
        # 查找序号465和647的题目
        target_rows = [465, 647]
        
        print("\n=== 目标题目内容 ===")
        for row_num in target_rows:
            # 尝试不同的可能列名
            possible_index_cols = ['序号', '题号', 'index', 'ID', '编号']
            found = False
            
            for col in possible_index_cols:
                if col in df.columns:
                    row_data = df[df[col] == row_num]
                    if not row_data.empty:
                        print(f"\n序号{row_num}:")
                        row = row_data.iloc[0]
                        # 显示题干和选项
                        for col_name in df.columns:
                            if '题干' in col_name or col_name in ['A', 'B', 'C', 'D', 'E']:
                                print(f"  {col_name}: {row[col_name]}")
                        found = True
                        break
            
            if not found:
                print(f"序号{row_num}未找到")
        
        # 测试不同的查重模式
        modes_to_test = [
            {'mode': 'smart_match', 'threshold': 70},
            {'mode': 'smart_match', 'threshold': 75},
            {'mode': 'smart_match', 'threshold': 80},
            {'mode': 'full', 'threshold': 70},
            {'mode': 'full', 'threshold': 80}
        ]
        
        print("\n=== 测试不同查重模式 ===")
        
        for test_config in modes_to_test:
            print(f"\n--- 模式: {test_config['mode']}, 阈值: {test_config['threshold']}% ---")
            
            try:
                # 创建查重器实例
                checker = DuplicateChecker(test_config)
                
                # 加载数据
                if checker.load_data(user_file):
                    print(f"数据加载成功，共{len(checker.df)}行")
                    
                    # 执行查重
                    if checker.find_duplicates():
                        summary = checker.get_summary()
                        print(f"查重完成:")
                        print(f"  总行数: {summary['total_rows']}")
                        print(f"  重复行数: {summary['duplicate_rows']}")
                        print(f"  重复对数: {summary['duplicate_pairs']}")
                        print(f"  重复率: {summary['duplicate_rate']}")
                        
                        # 检查序号465和647是否被标记为重复
                        repeat_col = f'重复标记_{test_config["threshold"]}%'
                        detail_col = f'相似度详情_{test_config["threshold"]}%'
                        
                        if repeat_col in checker.df.columns:
                            # 查找目标行
                            for row_num in target_rows:
                                for col in possible_index_cols:
                                    if col in checker.df.columns:
                                        target_rows_data = checker.df[checker.df[col] == row_num]
                                        if not target_rows_data.empty:
                                            row_idx = target_rows_data.index[0]
                                            repeat_status = checker.df.at[row_idx, repeat_col]
                                            detail_info = checker.df.at[row_idx, detail_col] if detail_col in checker.df.columns else '无详情'
                                            print(f"  序号{row_num}: {repeat_status} - {detail_info}")
                                            break
                        
                        # 保存结果文件
                        output_file = f'test_result_{test_config["mode"]}_{test_config["threshold"]}.xlsx'
                        if checker.save_results(output_file):
                            print(f"  结果已保存: {output_file}")
                    else:
                        print("查重执行失败")
                else:
                    print("数据加载失败")
                    
            except Exception as e:
                print(f"测试失败: {e}")
                import traceback
                traceback.print_exc()
        
    except Exception as e:
        print(f"读取用户数据失败: {e}")
        import traceback
        traceback.print_exc()

def check_gui_smart_match_option():
    """检查GUI中的智能匹配选项"""
    print("\n=== 检查GUI智能匹配选项 ===")
    
    try:
        with open('main_gui.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 查找智能匹配相关代码
        lines = content.split('\n')
        
        print("查找智能匹配相关代码:")
        for i, line in enumerate(lines):
            if '智能匹配' in line or 'smart_match' in line:
                print(f"第{i+1}行: {line.strip()}")
        
        # 查找模式选择相关代码
        print("\n查找模式选择相关代码:")
        for i, line in enumerate(lines):
            if 'mode_var' in line or 'mode_mapping' in line or 'get_mode' in line:
                print(f"第{i+1}行: {line.strip()}")
                # 显示接下来几行
                for j in range(1, 4):
                    if i+j < len(lines) and lines[i+j].strip():
                        print(f"第{i+j+1}行: {lines[i+j].strip()}")
                print()
                
    except Exception as e:
        print(f"检查GUI文件失败: {e}")

if __name__ == "__main__":
    print("开始测试用户数据的查重功能...")
    
    # 测试用户数据
    test_user_data_with_smart_match()
    
    # 检查GUI选项
    check_gui_smart_match_option()
    
    print("\n测试完成！")