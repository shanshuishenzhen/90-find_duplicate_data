#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试智能匹配模式
详细分析智能匹配模式的执行过程
"""

import pandas as pd
from find_duplicate import DuplicateChecker
import logging

# 配置日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def debug_smart_match():
    """
    调试智能匹配模式的具体执行过程
    """
    print("=== 智能匹配模式调试 ===")
    print("="*80)
    
    # 创建测试数据
    user_data = {
        '序号': [465, 647],
        '试题（题干）': [
            '霍兰德职业兴趣理论将职业环境分为（    ）。',
            '霍兰德职业兴趣理论将人格类型分为（    ）。'
        ],
        '试题（选项A）': ['3种基本类型', '3种基本类型'],
        '试题（选项B）': ['6种典型类型', '9种复合类型'],
        '试题（选项C）': ['9种复合类型', '6种典型类型'],
        '试题（选项D）': ['12种专业类型', '12种专业类型'],
        '试题（选项E）': ['', '']
    }
    
    df = pd.DataFrame(user_data)
    test_file = 'debug_test_data.xlsx'
    df.to_excel(test_file, index=False)
    
    print(f"测试数据：")
    print(f"题目465: {df.iloc[0]['试题（题干）']}")
    print(f"题目647: {df.iloc[1]['试题（题干）']}")
    print()
    
    # 配置智能匹配模式
    config = {
        'threshold': 80,
        'mode': 'smart_match'
    }
    
    print(f"配置参数: {config}")
    print()
    
    # 创建查重器
    checker = DuplicateChecker(config)
    
    # 加载数据
    if not checker.load_data(test_file):
        print("数据加载失败！")
        return
    
    print(f"数据加载成功，共 {len(checker.df)} 行")
    print()
    
    # 手动计算相似度
    row1 = checker.df.iloc[0]
    row2 = checker.df.iloc[1]
    
    print("=== 手动相似度计算 ===")
    print("-" * 50)
    
    # 手动计算题干相似度
    from fuzzywuzzy import fuzz
    stem1 = str(row1['试题（题干）']).strip()
    stem2 = str(row2['试题（题干）']).strip()
    stem_sim = fuzz.token_set_ratio(stem1, stem2)
    
    # 手动计算选项相似度
    option_cols = ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）', '试题（选项E）']
    options_sim = []
    for col in option_cols:
        opt1 = str(row1[col]).strip()
        opt2 = str(row2[col]).strip()
        sim = fuzz.token_set_ratio(opt1, opt2)
        options_sim.append(sim)
    
    avg_options_sim = sum(options_sim) / len(options_sim) if options_sim else 0
    
    print(f"题干相似度: {stem_sim:.1f}%")
    print(f"选项相似度: {[f'{sim:.1f}%' for sim in options_sim]}")
    print(f"平均选项相似度: {avg_options_sim:.1f}%")
    print()
    
    # 测试is_duplicate方法
    print("=== is_duplicate方法测试 ===")
    print("-" * 50)
    
    is_dup = checker.is_duplicate(stem_sim, options_sim)
    print(f"is_duplicate结果: {is_dup}")
    
    # 详细分析智能匹配逻辑
    print("\n=== 智能匹配逻辑分析 ===")
    print("-" * 50)
    
    threshold = config['threshold']
    print(f"设定阈值: {threshold}%")
    print(f"平均选项相似度: {avg_options_sim:.1f}%")
    
    if avg_options_sim >= 95:
        smart_threshold = max(70, threshold * 0.875)
        print(f"选项相似度 >= 95%，启用智能阈值")
        print(f"智能阈值: max(70, {threshold} * 0.875) = {smart_threshold:.1f}%")
        print(f"题干相似度 {stem_sim:.1f}% >= {smart_threshold:.1f}%? {stem_sim >= smart_threshold}")
        
        if stem_sim >= smart_threshold:
            print("✓ 智能匹配模式判定为重复")
        else:
            print("✗ 智能匹配模式判定为不重复（题干不达标）")
    else:
        print(f"选项相似度 < 95%，使用标准阈值")
        print(f"题干相似度 {stem_sim:.1f}% >= {threshold}%? {stem_sim >= threshold}")
        print(f"所有选项相似度 >= {threshold}%? {all(sim >= threshold for sim in options_sim)}")
        
        if stem_sim >= threshold and all(sim >= threshold for sim in options_sim):
            print("✓ 标准模式判定为重复")
        else:
            print("✗ 标准模式判定为不重复")
    
    print()
    
    # 执行完整查重流程
    print("=== 完整查重流程测试 ===")
    print("-" * 50)
    
    if checker.find_duplicates():
        summary = checker.get_summary()
        duplicate_pairs = summary.get('duplicate_pairs', 0)
        print(f"查重完成，发现 {duplicate_pairs} 对重复项")
        
        if duplicate_pairs > 0:
            print("重复项详情:")
            for i, j, similarity in checker.results:
                print(f"  行{i+1} 与 行{j+1}: 相似度 {similarity:.1f}%")
        else:
            print("未发现重复项")
    else:
        print("查重执行失败")
    
    print()
    
    # 测试不同阈值下的结果
    print("=== 不同阈值测试 ===")
    print("-" * 50)
    
    for test_threshold in [70, 75, 80, 85, 90]:
        test_config = {
            'threshold': test_threshold,
            'mode': 'smart_match'
        }
        
        test_checker = DuplicateChecker(test_config)
        if test_checker.load_data(test_file):
            test_row1 = test_checker.df.iloc[0]
            test_row2 = test_checker.df.iloc[1]
            
            # 重新计算相似度
            test_stem1 = str(test_row1['试题（题干）']).strip()
            test_stem2 = str(test_row2['试题（题干）']).strip()
            test_stem_sim = fuzz.token_set_ratio(test_stem1, test_stem2)
            
            test_options_sim = []
            for col in option_cols:
                test_opt1 = str(test_row1[col]).strip()
                test_opt2 = str(test_row2[col]).strip()
                test_sim = fuzz.token_set_ratio(test_opt1, test_opt2)
                test_options_sim.append(test_sim)
            
            test_is_dup = test_checker.is_duplicate(test_stem_sim, test_options_sim)
            
            print(f"阈值 {test_threshold}%: {'重复' if test_is_dup else '不重复'}")
    
    print()
    print("调试完成！")

if __name__ == '__main__':
    debug_smart_match()