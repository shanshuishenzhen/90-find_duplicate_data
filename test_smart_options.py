#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试智能选项匹配算法
"""

import pandas as pd
from find_duplicate import DuplicateChecker

def test_smart_options():
    print("=== 测试智能选项匹配算法 ===")
    
    # 创建测试数据
    data = {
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
    
    df = pd.DataFrame(data)
    
    # 创建DuplicateChecker实例
    config = {'threshold': 80, 'mode': 'smart_match'}
    checker = DuplicateChecker(config)
    
    # 手动设置配置
    checker.config['stem_col'] = '试题（题干）'
    checker.config['option_cols'] = ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）', '试题（选项E）']
    
    # 获取两行数据
    row1 = df.iloc[0]
    row2 = df.iloc[1]
    
    print("\n=== 测试传统选项匹配 ===")
    traditional_options = checker._calculate_options_similarity_traditional(row1, row2)
    print(f"传统匹配结果: {traditional_options}")
    print(f"传统匹配平均值: {sum(traditional_options) / len(traditional_options):.1f}%")
    
    print("\n=== 测试智能选项匹配 ===")
    smart_options = checker._calculate_options_similarity_smart(row1, row2)
    print(f"智能匹配结果: {smart_options}")
    print(f"智能匹配平均值: {sum(smart_options) / len(smart_options):.1f}%")
    
    print("\n=== 测试calculate_similarity方法 ===")
    stem_sim, options_sim = checker.calculate_similarity(row1, row2)
    print(f"题干相似度: {stem_sim}%")
    print(f"选项相似度: {options_sim}")
    print(f"选项平均相似度: {sum(options_sim) / len(options_sim):.1f}%")
    
    print("\n=== 测试is_duplicate方法 ===")
    result = checker.is_duplicate(stem_sim, options_sim)
    print(f"是否重复: {result}")
    
    # 详细分析新的智能匹配逻辑
    threshold = 80
    valid_options_sim = [sim for sim in options_sim if sim > 0]
    
    print(f"\n=== 新智能匹配逻辑分析 ===")
    print(f"所有选项相似度: {options_sim}")
    print(f"有效选项相似度: {valid_options_sim}")
    
    if len(valid_options_sim) > 0:
        avg_valid_options_sim = sum(valid_options_sim) / len(valid_options_sim)
        high_sim_count = sum(1 for sim in valid_options_sim if sim >= 90)
        total_valid_options = len(valid_options_sim)
        
        print(f"有效选项平均相似度: {avg_valid_options_sim:.1f}%")
        print(f"高相似度选项数量(>=90%): {high_sim_count}/{total_valid_options}")
        print(f"需要的最少高相似度选项: {max(2, total_valid_options * 0.6):.1f}")
        
        # 检查是否启用智能模式
        smart_mode_enabled = (high_sim_count >= max(2, total_valid_options * 0.6)) and avg_valid_options_sim >= 85
        print(f"启用智能模式: {smart_mode_enabled}")
        
        if smart_mode_enabled:
            smart_threshold = max(65, threshold * 0.8)
            print(f"智能题干阈值: {smart_threshold}%")
            print(f"题干相似度 {stem_sim}% >= {smart_threshold}%: {stem_sim >= smart_threshold}")
        else:
            print("使用标准阈值")
            stem_ok = stem_sim >= threshold
            valid_options_ok = all(sim >= threshold for sim in valid_options_sim)
            print(f"题干达标: {stem_ok}")
            print(f"有效选项达标: {valid_options_ok}")
            print(f"最终结果: {stem_ok and valid_options_ok}")
    else:
        print("没有有效选项，只检查题干")
        print(f"题干相似度 {stem_sim}% >= {threshold}%: {stem_sim >= threshold}")

if __name__ == '__main__':
    test_smart_options()