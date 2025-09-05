#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试优化后的相似度计算算法
验证对用户提供的两道题目的相似度计算效果
"""

import pandas as pd
from find_duplicate import DuplicateChecker
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_similarity_calculation():
    """
    测试优化后的相似度计算算法
    """
    print("=" * 80)
    print("测试优化后的相似度计算算法")
    print("=" * 80)
    
    # 创建测试数据 - 用户提供的两道题目
    test_data = {
        '题干': [
            '下列哪项不是影响职业环境适应的因素？',
            '下列哪项不是影响人格类型适应的因素？'
        ],
        'A': [
            '个人兴趣和能力',
            '工作环境和氛围'
        ],
        'B': [
            '工作环境和氛围',
            '个人兴趣和能力'
        ],
        'C': [
            '社会支持系统',
            '社会支持系统'
        ],
        'D': [
            '经济收入水平',
            '经济收入水平'
        ],
        '答案': ['A', 'B']
    }
    
    df = pd.DataFrame(test_data)
    print("测试数据:")
    print(df.to_string(index=False))
    print("\n" + "="*50)
    
    # 初始化查重器
    config = {
        'stem_col': '题干',
        'option_cols': ['A', 'B', 'C', 'D'],
        'answer_col': '答案',
        'question_threshold': 80,
        'options_threshold': 80,
        'mode': 'full'
    }
    
    checker = DuplicateChecker(config)
    
    # 测试新的智能相似度计算
    row1 = df.iloc[0]
    row2 = df.iloc[1]
    
    print("\n题目1:")
    print(f"题干: {row1['题干']}")
    print(f"选项: A={row1['A']}, B={row1['B']}, C={row1['C']}, D={row1['D']}")
    print(f"答案: {row1['答案']}")
    
    print("\n题目2:")
    print(f"题干: {row2['题干']}")
    print(f"选项: A={row2['A']}, B={row2['B']}, C={row2['C']}, D={row2['D']}")
    print(f"答案: {row2['答案']}")
    
    # 计算相似度
    stem_sim, options_sim = checker.calculate_similarity(row1, row2)
    
    print("\n" + "="*50)
    print("优化后的相似度计算结果:")
    print(f"题干相似度: {stem_sim:.2f}%")
    print(f"选项相似度: {[f'{sim:.2f}%' for sim in options_sim]}")
    print(f"平均选项相似度: {sum(options_sim)/len(options_sim):.2f}%")
    
    # 测试是否被判定为重复
    is_dup = checker.is_duplicate(stem_sim, options_sim)
    print(f"\n是否被判定为重复: {is_dup}")
    
    # 测试不同阈值下的结果
    print("\n" + "="*50)
    print("不同阈值下的重复判定结果:")
    
    thresholds = [70, 75, 80, 85, 90]
    for threshold in thresholds:
        checker.config['question_threshold'] = threshold
        checker.config['options_threshold'] = threshold
        is_dup = checker.is_duplicate(stem_sim, options_sim)
        print(f"阈值 {threshold}%: {'重复' if is_dup else '不重复'}")
    
    # 比较传统方法和智能方法的差异
    print("\n" + "="*50)
    print("传统方法 vs 智能方法对比:")
    
    # 传统方法计算
    traditional_options_sim = checker._calculate_options_similarity_traditional(row1, row2)
    print(f"传统方法选项相似度: {[f'{sim:.2f}%' for sim in traditional_options_sim]}")
    print(f"传统方法平均相似度: {sum(traditional_options_sim)/len(traditional_options_sim):.2f}%")
    
    # 智能方法计算
    smart_options_sim = checker._calculate_options_similarity_smart(row1, row2)
    print(f"智能方法选项相似度: {[f'{sim:.2f}%' for sim in smart_options_sim]}")
    print(f"智能方法平均相似度: {sum(smart_options_sim)/len(smart_options_sim):.2f}%")
    
    # 分析选项内容
    print("\n" + "="*50)
    print("选项内容分析:")
    options1 = [row1['A'], row1['B'], row1['C'], row1['D']]
    options2 = [row2['A'], row2['B'], row2['C'], row2['D']]
    
    print("题目1选项:", options1)
    print("题目2选项:", options2)
    
    # 检查选项内容是否相同（忽略顺序）
    set1 = set(options1)
    set2 = set(options2)
    print(f"\n选项内容是否完全相同（忽略顺序）: {set1 == set2}")
    print(f"相同选项: {set1 & set2}")
    print(f"题目1独有选项: {set1 - set2}")
    print(f"题目2独有选项: {set2 - set1}")
    
    return stem_sim, options_sim, is_dup

if __name__ == "__main__":
    test_similarity_calculation()