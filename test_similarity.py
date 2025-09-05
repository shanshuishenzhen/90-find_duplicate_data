#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：分析两道题目的相似度计算
用于分析为什么查重功能没有识别出这两道相似的题目
"""

import pandas as pd
import sys
import os
from fuzzywuzzy import fuzz

# 添加当前目录到路径，以便导入find_duplicate模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from find_duplicate import DuplicateChecker

def test_similarity_calculation():
    """
    测试两道题目的相似度计算
    """
    print("=" * 80)
    print("测试两道题目的相似度计算")
    print("=" * 80)
    
    # 题目1（序号465）
    question1 = {
        '试题（题干）': '霍兰德职业兴趣理论将职业环境分为（    ）。',
        '试题（选项A）': '3种基本类型',
        '试题（选项B）': '6种典型类型',
        '试题（选项C）': '9种复合类型',
        '试题（选项D）': '12种专业类型',
        '试题（选项E）': ''
    }
    
    # 题目2（序号647）
    question2 = {
        '试题（题干）': '霍兰德职业兴趣理论将人格类型分为（    ）。',
        '试题（选项A）': '3种基本类型',
        '试题（选项B）': '9种复合类型',
        '试题（选项C）': '6种典型类型',
        '试题（选项D）': '12种专业类型',
        '试题（选项E）': ''
    }
    
    print("题目1（序号465）：")
    print(f"题干：{question1['试题（题干）']}")
    print(f"选项A：{question1['试题（选项A）']}")
    print(f"选项B：{question1['试题（选项B）']}")
    print(f"选项C：{question1['试题（选项C）']}")
    print(f"选项D：{question1['试题（选项D）']}")
    print()
    
    print("题目2（序号647）：")
    print(f"题干：{question2['试题（题干）']}")
    print(f"选项A：{question2['试题（选项A）']}")
    print(f"选项B：{question2['试题（选项B）']}")
    print(f"选项C：{question2['试题（选项C）']}")
    print(f"选项D：{question2['试题（选项D）']}")
    print()
    
    # 创建DataFrame
    df1 = pd.DataFrame([question1])
    df2 = pd.DataFrame([question2])
    
    # 测试不同阈值下的相似度计算
    thresholds = [70, 80, 90]
    modes = ['question_only', 'options_only', 'full']
    
    for threshold in thresholds:
        print(f"\n{'='*60}")
        print(f"阈值：{threshold}%")
        print(f"{'='*60}")
        
        for mode in modes:
            print(f"\n--- 模式：{mode} ---")
            
            # 创建DuplicateChecker实例
            config = {
                'threshold': threshold,
                'mode': mode
            }
            
            checker = DuplicateChecker(config)
            
            # 计算相似度
            stem_sim, options_sim = checker.calculate_similarity(df1.iloc[0], df2.iloc[0])
            
            print(f"题干相似度：{stem_sim:.2f}%")
            print(f"选项相似度：{options_sim}")
            
            if options_sim:
                avg_options_sim = sum(options_sim) / len(options_sim)
                print(f"平均选项相似度：{avg_options_sim:.2f}%")
            
            # 判断是否为重复
            is_duplicate = checker.is_duplicate(stem_sim, options_sim)
            print(f"是否判定为重复：{is_duplicate}")
            
            # 详细分析判定逻辑
            if mode == 'question_only':
                print(f"判定条件：题干相似度 >= {threshold}% ({stem_sim:.2f}% >= {threshold}% = {stem_sim >= threshold})")
            elif mode == 'options_only':
                all_options_match = all(sim >= threshold for sim in options_sim)
                print(f"判定条件：所有选项相似度 >= {threshold}% ({all_options_match})")
                for i, sim in enumerate(options_sim):
                    print(f"  选项{chr(65+i)}：{sim:.2f}% >= {threshold}% = {sim >= threshold}")
            else:  # full mode
                stem_match = stem_sim >= threshold
                all_options_match = all(sim >= threshold for sim in options_sim)
                print(f"判定条件：题干相似度 >= {threshold}% AND 所有选项相似度 >= {threshold}%")
                print(f"  题干：{stem_sim:.2f}% >= {threshold}% = {stem_match}")
                print(f"  选项：{all_options_match}")
                for i, sim in enumerate(options_sim):
                    print(f"    选项{chr(65+i)}：{sim:.2f}% >= {threshold}% = {sim >= threshold}")

def test_detailed_similarity():
    """
    详细测试相似度计算方法
    """
    print("\n" + "=" * 80)
    print("详细相似度计算分析")
    print("=" * 80)
    
    # 题干比较
    stem1 = '霍兰德职业兴趣理论将职业环境分为（    ）。'
    stem2 = '霍兰德职业兴趣理论将人格类型分为（    ）。'
    
    print("\n--- 题干相似度分析 ---")
    print(f"题干1：{stem1}")
    print(f"题干2：{stem2}")
    
    # 使用不同的fuzzywuzzy方法
    ratio = fuzz.ratio(stem1, stem2)
    partial_ratio = fuzz.partial_ratio(stem1, stem2)
    token_sort_ratio = fuzz.token_sort_ratio(stem1, stem2)
    token_set_ratio = fuzz.token_set_ratio(stem1, stem2)
    
    print(f"fuzz.ratio: {ratio}%")
    print(f"fuzz.partial_ratio: {partial_ratio}%")
    print(f"fuzz.token_sort_ratio: {token_sort_ratio}%")
    print(f"fuzz.token_set_ratio: {token_set_ratio}% (程序使用的方法)")
    
    # 选项比较
    options1 = ['3种基本类型', '6种典型类型', '9种复合类型', '12种专业类型']
    options2 = ['3种基本类型', '9种复合类型', '6种典型类型', '12种专业类型']
    
    print("\n--- 选项相似度分析 ---")
    print("题目1选项：", options1)
    print("题目2选项：", options2)
    
    for i, (opt1, opt2) in enumerate(zip(options1, options2)):
        sim = fuzz.token_set_ratio(opt1, opt2)
        print(f"选项{chr(65+i)}：'{opt1}' vs '{opt2}' = {sim}%")

def analyze_why_not_detected():
    """
    分析为什么这两道题目没有被检测出来
    """
    print("\n" + "=" * 80)
    print("分析为什么没有被检测出来")
    print("=" * 80)
    
    print("\n可能的原因：")
    print("1. 题干相似度不够高（'职业环境' vs '人格类型'）")
    print("2. 选项顺序不同导致相似度降低")
    print("3. 阈值设置过高")
    print("4. 检测模式不适合这种情况")
    
    print("\n建议：")
    print("1. 降低相似度阈值")
    print("2. 改进选项匹配算法，考虑选项内容而非位置")
    print("3. 使用更智能的文本相似度算法")
    print("4. 添加语义相似度检测")

if __name__ == "__main__":
    try:
        test_similarity_calculation()
        test_detailed_similarity()
        analyze_why_not_detected()
        print("\n" + "=" * 80)
        print("测试完成")
        print("=" * 80)
    except Exception as e:
        print(f"测试过程中出现错误：{e}")
        import traceback
        traceback.print_exc()