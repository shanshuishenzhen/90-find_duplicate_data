#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试用户提供的具体题目
"""

import sys
import os
import pandas as pd
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from find_duplicate import DuplicateChecker

def test_user_questions():
    """测试用户提供的两道题目"""
    
    # 用户提供的两道题目（转换为pandas Series）
    question1 = pd.Series({
        '题型代码': 'B（单选题）',
        '试题（题干）': '霍兰德职业兴趣理论将职业环境分为（    ）。',
        '试题（选项A）': '3种基本类型',
        '试题（选项B）': '6种典型类型', 
        '试题（选项C）': '9种复合类型',
        '试题（选项D）': '12种专业类型',
        '试题（选项E）': '',
        '正确答案': 'B'
    })
    
    question2 = pd.Series({
        '题型代码': 'B（单选题）',
        '试题（题干）': '霍兰德职业兴趣理论将人格类型分为（    ）。',
        '试题（选项A）': '3种基本类型',
        '试题（选项B）': '9种复合类型',
        '试题（选项C）': '6种典型类型', 
        '试题（选项D）': '12种专业类型',
        '试题（选项E）': '',
        '正确答案': 'C'
    })
    
    print("=== 测试用户提供的题目 ===")
    print(f"题目1: {question1['试题（题干）']}")
    print(f"选项: A.{question1['试题（选项A）']} B.{question1['试题（选项B）']} C.{question1['试题（选项C）']} D.{question1['试题（选项D）']}")
    print(f"正确答案: {question1['正确答案']}")
    print()
    print(f"题目2: {question2['试题（题干）']}")
    print(f"选项: A.{question2['试题（选项A）']} B.{question2['试题（选项B）']} C.{question2['试题（选项C）']} D.{question2['试题（选项D）']}")
    print(f"正确答案: {question2['正确答案']}")
    print()
    
    # 测试不同阈值下的结果
    thresholds = [80, 85, 90]
    
    for threshold in thresholds:
        print(f"=== 阈值 {threshold}% 测试 ===")
        
        # 创建查重器（设置智能匹配模式和对应阈值）
        checker = DuplicateChecker()
        checker.config['mode'] = 'smart_match'
        checker.config['threshold'] = threshold
        
        # 计算相似度
        stem_sim, options_sim = checker.calculate_similarity(question1, question2)
        print(f"题干相似度: {stem_sim:.1f}%")
        print(f"选项相似度: {options_sim}")
        
        # 检查是否重复（智能匹配模式已内置在is_duplicate方法中）
        is_dup = checker.is_duplicate(stem_sim, options_sim)
        print(f"是否重复: {is_dup}")
        
        # 详细分析智能匹配逻辑
        valid_options_sim = [sim for sim in options_sim if sim > 0]
        
        if len(valid_options_sim) > 0:
            avg_valid_options_sim = sum(valid_options_sim) / len(valid_options_sim)
            high_sim_count = sum(1 for sim in valid_options_sim if sim >= 90)
            total_valid_options = len(valid_options_sim)
            
            print(f"有效选项平均相似度: {avg_valid_options_sim:.1f}%")
            print(f"高相似度选项数量(>=90%): {high_sim_count}/{total_valid_options}")
            
            # 检查是否启用智能模式
            smart_mode_enabled = (high_sim_count >= max(2, total_valid_options * 0.6)) and avg_valid_options_sim >= 85
            print(f"启用智能模式: {smart_mode_enabled}")
            
            if smart_mode_enabled:
                smart_threshold = max(65, threshold * 0.8)
                print(f"智能题干阈值: {smart_threshold}%")
                print(f"题干达标: {stem_sim >= smart_threshold}")
            else:
                print("使用标准阈值")
                stem_ok = stem_sim >= threshold
                valid_options_ok = all(sim >= threshold for sim in valid_options_sim)
                print(f"题干达标: {stem_ok}")
                print(f"有效选项达标: {valid_options_ok}")
        
        print()

if __name__ == '__main__':
    test_user_questions()