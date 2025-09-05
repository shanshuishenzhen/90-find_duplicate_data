#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试GUI界面的smart_match模式功能

功能：
- 验证GUI界面中新增的检测模式选项
- 测试smart_match模式对用户提供题目的识别效果
- 对比不同模式下的查重结果
"""

import pandas as pd
import os
from pathlib import Path

# 导入查重模块
try:
    from find_duplicate import DuplicateChecker
except ImportError as e:
    print(f"导入错误: {e}")
    exit(1)

def create_test_data():
    """
    创建测试数据文件
    包含用户提到的两道相似题目
    """
    # 用户提供的两道题目数据
    test_data = {
        '试题（题干）': [
            '根据霍兰德职业环境理论，下列哪种人格类型的人喜欢与人交往、善于表达、关心社会问题？',
            '根据霍兰德人格类型理论，下列哪种人格类型的人喜欢与人交往、善于表达、关心社会问题？'
        ],
        '试题（选项A）': ['现实型', '现实型'],
        '试题（选项B）': ['研究型', '研究型'], 
        '试题（选项C）': ['艺术型', '艺术型'],
        '试题（选项D）': ['社会型', '社会型'],
        '试题（选项E）': ['企业型', '企业型'],
        '正确答案': ['D', 'D'],
        '解析': ['社会型人格的人喜欢与人交往', '社会型人格的人喜欢与人交往']
    }
    
    df = pd.DataFrame(test_data)
    
    # 保存测试文件
    test_file = 'test_gui_data.xlsx'
    df.to_excel(test_file, index=False)
    print(f"测试数据已创建: {test_file}")
    
    return test_file

def test_different_modes(test_file):
    """
    测试不同检测模式的效果
    
    参数:
        test_file (str): 测试数据文件路径
    """
    print("\n=== 测试不同检测模式的效果 ===")
    
    modes = ['full', 'smart_match', 'question_only', 'options_only']
    threshold = 80
    
    for mode in modes:
        print(f"\n--- 测试模式: {mode} ---")
        
        try:
            # 配置查重参数
            config = {
                'file_path': test_file,
                'threshold': threshold,
                'mode': mode
            }
            
            checker = DuplicateChecker(config)
            
            # 执行查重流程
            if not checker.load_data(test_file):
                print(f"模式 {mode}: 数据加载失败")
                continue
            
            if not checker.find_duplicates():
                print(f"模式 {mode}: 查重检测失败")
                continue
            
            # 获取结果摘要
            summary = checker.get_summary()
            
            print(f"模式 {mode} 结果:")
            print(f"  总题目数: {summary.get('total_rows', 'N/A')}")
            print(f"  重复题目数: {summary.get('duplicate_rows', 'N/A')}")
            print(f"  重复率: {summary.get('duplicate_rate', 'N/A')}")
            print(f"  重复对数: {summary.get('duplicate_pairs', 'N/A')}")
            
            # 检查是否识别为重复
            is_duplicate_found = summary.get('duplicate_pairs', 0) > 0
            print(f"  是否识别为重复: {'是' if is_duplicate_found else '否'}")
            
            # 保存结果文件
            output_file = f'test_result_{mode}.xlsx'
            if checker.save_results(output_file):
                print(f"  结果已保存: {output_file}")
            
        except Exception as e:
            print(f"模式 {mode} 测试失败: {e}")

def analyze_similarity_details(test_file):
    """
    分析相似度计算的详细信息
    
    参数:
        test_file (str): 测试数据文件路径
    """
    print("\n=== 相似度计算详细分析 ===")
    
    try:
        # 使用smart_match模式进行详细分析
        config = {
            'file_path': test_file,
            'threshold': 80,
            'mode': 'smart_match'
        }
        
        checker = DuplicateChecker(config)
        
        if not checker.load_data(test_file):
            print("数据加载失败")
            return
        
        # 手动计算两道题目的相似度
        if len(checker.df) >= 2:
            row1 = checker.df.iloc[0]
            row2 = checker.df.iloc[1]
            
            # 计算相似度
            stem_sim, options_sim = checker.calculate_similarity(row1, row2)
            
            print(f"题干相似度: {stem_sim:.2f}%")
            print(f"选项平均相似度: {options_sim:.2f}%")
            
            # 测试是否匹配
            is_match = checker.is_duplicate(stem_sim, options_sim)
            print(f"是否判定为重复: {'是' if is_match else '否'}")
            
            # 显示题干内容对比
            print(f"\n题干对比:")
            print(f"题目1: {row1['试题（题干）']}")
            print(f"题目2: {row2['试题（题干）']}")
            
            # 显示选项内容对比
            print(f"\n选项对比:")
            option_cols = ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）', '试题（选项E）']
            for col in option_cols:
                if col in row1 and col in row2:
                    print(f"{col}: '{row1[col]}' vs '{row2[col]}'")
        
    except Exception as e:
        print(f"相似度分析失败: {e}")

def main():
    """
    主测试函数
    """
    print("GUI Smart Match 模式测试")
    print("=" * 50)
    
    # 创建测试数据
    test_file = create_test_data()
    
    try:
        # 测试不同模式
        test_different_modes(test_file)
        
        # 分析相似度详情
        analyze_similarity_details(test_file)
        
        print("\n=== 测试总结 ===")
        print("1. smart_match模式应该能够识别这两道题目为重复")
        print("2. 选项内容完全相同，只是顺序不同")
        print("3. 题干只有一个词不同（'职业环境' vs '人格类型'）")
        print("4. 智能匹配算法应该给出高相似度评分")
        
    finally:
        # 清理测试文件
        try:
            if os.path.exists(test_file):
                os.remove(test_file)
                print(f"\n已清理测试文件: {test_file}")
        except:
            pass

if __name__ == "__main__":
    main()