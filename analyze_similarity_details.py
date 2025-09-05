#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析相似度详情
查看序号465和647的具体相似度计算结果
"""

import pandas as pd
import json

def analyze_similarity_details():
    """
    分析相似度详情列的内容
    """
    result_file = r"d:\90-find_duplicate_data\uploads\RLZY-3-LL-新增题目-2_查重结果.xlsx"
    
    try:
        # 读取Excel文件
        df = pd.read_excel(result_file, sheet_name=0)
        
        print("所有列名:")
        for i, col in enumerate(df.columns):
            print(f"{i}: {col}")
        
        # 查找序号465和647的数据
        if '序号' in df.columns:
            target_rows = df[df['序号'].isin([465, 647])]
            
            if not target_rows.empty:
                print(f"\n找到目标题目数据:")
                
                # 显示关键信息
                for idx, row in target_rows.iterrows():
                    print(f"\n序号 {row['序号']} 的关键信息:")
                    print("-" * 50)
                    print(f"题干: {row.get('试题（题干）', 'N/A')}")
                    print(f"选项A: {row.get('试题（选项A）', 'N/A')}")
                    print(f"选项B: {row.get('试题（选项B）', 'N/A')}")
                    print(f"选项C: {row.get('试题（选项C）', 'N/A')}")
                    print(f"选项D: {row.get('试题（选项D）', 'N/A')}")
                    print(f"重复标记: {row.get('重复标记_80%', 'N/A')}")
                    print(f"相似度详情: {row.get('相似度详情_80%', 'N/A')}")
            else:
                print("未找到序号465和647的数据")
                
                # 显示所有序号
                print(f"\n文件中的所有序号:")
                all_numbers = df['序号'].dropna().unique()
                print(sorted(all_numbers))
                
        else:
            print("未找到'序号'列")
            
    except Exception as e:
        print(f"分析时出错: {e}")
        import traceback
        traceback.print_exc()

def check_duplicate_pairs():
    """
    检查是否有重复对的信息
    """
    result_file = r"d:\90-find_duplicate_data\uploads\RLZY-3-LL-新增题目-2_查重结果.xlsx"
    
    try:
        # 读取所有工作表
        excel_file = pd.ExcelFile(result_file)
        
        for sheet_name in excel_file.sheet_names:
            print(f"\n检查工作表: {sheet_name}")
            df = pd.read_excel(result_file, sheet_name=sheet_name)
            
            # 查找包含重复信息的行
            if '重复标记_80%' in df.columns:
                duplicate_rows = df[df['重复标记_80%'] == '重复']
                if not duplicate_rows.empty:
                    print(f"找到 {len(duplicate_rows)} 行重复数据:")
                    
                    # 显示重复数据的序号和题干
                    for idx, row in duplicate_rows.iterrows():
                        try:
                            seq_num = row.get('序号', 'N/A')
                            question = row.get('试题（题干）', 'N/A')
                            if isinstance(question, str):
                                question_short = question[:50] + "..." if len(question) > 50 else question
                            else:
                                question_short = str(question)
                            
                            print(f"序号 {seq_num}: {question_short}")
                            
                            # 显示相似度详情
                            similarity_detail = row.get('相似度详情_80%')
                            if pd.notna(similarity_detail):
                                if isinstance(similarity_detail, str):
                                    detail_short = similarity_detail[:100] + "..." if len(similarity_detail) > 100 else similarity_detail
                                else:
                                    detail_short = str(similarity_detail)
                                print(f"  相似度详情: {detail_short}")
                        except Exception as e:
                            print(f"  处理行数据时出错: {e}")
                else:
                    print("该工作表中没有标记为重复的数据")
            
    except Exception as e:
        print(f"检查重复对时出错: {e}")

def analyze_all_data():
    """
    分析所有数据的统计信息
    """
    result_file = r"d:\90-find_duplicate_data\uploads\RLZY-3-LL-新增题目-2_查重结果.xlsx"
    
    try:
        df = pd.read_excel(result_file, sheet_name=0)
        
        print(f"\n数据统计信息:")
        print(f"总行数: {len(df)}")
        print(f"总列数: {len(df.columns)}")
        
        if '重复标记_80%' in df.columns:
            print(f"\n重复标记统计:")
            duplicate_counts = df['重复标记_80%'].value_counts(dropna=False)
            print(duplicate_counts)
            
            # 查看非空的相似度详情数量
            if '相似度详情_80%' in df.columns:
                non_empty_details = df['相似度详情_80%'].notna().sum()
                print(f"\n有相似度详情的行数: {non_empty_details}")
        
        # 查看序号范围
        if '序号' in df.columns:
            seq_numbers = df['序号'].dropna()
            print(f"\n序号范围: {seq_numbers.min()} - {seq_numbers.max()}")
            print(f"序号总数: {len(seq_numbers)}")
            
            # 检查465和647是否在范围内
            if 465 in seq_numbers.values:
                print("序号465存在")
            else:
                print("序号465不存在")
                
            if 647 in seq_numbers.values:
                print("序号647存在")
            else:
                print("序号647不存在")
        
    except Exception as e:
        print(f"分析统计信息时出错: {e}")

if __name__ == "__main__":
    analyze_all_data()
    print("\n" + "="*80)
    analyze_similarity_details()
    print("\n" + "="*80)
    check_duplicate_pairs()