#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化的智能匹配测试
"""

import pandas as pd
from find_duplicate import DuplicateChecker
from fuzzywuzzy import fuzz

def simple_test():
    print("=== 简化智能匹配测试 ===")
    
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
    
    # 手动计算相似度
    stem1 = '霍兰德职业兴趣理论将职业环境分为（    ）。'
    stem2 = '霍兰德职业兴趣理论将人格类型分为（    ）。'
    stem_sim = fuzz.token_set_ratio(stem1, stem2)
    
    options1 = ['3种基本类型', '6种典型类型', '9种复合类型', '12种专业类型', '']
    options2 = ['3种基本类型', '9种复合类型', '6种典型类型', '12种专业类型', '']
    
    options_sim = []
    for i in range(5):
        sim = fuzz.token_set_ratio(options1[i], options2[i])
        options_sim.append(sim)
    
    print(f"题干相似度: {stem_sim}%")
    print(f"选项相似度: {options_sim}")
    
    avg_options_sim = sum(options_sim) / len(options_sim)
    print(f"平均选项相似度: {avg_options_sim:.1f}%")
    
    # 测试智能匹配逻辑
    threshold = 80
    print(f"\n阈值: {threshold}%")
    
    if avg_options_sim >= 95:
        smart_threshold = max(70, threshold * 0.875)
        print(f"选项相似度 >= 95%，启用智能阈值: {smart_threshold}%")
        result = stem_sim >= smart_threshold
        print(f"题干相似度 {stem_sim}% >= {smart_threshold}%? {result}")
    else:
        print(f"选项相似度 < 95%，使用标准阈值")
        stem_ok = stem_sim >= threshold
        options_ok = all(sim >= threshold for sim in options_sim)
        result = stem_ok and options_ok
        print(f"题干达标: {stem_ok}, 选项达标: {options_ok}")
    
    print(f"\n最终判定: {'重复' if result else '不重复'}")
    
    # 使用DuplicateChecker验证
    print("\n=== DuplicateChecker验证 ===")
    config = {'threshold': 80, 'mode': 'smart_match'}
    checker = DuplicateChecker(config)
    
    checker_result = checker.is_duplicate(stem_sim, options_sim)
    print(f"DuplicateChecker结果: {'重复' if checker_result else '不重复'}")
    
if __name__ == '__main__':
    simple_test()