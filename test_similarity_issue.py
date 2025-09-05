#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试相似度计算问题
重现用户遇到的25.2%相似度问题
"""

import pandas as pd
from fuzzywuzzy import fuzz
from find_duplicate import TableMatcher
import logging

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_user_similarity_issue():
    """
    测试用户提供的两行数据的相似度计算
    """
    print("=== 测试用户相似度计算问题 ===")
    
    # 创建用户提供的两行数据
    # A表数据（第一行）
    row_a_data = {
        '序号': '1',
        '认定点代码': 'A-A-A-001',
        '题型代码': 'C（判断题）',
        '题号': '',
        '试题（题干）': '"对待服务对象不以貌取人，秉公办事"属于办事公道的具体要求内容。（  ）',
        '试题（选项A）': '正确',
        '试题（选项B）': '错误',
        '试题（选项C）': '',
        '试题（选项D）': '',
        '试题（选项E）': '',
        '【图】及位置': '',
        '正确答案': 'A',
        '难度代码': '2（易）',
        '一致性代码': '5（好）'
    }
    
    # B表数据（第二行）
    row_b_data = {
        '序号': 'RLZY-4-LL',
        '认定点代码': 'A-A-A-001',
        '题型代码': 'C（判断题）',
        '题号': 'RLZY-4-LL-C-A-A-A-001-002',
        '试题（题干）': '"对待服务对象不以貌取人，秉公办事"属于办事公道的具体要求内容。',
        '试题（选项A）': '正确',
        '试题（选项B）': '错误',
        '试题（选项C）': '',
        '试题（选项D）': '',
        '试题（选项E）': '',
        '【图】及位置': '',
        '正确答案': 'A',
        '难度代码': '2（易）',
        '一致性代码': '5（好）',
        '备注': '办事公道要求从业者平等待人、公正无私，此题为"办事公道的具体要求"知识点的直接体现，符合标准表述。'
    }
    
    # 创建DataFrame
    df_a = pd.DataFrame([row_a_data])
    df_b = pd.DataFrame([row_b_data])
    
    print("\n=== A表数据 ===")
    print(df_a.to_string())
    
    print("\n=== B表数据 ===")
    print(df_b.to_string())
    
    # 创建TableMatcher实例
    config = {
        'stem_col': '试题（题干）',
        'option_cols': ['试题（选项A）', '试题（选项B）', '试题（选项C）', '试题（选项D）', '试题（选项E）'],
        'threshold': 80,
        'mode': 'smart_match'
    }
    
    matcher = TableMatcher(config)
    
    # 手动计算相似度
    row_a = df_a.iloc[0]
    row_b = df_b.iloc[0]
    
    print("\n=== 详细相似度计算 ===")
    
    # 1. 题干相似度
    stem_a = str(row_a['试题（题干）']).strip()
    stem_b = str(row_b['试题（题干）']).strip()
    
    print(f"\n题干A: '{stem_a}'")
    print(f"题干B: '{stem_b}'")
    print(f"题干长度: A={len(stem_a)}, B={len(stem_b)}")
    
    # 使用不同的相似度算法
    stem_ratio = fuzz.ratio(stem_a, stem_b)
    stem_partial_ratio = fuzz.partial_ratio(stem_a, stem_b)
    stem_token_sort_ratio = fuzz.token_sort_ratio(stem_a, stem_b)
    stem_token_set_ratio = fuzz.token_set_ratio(stem_a, stem_b)
    
    print(f"\n题干相似度:")
    print(f"  ratio: {stem_ratio}%")
    print(f"  partial_ratio: {stem_partial_ratio}%")
    print(f"  token_sort_ratio: {stem_token_sort_ratio}%")
    print(f"  token_set_ratio: {stem_token_set_ratio}% (当前使用)")
    
    # 2. 选项相似度
    print(f"\n选项相似度:")
    option_similarities = []
    for col in config['option_cols']:
        opt_a = str(row_a[col]).strip()
        opt_b = str(row_b[col]).strip()
        
        if opt_a and opt_b and opt_a.lower() != 'nan' and opt_b.lower() != 'nan':
            opt_sim = fuzz.token_set_ratio(opt_a, opt_b)
            option_similarities.append(opt_sim)
            print(f"  {col}: A='{opt_a}' vs B='{opt_b}' => {opt_sim}%")
        else:
            option_similarities.append(0.0)
            print(f"  {col}: 空值或无效 => 0%")
    
    # 3. 使用TableMatcher的计算方法
    stem_sim, options_sim = matcher.calculate_similarity(row_a, row_b)
    
    print(f"\n=== TableMatcher计算结果 ===")
    print(f"题干相似度: {stem_sim}%")
    print(f"选项相似度: {options_sim}")
    
    # 4. 计算综合相似度
    avg_options_sim = sum(options_sim) / len(options_sim) if options_sim else 0
    combined_sim = stem_sim * 0.4 + avg_options_sim * 0.6
    
    print(f"\n=== 综合相似度计算 ===")
    print(f"平均选项相似度: {avg_options_sim:.1f}%")
    print(f"综合相似度 (题干40% + 选项60%): {combined_sim:.1f}%")
    
    # 5. 匹配判断
    is_match = matcher.is_match(stem_sim, options_sim)
    print(f"\n=== 匹配判断 ===")
    print(f"阈值: {config['threshold']}%")
    print(f"模式: {config['mode']}")
    print(f"是否匹配: {is_match}")
    
    # 6. 分析问题
    print(f"\n=== 问题分析 ===")
    if combined_sim < 50:
        print("❌ 综合相似度过低，可能的原因:")
        if stem_sim < 90:
            print(f"  - 题干相似度不够高: {stem_sim}%")
            print(f"    题干差异: A表末尾有'（  ）'，B表没有")
        if avg_options_sim < 90:
            print(f"  - 选项平均相似度不够高: {avg_options_sim:.1f}%")
            for i, sim in enumerate(options_sim):
                if sim < 90:
                    print(f"    选项{chr(65+i)}相似度: {sim}%")
    else:
        print("✅ 相似度正常")
    
    return stem_sim, options_sim, combined_sim, is_match

def test_improved_similarity():
    """
    测试改进的相似度计算方法
    """
    print("\n\n=== 测试改进的相似度计算 ===")
    
    # 题干对比
    stem_a = '"对待服务对象不以貌取人，秉公办事"属于办事公道的具体要求内容。（  ）'
    stem_b = '"对待服务对象不以貌取人，秉公办事"属于办事公道的具体要求内容。'
    
    print(f"\n原始题干相似度: {fuzz.token_set_ratio(stem_a, stem_b)}%")
    
    # 改进方法1: 忽略判断题的括号
    def normalize_stem(stem):
        """标准化题干，移除判断题的括号等无关字符"""
        import re
        # 移除判断题的括号标记
        stem = re.sub(r'[（(]\s*[）)]', '', stem)
        # 移除多余空格
        stem = re.sub(r'\s+', ' ', stem).strip()
        return stem
    
    normalized_a = normalize_stem(stem_a)
    normalized_b = normalize_stem(stem_b)
    
    print(f"\n标准化后:")
    print(f"A: '{normalized_a}'")
    print(f"B: '{normalized_b}'")
    print(f"标准化题干相似度: {fuzz.token_set_ratio(normalized_a, normalized_b)}%")
    
    # 改进方法2: 使用更宽松的相似度计算
    def calculate_flexible_similarity(text1, text2):
        """计算更灵活的相似度"""
        # 多种算法的加权平均
        ratio = fuzz.ratio(text1, text2)
        partial = fuzz.partial_ratio(text1, text2)
        token_sort = fuzz.token_sort_ratio(text1, text2)
        token_set = fuzz.token_set_ratio(text1, text2)
        
        # 加权平均，给token_set更高权重
        weighted_sim = (ratio * 0.1 + partial * 0.2 + token_sort * 0.3 + token_set * 0.4)
        return weighted_sim
    
    flexible_sim = calculate_flexible_similarity(normalized_a, normalized_b)
    print(f"灵活相似度: {flexible_sim:.1f}%")
    
    return normalized_a, normalized_b, flexible_sim

if __name__ == "__main__":
    # 测试原始问题
    stem_sim, options_sim, combined_sim, is_match = test_user_similarity_issue()
    
    # 测试改进方法
    normalized_a, normalized_b, flexible_sim = test_improved_similarity()
    
    print(f"\n\n=== 总结 ===")
    print(f"原始综合相似度: {combined_sim:.1f}%")
    print(f"改进题干相似度: {flexible_sim:.1f}%")
    print(f"是否需要修复算法: {'是' if combined_sim < 80 else '否'}")