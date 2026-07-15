#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量为已有章节添加说话人标记
处理 chapters/, chapters_II/, chapters_III/ 下的所有章节
"""
import os
import sys
import json
import logging
import re
import glob as glob_module

sys.path.insert(0, '/Users/gemii/Desktop/Opencode/AI_NovelGenerator')

from novel_generator.speaker_tagger import tag_chapter_speakers, extract_character_names
from utils import read_file

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# 配置
BASE_DIR = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator/猫鼠狗小说原稿/深渊战记'

# 读取 LLM 配置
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


def get_chapter_files(chapters_dir):
    """获取章节目录下的所有章节文件，按章节号排序"""
    pattern = os.path.join(chapters_dir, 'chapter_*.txt')
    files = glob_module.glob(pattern)
    
    def extract_num(filepath):
        basename = os.path.basename(filepath)
        match = re.search(r'chapter_(\d+)', basename)
        return int(match.group(1)) if match else 0
    
    return sorted(files, key=extract_num)


def process_chapter(chapter_file, character_state_file, book_name):
    """处理单个章节文件"""
    chapter_text = read_file(chapter_file)
    if not chapter_text.strip():
        logger.warning(f"  ⚠️ 空文件，跳过: {chapter_file}")
        return False
    
    # 检查是否已有标记
    if '[说话人:' in chapter_text:
        logger.info(f"  ⏭️  已有标记，跳过: {os.path.basename(chapter_file)}")
        return True
    
    # 提取角色名
    char_state_text = read_file(character_state_file)
    character_names = extract_character_names(char_state_text)
    
    if not character_names:
        logger.warning(f"  ⚠️ 未找到角色名，跳过: {os.path.basename(chapter_file)}")
        return False
    
    logger.info(f"  📝 处理: {os.path.basename(chapter_file)} ({len(chapter_text)}字, {len(character_names)}个角色)")
    
    # 调用 LLM 添加标记
    try:
        tagged_text = tag_chapter_speakers(
            chapter_text=chapter_text,
            character_names=character_names,
            interface_format=LLM_CONFIG['interface_format'],
            api_key=LLM_CONFIG['api_key'],
            base_url=LLM_CONFIG['base_url'],
            model_name=LLM_CONFIG['model_name'],
            temperature=0.3,
            max_tokens=LLM_CONFIG['max_tokens'],
            timeout=LLM_CONFIG['timeout'],
        )
        
        if tagged_text and '[说话人:' in tagged_text:
            # 覆盖原文件
            with open(chapter_file, 'w', encoding='utf-8') as f:
                f.write(tagged_text)
            
            # 统计标记数量
            tag_count = len(re.findall(r'\[说话人:', tagged_text))
            logger.info(f"  ✅ 完成: {os.path.basename(chapter_file)} ({tag_count}个标记)")
            return True
        else:
            logger.warning(f"  ❌ 标记失败: {os.path.basename(chapter_file)}")
            return False
            
    except Exception as e:
        logger.error(f"  ❌ 处理出错: {os.path.basename(chapter_file)} - {str(e)}")
        return False


def main():
    logger.info("=" * 60)
    logger.info("📖 批量添加说话人标记")
    logger.info("=" * 60)
    
    total_success = 0
    total_fail = 0
    total_skip = 0
    
    for group in CHAPTER_GROUPS:
        book_name = group['name']
        chapters_dir = group['chapters_dir']
        char_state_file = group['character_state']
        
        if not os.path.exists(chapters_dir):
            logger.warning(f"\n⚠️ 章节目录不存在: {chapters_dir}")
            continue
        
        chapter_files = get_chapter_files(chapters_dir)
        if not chapter_files:
            logger.warning(f"\n⚠️ 未找到章节文件: {chapters_dir}")
            continue
        
        logger.info(f"\n{'=' * 40}")
        logger.info(f"📚 {book_name} ({len(chapter_files)}章)")
        logger.info(f"{'=' * 40}")
        
        for chapter_file in chapter_files:
            basename = os.path.basename(chapter_file)
            # 跳过测试文件
            if 'test' in basename or 'tagged' in basename:
                continue
            
            result = process_chapter(chapter_file, char_state_file, book_name)
            if result:
                # 检查是否已有标记（跳过情况）
                chapter_text = read_file(chapter_file)
                if '[说话人:' not in chapter_text:
                    total_fail += 1
                else:
                    total_success += 1
            else:
                total_fail += 1
    
    logger.info("\n" + "=" * 60)
    logger.info("📊 批量处理完成")
    logger.info(f"  ✅ 成功: {total_success}")
    logger.info(f"  ❌ 失败: {total_fail}")
    logger.info(f"  ⏭️  跳过: {total_skip}")
    logger.info("=" * 60)


if __name__ == '__main__':
    main()
