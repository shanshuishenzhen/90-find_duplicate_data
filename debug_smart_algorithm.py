#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试智能匹配算法的具体计算过程
"""

import pandas as pd
from find_duplicate import DuplicateChecker
from fuzzywuzzy import fuzz
from itertools import permutations

def debug_smart_algorithm():
    """
    调试智能匹配算法的具体计算过程
    """
    print("=== 调试智能匹配算法 ===")
    
    # 创建测试数据
    test_data = {
        '序号': [465, 647],
        '试题（题干）': [
            '霍兰德职业兴趣理论将职业环境分为（    ）。',
            '霍兰德职业兴趣理论将人格类型分为（    ）。'
        ],
        '试题（选项A）': ['3种基本类型', '3种基本类型'],
        '试题（选项B）': ['6种典型类型', '9种复合类型'],
        '试题（选项C）': ['9种复合类型', '6种典型类型'],
        '试题（选项D）': ['12种专业类型', '12种专业类型'],
        '试题（选项E）': ['', ''],
        '正确答案': ['C', 'C']
    }
    
    df = pd.DataFrame(test_data)
    print("测试数据:")
    print(df)
    
    # 创建查重器
    checker = DuplicateChecker()
    checker.config = {
        'mode': 'smart_match',
        'threshold': 80,
        'stem_col': '试题（题干）',
        'option_cols': ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）', '试题（选项E）']
    }
    checker.df = df
    
    row1 = df.iloc[0]
    row2 = df.iloc[1]
    
    print("\n=== 手动计算题干相似度 ===")
    stem1 = str(row1['试题（题干）']).strip()
    stem2 = str(row2['试题（题干）']).strip()
    stem_sim = fuzz.token_set_ratio(stem1, stem2)
    print(f"题干1: {stem1}")
    print(f"题干2: {stem2}")
    print(f"题干相似度: {stem_sim}%")
    
    print("\n=== 手动计算选项相似度（传统方法） ===")
    traditional_options = []
    for col in checker.config['option_cols']:
        opt1 = str(row1[col]).strip()
        opt2 = str(row2[col]).strip()
        if opt1 and opt1.lower() != 'nan' and opt2 and opt2.lower() != 'nan':
            sim = fuzz.token_set_ratio(opt1, opt2)
            traditional_options.append(sim)
            print(f"{col}: '{opt1}' vs '{opt2}' = {sim}%")
        else:
            traditional_options.append(0.0)
            print(f"{col}: 空选项 = 0%")
    
    print(f"传统方法选项相似度: {traditional_options}")
    print(f"传统方法平均相似度: {sum(traditional_options)/len(traditional_options):.1f}%")
    
    print("\n=== 手动计算选项相似度（智能方法） ===")
    # 获取有效选项
    options1 = []
    options2 = []
    
    for col in checker.config['option_cols']:
        opt1 = str(row1[col]).strip()
        opt2 = str(row2[col]).strip()
        
        if opt1 and opt1.lower() != 'nan':
            options1.append(opt1)
        if opt2 and opt2.lower() != 'nan':
            options2.append(opt2)
    
    print(f"有效选项1: {options1}")
    print(f"有效选项2: {options2}")
    
    if len(options1) == len(options2) and len(options1) > 0:
        print("\n尝试所有排列组合:")
        best_total_similarity = 0.0
        best_similarities = [0.0] * len(options1)
        best_perm = None
        
        for perm in permutations(range(len(options2))):
            total_sim = 0.0
            current_similarities = []
            
            print(f"\n排列 {perm}:")
            for i, j in enumerate(perm):
                sim = fuzz.token_set_ratio(options1[i], options2[j])
                current_similarities.append(sim)
                total_sim += sim
                print(f"  选项{i+1} '{options1[i]}' vs 选项{j+1} '{options2[j]}' = {sim}%")
            
            print(f"  总相似度: {total_sim}")
            
            if total_sim > best_total_similarity:
                best_total_similarity = total_sim
                best_similarities = current_similarities[:]
                best_perm = perm
                print(f"  ✓ 新的最佳匹配!")
        
        print(f"\n最佳排列: {best_perm}")
        print(f"最佳相似度: {best_similarities}")
        print(f"最佳总相似度: {best_total_similarity}")
        print(f"最佳平均相似度: {sum(best_similarities)/len(best_similarities):.1f}%")
        
        # 补齐到标准长度
        while len(best_similarities) < len(checker.config['option_cols']):
            best_similarities.append(0.0)
        
        smart_options = best_similarities[:len(checker.config['option_cols'])]
        print(f"智能方法最终结果: {smart_options}")
    
    print("\n=== 使用DuplicateChecker验证 ===")
    stem_sim_check, options_sim_check = checker.calculate_similarity(row1, row2)
    print(f"DuplicateChecker题干相似度: {stem_sim_check}%")
    print(f"DuplicateChecker选项相似度: {options_sim_check}")
    
    print("\n=== 智能匹配判断逻辑 ===")
    threshold = 80
    
    # 过滤掉相似度为0的选项
    valid_options_sim = [sim for sim in options_sim_check if sim > 0]
    print(f"有效选项相似度: {valid_options_sim}")
    
    if len(valid_options_sim) > 0:
        avg_options_sim = sum(valid_options_sim) / len(valid_options_sim)
        print(f"平均选项相似度: {avg_options_sim:.1f}%")
        
        # 检查高相似度选项数量
        high_sim_count = sum(1 for sim in valid_options_sim if sim >= 90)
        total_valid_options = len(valid_options_sim)
        print(f"高相似度选项数量(>=90%): {high_sim_count}/{total_valid_options}")
        
        # 智能匹配条件检查
        condition1 = high_sim_count >= max(2, total_valid_options * 0.6)
        condition2 = avg_options_sim >= 85
        print(f"条件1 (高相似度选项足够): {condition1}")
        print(f"条件2 (平均相似度>=85%): {condition2}")
        
        if condition1 and condition2:
            smart_threshold = max(65, threshold * 0.8)
            print(f"\n启用智能模式!")
            print(f"智能阈值: max(65, {threshold} * 0.8) = {smart_threshold}%")
            print(f"题干相似度 {stem_sim_check}% >= {smart_threshold}%? {stem_sim_check >= smart_threshold}")
            
            if stem_sim_check >= smart_threshold:
                print("✓ 智能匹配判定为重复")
            else:
                print("✗ 智能匹配判定为不重复（题干不达标）")
        else:
            print(f"\n使用标准模式")
            valid_options_ok = all(sim >= threshold for sim in valid_options_sim)
            stem_ok = stem_sim_check >= threshold
            print(f"有效选项达标: {valid_options_ok}")
            print(f"题干达标: {stem_ok}")
            
            if stem_ok and valid_options_ok:
                print("✓ 标准模式判定为重复")
            else:
                print("✗ 标准模式判定为不重复")
    
    print("\n=== 最终验证 ===")
    is_dup = checker.is_duplicate(stem_sim_check, options_sim_check)
    print(f"DuplicateChecker.is_duplicate() 结果: {is_dup}")

if __name__ == '__main__':
    debug_smart_algorithm()