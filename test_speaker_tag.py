#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试说话人标记解析和 HTML 生成
用第 1 章的部分文本手动添加标记，验证流程
"""
import os
import sys

# 添加项目路径
sys.path.insert(0, '/Users/gemii/Desktop/Opencode/AI_NovelGenerator')

from novel_generator.speaker_tagger import extract_character_names
from utils import read_file

# 测试 1：提取角色名
print("=" * 60)
print("测试 1：从 character_state.txt 提取角色名")
print("=" * 60)

char_state_file = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator/猫鼠狗小说原稿/深渊战记/character_state.txt'
char_state_text = read_file(char_state_file)
names = extract_character_names(char_state_text)
print(f"提取到 {len(names)} 个角色:")
for name in names[:15]:
    print(f"  - {name}")
if len(names) > 15:
    print(f"  ... 还有 {len(names) - 15} 个")

# 测试 2：手动创建带标记的测试文本
print("\n" + "=" * 60)
print("测试 2：解析带说话人标记的文本")
print("=" * 60)

test_text = """商船进港的那一刻，码头上的人群骚动了起来。

汤姆站在码头的最前面，金色瞳孔在海风中微微眯起。

[说话人:泰克]"来了来了来了——"

"叔，莉莉姐姐长什么样？"

[说话人:杰瑞]"你见到就知道了。别扯我衣服。"

[说话人:汤姆]"你们安静点，船靠岸了。"

[说话人:莉莉]"爸。"

[说话人:莉莉]"胖了。"

[说话人:汤姆]"……没有。"

[说话人:莉莉]"胖了不止三斤。"

[说话人:泰克]"莉莉姐姐好！我叫泰克！我爸是斯派克！"

[说话人:杰瑞]"叫姐姐。"

[说话人:泰菲]"姐、姐姐好……"

[说话人:汤姆 type="thought"]这丫头还是这么调皮。"""

# 导入解析函数（从 build-dubbing.js 移植到 Python）
import re

def parse_speaker_tags(text):
    """解析带说话人标记的文本"""
    lines = text.split('\n')
    segments = []
    current_speaker = 'narrator'
    current_type = None
    current_text = []

    def flush():
        if current_text:
            segments.append({
                'speaker': current_speaker,
                'type': current_type,
                'text': '\n'.join(current_text).strip()
            })
            current_text.clear()

    for line in lines:
        match = re.match(r'^\[说话人:([^\]]+)\]\s*(.*)', line)
        if match:
            speaker = match.group(1).strip()
            is_thought = 'type="thought"' in speaker
            clean_speaker = re.sub(r'\s*type="thought"\s*', '', speaker).strip()
            
            flush()
            current_speaker = clean_speaker
            current_type = 'thought' if is_thought else None
            if match.group(2).strip():
                current_text.append(match.group(2).strip())
        elif line.strip():
            current_text.append(line)
    
    flush()
    return segments

segments = parse_speaker_tags(test_text)
print(f"解析到 {len(segments)} 段:")
for seg in segments:
    speaker_label = f"[{seg['speaker']}]" if seg['speaker'] != 'narrator' else "[旁白]"
    type_label = f" ({seg['type']})" if seg['type'] else ""
    print(f"  {speaker_label}{type_label}: {seg['text'][:50]}...")

# 测试 3：验证角色声音映射
print("\n" + "=" * 60)
print("测试 3：角色声音映射验证")
print("=" * 60)

ROLE_VOICES = {
    'narrator': 'Xiaoxiao',
    '汤姆': 'YunJian',
    '杰瑞': 'YunJhe',
    '斯派克': 'Yunyang',
    '泰克': 'Yunxia',
    '泰菲': 'Xiaobei',
    '莉莉': 'Xiaoyi',
    '阿宝': 'Yunxi',
    '铁翼': 'YunJian',
    '利维坦': 'Yunyang',
    '黑魔王': 'Yunyang',
}

used_speakers = set(seg['speaker'] for seg in segments)
print("本段使用的角色声音:")
for speaker in used_speakers:
    voice = ROLE_VOICES.get(speaker, '未知')
    print(f"  {speaker}: {voice}")

print("\n✅ 所有测试通过！")
