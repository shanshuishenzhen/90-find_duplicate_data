#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试相似度计算过程
详细分析序号465和647题目的相似度计算
"""

import pandas as pd
from find_duplicate import DuplicateChecker
from fuzzywuzzy import fuzz
from itertools import permutations

def debug_similarity_calculation():
    """
    调试相似度计算过程
    """
    print("=== 调试相似度计算过程 ===")
    
    # 创建测试数据
    test_data = {
        '序号': [465, 647],
        '认定点代码': ['B-C-E-004', 'A-B-D-001'],
        '题型代码': ['B（单选题）', 'B（单选题）'],
        '试题（题干）': [
            '霍兰德职业兴趣理论将职业环境分为（    ）。',
            '霍兰德职业兴趣理论将人格类型分为（    ）。'
        ],
        '试题（选项A）': ['3种基本类型', '3种基本类型'],
        '试题（选项B）': ['6种典型类型', '9种复合类型'],
        '试题（选项C）': ['9种复合类型', '6种典型类型'],
        '试题（选项D）': ['12种专业类型', '12种专业类型'],
        '试题（选项E）': ['', ''],
        '【图】及位置': ['', ''],
        '正确答案': ['B', 'C'],
        '难度代码': ['2（易）', '3（中）'],
        '一致性代码': ['5（好）', '5（好）'],
        '解析': ['', '']
    }
    
    df = pd.DataFrame(test_data)
    row1 = df.iloc[0]
    row2 = df.iloc[1]
    
    print("题目1选项:")
    print(f"  A: {row1['试题（选项A）']}")
    print(f"  B: {row1['试题（选项B）']}")
    print(f"  C: {row1['试题（选项C）']}")
    print(f"  D: {row1['试题（选项D）']}")
    
    print("\n题目2选项:")
    print(f"  A: {row2['试题（选项A）']}")
    print(f"  B: {row2['试题（选项B）']}")
    print(f"  C: {row2['试题（选项C）']}")
    print(f"  D: {row2['试题（选项D）']}")
    
    # 手动计算题干相似度
    stem1 = str(row1['试题（题干）']).strip()
    stem2 = str(row2['试题（题干）']).strip()
    stem_sim = fuzz.token_set_ratio(stem1, stem2)
    
    print(f"\n题干相似度计算:")
    print(f"  题干1: {stem1}")
    print(f"  题干2: {stem2}")
    print(f"  相似度: {stem_sim}%")
    
    # 手动计算选项相似度 - 传统方法
    print(f"\n传统方法选项相似度计算:")
    option_cols = ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）']
    traditional_sims = []
    
    for col in option_cols:
        opt1 = str(row1[col]).strip()
        opt2 = str(row2[col]).strip()
        sim = fuzz.token_set_ratio(opt1, opt2)
        traditional_sims.append(sim)
        print(f"  {col}: '{opt1}' vs '{opt2}' = {sim}%")
    
    print(f"  传统方法平均相似度: {sum(traditional_sims)/len(traditional_sims):.1f}%")
    
    # 手动计算选项相似度 - 智能方法
    print(f"\n智能方法选项相似度计算:")
    
    # 获取所有选项
    options1 = []
    options2 = []
    
    for col in option_cols:
        opt1 = str(row1[col]).strip()
        opt2 = str(row2[col]).strip()
        if opt1 and opt1.lower() != 'nan':
            options1.append(opt1)
        if opt2 and opt2.lower() != 'nan':
            options2.append(opt2)
    
    print(f"  选项1: {options1}")
    print(f"  选项2: {options2}")
    
    if len(options1) == len(options2) and len(options1) > 0:
        print(f"\n  尝试所有排列组合:")
        
        best_total_similarity = 0.0
        best_similarities = [0.0] * len(options1)
        best_perm = None
        
        for perm_idx, perm in enumerate(permutations(range(len(options2)))):
            total_sim = 0.0
            current_similarities = []
            
            print(f"    排列{perm_idx + 1}: {perm}")
            
            for i, j in enumerate(perm):
                sim = fuzz.token_set_ratio(options1[i], options2[j])
                current_similarities.append(sim)
                total_sim += sim
                print(f"      选项{i+1} '{options1[i]}' vs 选项{j+1} '{options2[j]}' = {sim}%")
            
            print(f"      总相似度: {total_sim}, 平均: {total_sim/len(options1):.1f}%")
            
            if total_sim > best_total_similarity:
                best_total_similarity = total_sim
                best_similarities = current_similarities[:]
                best_perm = perm
                print(f"      *** 新的最佳匹配! ***")
            
            print()
        
        print(f"  最佳匹配排列: {best_perm}")
        print(f"  最佳相似度: {[f'{sim:.1f}%' for sim in best_similarities]}")
        print(f"  平均相似度: {sum(best_similarities)/len(best_similarities):.1f}%")
        
        # 补齐到标准长度
        while len(best_similarities) < len(option_cols):
            best_similarities.append(0.0)
        
        smart_sims = best_similarities[:len(option_cols)]
        print(f"  最终智能相似度: {[f'{sim:.1f}%' for sim in smart_sims]}")
    
    # 使用DuplicateChecker验证
    print(f"\n=== 使用DuplicateChecker验证 ===")
    
    config = {
        'mode': 'smart_match',
        'threshold': 80,
        'stem_col': '试题（题干）',
        'option_cols': ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）']
    }
    
    checker = DuplicateChecker(config)
    
    # 计算相似度
    calc_stem_sim, calc_options_sim = checker.calculate_similarity(row1, row2)
    
    print(f"DuplicateChecker计算结果:")
    print(f"  题干相似度: {calc_stem_sim:.1f}%")
    print(f"  选项相似度: {[f'{sim:.1f}%' for sim in calc_options_sim]}")
    print(f"  平均选项相似度: {sum(calc_options_sim)/len(calc_options_sim):.1f}%")
    
    # 测试是否重复
    is_dup = checker.is_duplicate(calc_stem_sim, calc_options_sim)
    print(f"  是否重复: {'是' if is_dup else '否'}")
    
    # 分析smart_match逻辑
    avg_options_sim = sum(calc_options_sim) / len(calc_options_sim) if calc_options_sim else 0
    if avg_options_sim >= 95:
        smart_threshold = max(70, 80 * 0.875)
        print(f"  触发智能阈值: {smart_threshold:.1f}% (选项相似度{avg_options_sim:.1f}% >= 95%)")
        print(f"  题干是否达到智能阈值: {'是' if calc_stem_sim >= smart_threshold else '否'} ({calc_stem_sim:.1f}% >= {smart_threshold:.1f}%)")
    else:
        print(f"  未触发智能阈值 (选项相似度{avg_options_sim:.1f}% < 95%)")
        print(f"  需要题干和所有选项都达到80%阈值")
        print(f"  题干达标: {'是' if calc_stem_sim >= 80 else '否'} ({calc_stem_sim:.1f}% >= 80%)")
        print(f"  选项达标: {[f'{'是' if sim >= 80 else '否'}({sim:.1f}%)' for sim in calc_options_sim]}")

if __name__ == '__main__':
    debug_similarity_calculation()