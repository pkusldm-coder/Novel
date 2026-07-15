#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量为已有章节添加说话人标记
使用 requests 直接调用 API，避免 invoke_with_cleaning 的超时问题
"""
import os
import sys
import json
import re
import glob as glob_module
import requests
import time

# 配置
BASE_DIR = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator/猫鼠狗小说原稿/深渊战记'
CONFIG_PATH = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator/config.json'

with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    CONFIG = json.load(f)

LLM_CONFIG = CONFIG['llm_configs']['qwen3.7-plus']

# 章节组配置
CHAPTER_GROUPS = [
    {
        'name': '第一部·深渊苏醒',
        'chapters_dir': os.path.join(BASE_DIR, 'chapters'),
        'character_state': os.path.join(BASE_DIR, 'character_state.txt'),
    },
    {
        'name': '第二部·远征深渊',
        'chapters_dir': os.path.join(BASE_DIR, 'chapters_II'),
        'character_state': os.path.join(BASE_DIR, 'character_state_II.txt'),
    },
    {
        'name': '第三部·深渊终战',
        'chapters_dir': os.path.join(BASE_DIR, 'chapters_III'),
        'character_state': os.path.join(BASE_DIR, 'character_state_III.txt'),
    },
]

# 每块最大字数（避免 API 超时）
CHUNK_SIZE = 1500


def extract_character_names(character_state_text: str) -> list:
    """从 character_state.txt 提取角色名列表"""
    if not character_state_text:
        return []
    names = []
    pattern = r'^([^\s（(]+)[（(]'
    for line in character_state_text.split('\n'):
        line = line.strip()
        match = re.match(pattern, line)
        if match:
            name = match.group(1).strip()
            if name and not name.startswith(('├', '│', '└', '─')):
                names.append(name)
    return names


def tag_chunk(chunk_text: str, character_names: list) -> str:
    """为文本块添加说话人标记"""
    if not chunk_text.strip():
        return chunk_text
    
    names_str = "、".join(character_names)
    
    prompt = f"""请为以下小说章节中的每段对话标注说话人。

【角色列表】（仅使用以下角色名，不要发明新角色）：
{names_str}

【标记规则】：
1. 对每个包含对话（引号内内容）的段落，在段落开头添加标记 [说话人:角色名]
2. 如果一段包含多句对话且说话人不同，必须拆分为多段并分别标注
3. 叙述性文字（旁白）不添加标记，保持原样
4. 内心独白/心理活动使用 [说话人:角色名 type="thought"] 标记
5. 无法确定说话人时标注 [说话人:未知]
6. 保持原文内容不变，仅添加标记，不要修改原文文字
7. 引号保留在对话内容中

【章节正文】：
{chunk_text}

请严格按上述规则输出标记后的文本，不要添加任何解释或说明。
"""
    
    try:
        resp = requests.post(
            f"{LLM_CONFIG['base_url']}/chat/completions",
            headers={
                "Authorization": f"Bearer {LLM_CONFIG['api_key']}",
                "Content-Type": "application/json"
            },
            json={
                "model": LLM_CONFIG['model_name'],
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 4096,
            },
            timeout=90
        )
        
        data = resp.json()
        if 'choices' in data and data['choices']:
            result = data['choices'][0]['message']['content']
            if '[说话人:' in result:
                return result
            else:
                return chunk_text  # 无标记，返回原文
        else:
            print(f"    ⚠️ API 错误: {data.get('error', 'unknown')}")
            return chunk_text
            
    except requests.exceptions.Timeout:
        print("    ⏱️ 超时，返回原文")
        return chunk_text
    except Exception as e:
        print(f"    ❌ 异常: {str(e)[:50]}")
        return chunk_text


def process_chapter(chapter_file: str, character_names: list) -> bool:
    """处理单个章节文件"""
    with open(chapter_file, 'r', encoding='utf-8') as f:
        chapter_text = f.read()
    
    if not chapter_text.strip():
        return False
    
    # 检查是否已有标记
    if '[说话人:' in chapter_text:
        return True  # 已有标记，跳过
    
    print(f"  📝 处理: {os.path.basename(chapter_file)} ({len(chapter_text)}字)")
    
    # 分块处理
    paragraphs = chapter_text.split('\n')
    chunks = []
    current_chunk = []
    current_len = 0
    
    for para in paragraphs:
        if current_len + len(para) > CHUNK_SIZE and current_chunk:
            chunks.append('\n'.join(current_chunk))
            current_chunk = []
            current_len = 0
        current_chunk.append(para)
        current_len += len(para) + 1  # +1 for newline
    if current_chunk:
        chunks.append('\n'.join(current_chunk))
    
    # 处理每个块
    tagged_chunks = []
    for i, chunk in enumerate(chunks):
        print(f"    块 {i+1}/{len(chunks)}...")
        tagged = tag_chunk(chunk, character_names)
        tagged_chunks.append(tagged)
        time.sleep(1)  # 避免 API 限流
    
    # 合并结果
    tagged_text = '\n'.join(tagged_chunks)
    
    # 保存
    with open(chapter_file, 'w', encoding='utf-8') as f:
        f.write(tagged_text)
    
    tag_count = tagged_text.count('[说话人:')
    print(f"  ✅ 完成: {os.path.basename(chapter_file)} ({tag_count}个标记)")
    return True


def get_chapter_files(chapters_dir):
    """获取章节目录下的所有章节文件，按章节号排序"""
    pattern = os.path.join(chapters_dir, 'chapter_*.txt')
    files = glob_module.glob(pattern)
    
    def extract_num(filepath):
        basename = os.path.basename(filepath)
        match = re.search(r'chapter_(\d+)', basename)
        return int(match.group(1)) if match else 0
    
    return sorted(files, key=extract_num)


def main():
    print("=" * 60)
    print("📖 批量添加说话人标记")
    print("=" * 60)
    
    total_success = 0
    total_fail = 0
    total_skip = 0
    
    for group in CHAPTER_GROUPS:
        book_name = group['name']
        chapters_dir = group['chapters_dir']
        char_state_file = group['character_state']
        
        if not os.path.exists(chapters_dir):
            print(f"\n⚠️ 章节目录不存在: {chapters_dir}")
            continue
        
        # 读取角色名
        if os.path.exists(char_state_file):
            with open(char_state_file, 'r', encoding='utf-8') as f:
                char_state_text = f.read()
            character_names = extract_character_names(char_state_text)
        else:
            print(f"⚠️ 角色状态文件不存在: {char_state_file}")
            character_names = []
        
        if not character_names:
            print(f"⚠️ 未找到角色名，使用默认列表")
            character_names = ['汤姆', '杰瑞', '斯派克', '泰克', '泰菲', '莉莉', '利维坦', '朵拉', '古斯塔夫', '黑魔王']
        
        chapter_files = get_chapter_files(chapters_dir)
        if not chapter_files:
            print(f"\n⚠️ 未找到章节文件: {chapters_dir}")
            continue
        
        print(f"\n{'=' * 40}")
        print(f"📚 {book_name} ({len(chapter_files)}章, {len(character_names)}个角色)")
        print(f"{'=' * 40}")
        
        for chapter_file in chapter_files:
            basename = os.path.basename(chapter_file)
            # 跳过测试文件
            if 'test' in basename or 'tagged' in basename or 'backup' in basename:
                continue
            
            # 检查是否已有标记
            with open(chapter_file, 'r', encoding='utf-8') as f:
                text = f.read()
            if '[说话人:' in text:
                print(f"  ⏭️  已有标记，跳过: {basename}")
                total_skip += 1
                continue
            
            try:
                result = process_chapter(chapter_file, character_names)
                if result:
                    total_success += 1
                else:
                    total_fail += 1
            except Exception as e:
                print(f"  ❌ 处理出错: {basename} - {str(e)[:50]}")
                total_fail += 1
    
    print("\n" + "=" * 60)
    print("📊 批量处理完成")
    print(f"  ✅ 成功: {total_success}")
    print(f"  ❌ 失败: {total_fail}")
    print(f"  ⏭️  跳过: {total_skip}")
    print("=" * 60)


if __name__ == '__main__':
    main()
