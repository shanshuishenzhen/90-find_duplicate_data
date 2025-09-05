#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析序号726和728题目的重复度判断机制
详细计算相似度并解释判断逻辑
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from find_duplicate import DuplicateChecker
from fuzzywuzzy import fuzz
import itertools
import pandas as pd

def analyze_questions_726_728():
    """
    分析序号726和728题目的重复度判断机制
    """
    print("=" * 80)
    print("序号726和728题目重复度判断分析")
    print("=" * 80)
    
    # 题目数据
    question_726 = {
        '序号': 726,
        '试题（题干）': '在市场经济条件下，职业道德的核心功能是（    ）。',
        '试题（选项A）': '降低企业运营成本',
        '试题（选项B）': '替代法律法规的强制性约束',
        '试题（选项C）': '调节从业人员与企业、客户及社会的关系',
        '试题（选项D）': '提高个人学历水平',
        '正确答案': 'C'
    }
    
    question_728 = {
        '序号': 728,
        '试题（题干）': '职业道德在市场经济条件下的核心功能是（    ）。',
        '试题（选项A）': '降低企业生产成本',
        '试题（选项B）': '替代法律法规的约束作用',
        '试题（选项C）': '提高个人学历水平',
        '试题（选项D）': '调节从业人员与社会、企业的关系',
        '正确答案': 'D'
    }
    
    print("\n题目726:")
    print(f"题干: {question_726['试题（题干）']}")
    print(f"选项A: {question_726['试题（选项A）']}")
    print(f"选项B: {question_726['试题（选项B）']}")
    print(f"选项C: {question_726['试题（选项C）']}")
    print(f"选项D: {question_726['试题（选项D）']}")
    print(f"正确答案: {question_726['正确答案']}")
    
    print("\n题目728:")
    print(f"题干: {question_728['试题（题干）']}")
    print(f"选项A: {question_728['试题（选项A）']}")
    print(f"选项B: {question_728['试题（选项B）']}")
    print(f"选项C: {question_728['试题（选项C）']}")
    print(f"选项D: {question_728['试题（选项D）']}")
    print(f"正确答案: {question_728['正确答案']}")
    
    # 1. 题干相似度分析
    print("\n" + "=" * 50)
    print("1. 题干相似度分析")
    print("=" * 50)
    
    question1 = question_726['试题（题干）']
    question2 = question_728['试题（题干）']
    
    # 使用不同的相似度算法
    ratio = fuzz.ratio(question1, question2)
    partial_ratio = fuzz.partial_ratio(question1, question2)
    token_sort_ratio = fuzz.token_sort_ratio(question1, question2)
    token_set_ratio = fuzz.token_set_ratio(question1, question2)
    
    print(f"题干1: {question1}")
    print(f"题干2: {question2}")
    print(f"\n相似度计算结果:")
    print(f"  - fuzz.ratio: {ratio}%")
    print(f"  - fuzz.partial_ratio: {partial_ratio}%")
    print(f"  - fuzz.token_sort_ratio: {token_sort_ratio}%")
    print(f"  - fuzz.token_set_ratio: {token_set_ratio}%")
    
    # DuplicateChecker使用token_set_ratio
    question_similarity = token_set_ratio
    print(f"\n系统使用的题干相似度: {question_similarity}%")
    
    # 2. 选项相似度分析
    print("\n" + "=" * 50)
    print("2. 选项相似度分析")
    print("=" * 50)
    
    options1 = [
        question_726['试题（选项A）'],
        question_726['试题（选项B）'],
        question_726['试题（选项C）'],
        question_726['试题（选项D）']
    ]
    
    options2 = [
        question_728['试题（选项A）'],
        question_728['试题（选项B）'],
        question_728['试题（选项C）'],
        question_728['试题（选项D）']
    ]
    
    print("选项对比:")
    for i, (opt1, opt2) in enumerate(zip(options1, options2)):
        similarity = fuzz.token_set_ratio(opt1, opt2)
        print(f"  选项{chr(65+i)}: {opt1} vs {opt2} -> {similarity}%")
    
    # 传统选项相似度计算（按顺序对比）
    traditional_similarities = []
    for opt1, opt2 in zip(options1, options2):
        if opt1.strip() and opt2.strip():
            similarity = fuzz.token_set_ratio(opt1, opt2)
            traditional_similarities.append(similarity)
    
    traditional_avg = sum(traditional_similarities) / len(traditional_similarities) if traditional_similarities else 0
    print(f"\n传统选项相似度（按顺序对比）: {traditional_avg:.1f}%")
    
    # 智能选项相似度计算（最佳匹配）
    def calculate_smart_options_similarity(options1, options2):
        """计算智能选项相似度"""
        valid_options1 = [opt for opt in options1 if opt and opt.strip()]
        valid_options2 = [opt for opt in options2 if opt and opt.strip()]
        
        if not valid_options1 or not valid_options2:
            return 0
        
        max_similarity = 0
        best_matches = []
        
        # 尝试所有可能的排列组合
        for perm in itertools.permutations(valid_options2):
            similarities = []
            matches = []
            for opt1, opt2 in zip(valid_options1, perm):
                similarity = fuzz.token_set_ratio(opt1, opt2)
                similarities.append(similarity)
                matches.append((opt1, opt2, similarity))
            
            avg_similarity = sum(similarities) / len(similarities)
            if avg_similarity > max_similarity:
                max_similarity = avg_similarity
                best_matches = matches
        
        return max_similarity, best_matches
    
    smart_similarity, best_matches = calculate_smart_options_similarity(options1, options2)
    print(f"\n智能选项相似度（最佳匹配）: {smart_similarity:.1f}%")
    print("最佳匹配组合:")
    for opt1, opt2, sim in best_matches:
        print(f"  {opt1} <-> {opt2} ({sim}%)")
    
    # 3. 不同检测模式和阈值下的判断结果
    print("\n" + "=" * 50)
    print("3. 不同检测模式和阈值下的判断结果")
    print("=" * 50)
    
    modes = ['question_only', 'options_only', 'full', 'smart_match']
    thresholds = [70, 80, 90]
    
    for mode in modes:
        print(f"\n检测模式: {mode}")
        for threshold in thresholds:
            is_duplicate = False
            explanation = ""
            
            if mode == 'question_only':
                is_duplicate = question_similarity >= threshold
                explanation = f"题干相似度{question_similarity}% {'≥' if is_duplicate else '<'} {threshold}%"
            
            elif mode == 'options_only':
                is_duplicate = traditional_avg >= threshold
                explanation = f"选项相似度{traditional_avg:.1f}% {'≥' if is_duplicate else '<'} {threshold}%"
            
            elif mode == 'full':
                is_duplicate = question_similarity >= threshold and traditional_avg >= threshold
                explanation = f"题干{question_similarity}%且选项{traditional_avg:.1f}% {'都≥' if is_duplicate else '不都≥'} {threshold}%"
            
            elif mode == 'smart_match':
                # 智能匹配逻辑
                high_similarity_count = sum(1 for _, _, sim in best_matches if sim >= 85)
                has_enough_high_similarity = high_similarity_count >= 2
                
                if has_enough_high_similarity and smart_similarity >= 85:
                    # 降低题干阈值
                    smart_threshold = max(threshold - 15, 50)
                    is_duplicate = question_similarity >= smart_threshold
                    explanation = f"高相似度选项{high_similarity_count}个≥2且平均{smart_similarity:.1f}%≥85%，题干阈值降至{smart_threshold}%，题干{question_similarity}% {'≥' if is_duplicate else '<'} {smart_threshold}%"
                else:
                    is_duplicate = question_similarity >= threshold and smart_similarity >= threshold
                    explanation = f"题干{question_similarity}%且选项{smart_similarity:.1f}% {'都≥' if is_duplicate else '不都≥'} {threshold}%"
            
            result = "重复" if is_duplicate else "不重复"
            print(f"  阈值{threshold}%: {result} ({explanation})")
    
    # 4. 使用DuplicateChecker验证
    print("\n" + "=" * 50)
    print("4. 使用DuplicateChecker验证")
    print("=" * 50)
    
    checker = DuplicateChecker()
    
    # 模拟两行数据
    row1 = {
        '试题（题干）': question_726['试题（题干）'],
        '试题（选项A）': question_726['试题（选项A）'],
        '试题（选项B）': question_726['试题（选项B）'],
        '试题（选项C）': question_726['试题（选项C）'],
        '试题（选项D）': question_726['试题（选项D）']
    }
    
    row2 = {
        '试题（题干）': question_728['试题（题干）'],
        '试题（选项A）': question_728['试题（选项A）'],
        '试题（选项B）': question_728['试题（选项B）'],
        '试题（选项C）': question_728['试题（选项C）'],
        '试题（选项D）': question_728['试题（选项D）']
    }
    
    for mode in modes:
        for threshold in [70, 80, 90]:
            # 设置检测器配置
            checker.config['threshold'] = threshold
            checker.config['mode'] = mode
            
            # 计算相似度
            stem_sim, options_sim = checker.calculate_similarity(pd.Series(row1), pd.Series(row2))
            
            # 判断是否重复
            is_dup = checker.is_duplicate(stem_sim, options_sim)
            result = "重复" if is_dup else "不重复"
            print(f"{mode}模式，阈值{threshold}%: {result} (题干:{stem_sim:.1f}%, 选项:{[f'{s:.1f}%' for s in options_sim]})")
    
    # 5. 总结分析
    print("\n" + "=" * 50)
    print("5. 总结分析")
    print("=" * 50)
    
    print("\n题目特征分析:")
    print("1. 题干相似度很高(90%)，仅词序略有不同")
    print("2. 选项内容基本相同但顺序完全不同")
    print("3. 正确答案不同(C vs D)，实际指向相同选项内容")
    
    print("\n为什么在查重结果中未被标记为重复:")
    print("1. 如果使用'full'模式(默认)，选项按顺序对比相似度较低")
    print("2. 如果使用较高阈值(如80%或90%)，可能不满足条件")
    print("3. 智能匹配模式能够识别这种情况，但需要手动选择")
    
    print("\n建议:")
    print("1. 对于选项顺序可能不同的题目，建议使用'智能匹配'模式")
    print("2. 可以适当降低相似度阈值(如70%)以提高检测敏感度")
    print("3. 定期检查未标记的高相似度题目，避免遗漏")

if __name__ == "__main__":
    analyze_questions_726_728()