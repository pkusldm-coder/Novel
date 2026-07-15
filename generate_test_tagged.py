#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为第 1 章生成模拟的说话人标记（模拟 LLM 输出）
用于测试 build-dubbing.js
"""
import re

# 读取原始文本
with open('/Users/gemii/Desktop/Opencode/AI_NovelGenerator/猫鼠狗小说原稿/深渊战记/chapters/chapter_1.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# 模拟 LLM 标记（基于规则的简单标记，仅用于测试）
# 实际使用时应由 LLM 生成

lines = text.split('\n')
output_lines = []
current_speaker = None

for line in lines:
    line = line.strip()
    if not line:
        output_lines.append('')
        current_speaker = None
        continue
    
    # 检测对话
    # 简单规则：包含引号的行，根据上下文判断说话人
    if '"' in line or '"' in line:
        # 提取引号内容
        quotes = re.findall(r'[""](.*?)[""]', line)
        
        # 根据关键词判断说话人
        speaker = None
        if '泰克' in line and ('说' in line or '喊' in line or '道' in line):
            speaker = '泰克'
        elif '泰菲' in line and ('说' in line or '声音' in line):
            speaker = '泰菲'
        elif '莉莉' in line and ('说' in line or '闷在' in line):
            speaker = '莉莉'
        elif '汤姆' in line and ('说' in line or '声音' in line):
            speaker = '汤姆'
        elif '杰瑞' in line and ('说' in line or '嘴角' in line):
            speaker = '杰瑞'
        elif '斯派克' in line:
            speaker = '斯派克'
        
        # 如果前文有说话人，且这行只有对话，可能是同一人
        if not speaker and current_speaker and len(quotes) == 1 and len(line) < 50:
            speaker = current_speaker
        
        if speaker:
            output_lines.append(f'[说话人:{speaker}]{line}')
            current_speaker = speaker
        else:
            output_lines.append(line)
    else:
        output_lines.append(line)

# 写入测试文件
output_path = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator/猫鼠狗小说原稿/深渊战记/chapters/chapter_1_tagged_test.txt'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))

print(f"✅ 已生成带标记的测试文件: {output_path}")
print(f"   原始行数: {len(lines)}")
print(f"   标记行数: {sum(1 for l in output_lines if l.startswith('[说话人:'))}")
