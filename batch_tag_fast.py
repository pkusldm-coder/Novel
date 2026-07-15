#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速批量为已有章节添加说话人标记
使用 enable_thinking=false 加速 API 响应
"""
import os, sys, json, re, time, subprocess

CONFIG_PATH = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator/config.json'
with open(CONFIG_PATH, 'r') as f:
    CONFIG = json.load(f)
LLM = CONFIG['llm_configs']['qwen3.7-plus']

BASE = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator/猫鼠狗小说原稿/深渊战记'

def extract_names(char_state_file):
    if not os.path.exists(char_state_file):
        return ['汤姆', '杰瑞', '斯派克', '泰克', '泰菲', '莉莉', '利维坦', '朵拉', '古斯塔夫', '黑魔王']
    with open(char_state_file, 'r') as f:
        text = f.read()
    names = []
    for line in text.split('\n'):
        m = re.match(r'^([^\s（(]+)[（(]', line)
        if m:
            names.append(m.group(1).strip())
    return names or ['汤姆', '杰瑞', '斯派克', '泰克', '泰菲', '莉莉']

def tag_chunk(chunk, names_str):
    prompt = f"""请为以下小说章节中的每段对话标注说话人。

【角色列表】：{names_str}

【标记规则】：
1. 对每个包含对话（引号内内容）的段落，在段落开头添加标记 [说话人:角色名]
2. 如果一段包含多句对话且说话人不同，必须拆分为多段并分别标注
3. 叙述性文字（旁白）不添加标记
4. 保持原文内容不变，仅添加标记

【章节正文】：
{chunk}

请输出标记后的文本，不要解释。
"""
    payload = json.dumps({
        "model": LLM['model_name'],
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
        "max_tokens": 4096,
        "enable_thinking": False
    })
    
    cmd = ['curl', '-s', '--max-time', '60', '-X', 'POST',
           f"{LLM['base_url']}/chat/completions",
           '-H', f"Authorization: Bearer {LLM['api_key']}",
           '-H', 'Content-Type: application/json',
           '-d', payload]
    
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=65)
        if r.stdout:
            data = json.loads(r.stdout)
            if 'choices' in data and data['choices']:
                result = data['choices'][0]['message']['content']
                if '[说话人:' in result:
                    return result
    except:
        pass
    return chunk  # 失败返回原文

def process_chapter(ch_file, names):
    with open(ch_file, 'r') as f:
        text = f.read()
    if '[说话人:' in text:
        return True  # 已有标记
    
    names_str = "、".join(names)
    CHUNK = 1200
    paragraphs = text.split('\n')
    chunks = []
    cur = []
    cur_len = 0
    for p in paragraphs:
        if cur_len + len(p) > CHUNK and cur:
            chunks.append('\n'.join(cur))
            cur = []
            cur_len = 0
        cur.append(p)
        cur_len += len(p) + 1
    if cur:
        chunks.append('\n'.join(cur))
    
    tagged = []
    for i, c in enumerate(chunks):
        print(f"    块 {i+1}/{len(chunks)}...", end='', flush=True)
        start = time.time()
        result = tag_chunk(c, names_str)
        elapsed = time.time() - start
        tags = result.count('[说话人:')
        print(f" {elapsed:.1f}s, {tags}标记")
        tagged.append(result)
        time.sleep(0.5)
    
    with open(ch_file, 'w') as f:
        f.write('\n'.join(tagged))
    
    total = '\n'.join(tagged).count('[说话人:')
    print(f"  ✅ {os.path.basename(ch_file)}: {total}标记")
    return True

# 主流程
groups = [
    ('第一部', f'{BASE}/chapters', f'{BASE}/character_state.txt'),
    ('第二部', f'{BASE}/chapters_II', f'{BASE}/character_state_II.txt'),
    ('第三部', f'{BASE}/chapters_III', f'{BASE}/character_state_III.txt'),
]

total_ok = 0
total_fail = 0

for name, ch_dir, cs_file in groups:
    if not os.path.exists(ch_dir):
        continue
    names = extract_names(cs_file)
    print(f"\n📚 {name} ({len(names)}角色)")
    
    for fn in sorted(os.listdir(ch_dir)):
        if not fn.startswith('chapter_') or not fn.endswith('.txt'):
            continue
        if 'test' in fn or 'tagged' in fn or 'backup' in fn:
            continue
        
        fp = os.path.join(ch_dir, fn)
        print(f"  📝 {fn}...", end='', flush=True)
        try:
            if process_chapter(fp, names):
                total_ok += 1
            else:
                total_fail += 1
        except Exception as e:
            print(f" ❌ {e}")
            total_fail += 1

print(f"\n📊 完成: {total_ok}成功, {total_fail}失败")
