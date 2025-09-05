#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析用户提供的两行数据差异
用户反馈两行看起来相同的数据，但相似度只有25.2%
"""

def analyze_data_differences():
    """
    分析用户提供的两行数据的具体差异
    """
    print("=== 分析用户提供的两行数据差异 ===")
    
    # 第一行数据（A表）
    row1 = {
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
        '一致性代码': '5（好）',
        '匹配状态_80%': '未匹配',
        '未匹配原因_80%': '综合相似度不足(25.2%<80%)'
    }
    
    # 第二行数据（B表）
    row2 = {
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
    
    print("\n第一行数据（A表）：")
    for key, value in row1.items():
        print(f"{key}: '{value}'")
    
    print("\n第二行数据（B表）：")
    for key, value in row2.items():
        print(f"{key}: '{value}'")
    
    print("\n=== 差异分析 ===")
    
    # 找出相同的字段
    common_keys = set(row1.keys()) & set(row2.keys())
    different_fields = []
    same_fields = []
    
    for key in common_keys:
        if row1[key] != row2[key]:
            different_fields.append(key)
            print(f"\n差异字段 '{key}':")
            print(f"  A表: '{row1[key]}'")
            print(f"  B表: '{row2[key]}'")
            
            # 详细分析题干差异
            if key == '试题（题干）':
                print(f"  题干长度差异: A表={len(row1[key])}, B表={len(row2[key])}")
                print(f"  A表题干末尾: '{row1[key][-10:]}'")
                print(f"  B表题干末尾: '{row2[key][-10:]}'")
                
                # 字符级别比较
                a_chars = list(row1[key])
                b_chars = list(row2[key])
                print(f"  字符差异:")
                for i, (a_char, b_char) in enumerate(zip(a_chars, b_chars)):
                    if a_char != b_char:
                        print(f"    位置{i}: A='{a_char}' vs B='{b_char}'")
                        break
                        
                if len(a_chars) != len(b_chars):
                    print(f"    长度不同: A={len(a_chars)}, B={len(b_chars)}")
                    if len(a_chars) > len(b_chars):
                        print(f"    A表多出: '{row1[key][len(b_chars):]}' ")
                    else:
                        print(f"    B表多出: '{row2[key][len(a_chars):]}' ")
        else:
            same_fields.append(key)
    
    print(f"\n相同字段数量: {len(same_fields)}")
    print(f"不同字段数量: {len(different_fields)}")
    print(f"相同字段: {same_fields}")
    print(f"不同字段: {different_fields}")
    
    # B表独有字段
    b_only_keys = set(row2.keys()) - set(row1.keys())
    if b_only_keys:
        print(f"\nB表独有字段: {list(b_only_keys)}")
        for key in b_only_keys:
            print(f"  {key}: '{row2[key]}'")
    
    return row1, row2, different_fields, same_fields

if __name__ == "__main__":
    analyze_data_differences()