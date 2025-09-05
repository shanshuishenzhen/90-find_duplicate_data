#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
分析题目相似度的详细情况
"""

from fuzzywuzzy import fuzz

def analyze_similarity():
    print("=== 题目相似度详细分析 ===")
    
    # 题目数据
    stem1 = '霍兰德职业兴趣理论将职业环境分为（    ）。'
    stem2 = '霍兰德职业兴趣理论将人格类型分为（    ）。'
    
    options1 = ['3种基本类型', '6种典型类型', '9种复合类型', '12种专业类型', '']
    options2 = ['3种基本类型', '9种复合类型', '6种典型类型', '12种专业类型', '']
    
    print("\n=== 题干分析 ===")
    print(f"题干1: {stem1}")
    print(f"题干2: {stem2}")
    print(f"token_set_ratio: {fuzz.token_set_ratio(stem1, stem2)}%")
    print(f"ratio: {fuzz.ratio(stem1, stem2)}%")
    print(f"partial_ratio: {fuzz.partial_ratio(stem1, stem2)}%")
    print(f"token_sort_ratio: {fuzz.token_sort_ratio(stem1, stem2)}%")
    
    # 分析题干的关键差异
    print("\n关键差异:")
    print("- '职业环境' vs '人格类型'")
    print("- 其他部分完全相同")
    
    print("\n=== 选项分析 ===")
    for i in range(5):
        if options1[i] or options2[i]:  # 跳过空选项
            sim = fuzz.token_set_ratio(options1[i], options2[i])
            print(f"选项{chr(65+i)}: '{options1[i]}' vs '{options2[i]}' = {sim}%")
    
    print("\n=== 选项重排分析 ===")
    # 检查选项是否只是重新排列
    set1 = set(opt for opt in options1 if opt.strip())
    set2 = set(opt for opt in options2 if opt.strip())
    
    print(f"题目1的选项集合: {set1}")
    print(f"题目2的选项集合: {set2}")
    print(f"选项集合是否相同: {set1 == set2}")
    
    if set1 == set2:
        print("\n*** 发现：两道题目的选项完全相同，只是顺序不同！***")
        print("这表明这是同一道题目的不同版本")
        
        # 计算选项重排后的相似度
        print("\n=== 智能选项匹配 ===")
        max_matches = 0
        best_mapping = []
        
        # 为每个选项找到最佳匹配
        for opt1 in options1:
            if not opt1.strip():
                continue
            best_match = 0
            best_opt = ''
            for opt2 in options2:
                if not opt2.strip():
                    continue
                sim = fuzz.token_set_ratio(opt1, opt2)
                if sim > best_match:
                    best_match = sim
                    best_opt = opt2
            if best_match == 100:
                max_matches += 1
            print(f"'{opt1}' -> '{best_opt}' ({best_match}%)")
        
        print(f"\n完全匹配的选项数量: {max_matches}/4")
        
        if max_matches >= 3:  # 至少3个选项完全匹配
            print("\n*** 建议：这两道题目应该被认定为重复 ***")
            print("理由：")
            print("1. 题干主题相同（霍兰德职业兴趣理论）")
            print("2. 选项内容完全相同，只是顺序不同")
            print("3. 这是典型的题目变体")

if __name__ == '__main__':
    analyze_similarity()