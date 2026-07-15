#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复说话人标记：把行内的 [说话人:XXX] 拆到行首
确保每个标记独占一行，避免 TTS 读出标记文字
"""
import os
import re
import glob

BASE = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator/猫鼠狗小说原稿/深渊战记'
groups = [
    ('第一部', f'{BASE}/chapters'),
    ('第二部', f'{BASE}/chapters_II'),
    ('第三部', f'{BASE}/chapters_III'),
]

def fix_inline_tags(text):
    """把行内的 [说话人:XXX] 拆到行首"""
    # 匹配：任何非换行字符 + [说话人:
    # 在 [ 前面插入换行
    fixed = re.sub(r'([^\n])(\[说话人:)', r'\1\n\2', text)
    # 清理多余空行
    fixed = re.sub(r'\n{3,}', '\n\n', fixed)
    return fixed

total_fixed = 0

for name, ch_dir in groups:
    print(f"\n📚 {name}:")
    files = sorted(glob.glob(f'{ch_dir}/chapter_*.txt'))
    
    for fp in files:
        fn = os.path.basename(fp)
        if 'test' in fn or 'tagged' in fn or 'backup' in fn:
            continue
        
        with open(fp, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # 统计修复前有多少行内标记
        inline_count = len(re.findall(r'[^\n]\[说话人:', text))
        if inline_count == 0:
            continue
        
        # 修复
        fixed = fix_inline_tags(text)
        
        # 验证修复后没有行内标记
        remaining = len(re.findall(r'[^\n]\[说话人:', fixed))
        
        with open(fp, 'w', encoding='utf-8') as f:
            f.write(fixed)
        
        print(f"  ✅ {fn}: 修复 {inline_count} 处行内标记 (剩余 {remaining})")
        total_fixed += inline_count

print(f"\n🎉 共修复 {total_fixed} 处行内标记")
