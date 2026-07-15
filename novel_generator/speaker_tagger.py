# novel_generator/speaker_tagger.py
# -*- coding: utf-8 -*-
"""
对话说话人标记后处理模块
在章节生成后，用 LLM 为对话添加 [说话人:XXX] 标记
"""
import os
import re
import logging
from llm_adapters import create_llm_adapter
from novel_generator.common import invoke_with_cleaning
from utils import read_file, clear_file_content, save_string_to_txt
import prompt_definitions

logging.basicConfig(
    filename='app.log',
    filemode='a',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)


def extract_character_names(character_state_text: str) -> list:
    """
    从 character_state.txt 提取角色名列表
    格式示例：汤姆（Tom，猫族之王）：
    提取：汤姆
    """
    if not character_state_text:
        return []
    
    names = []
    # 匹配：行首的中文名（可能包含括号内的英文名）
    pattern = r'^([^\s（(]+)[（(]'
    for line in character_state_text.split('\n'):
        line = line.strip()
        match = re.match(pattern, line)
        if match:
            name = match.group(1).strip()
            # 过滤掉非角色名的行（如物品、能力等）
            if name and not name.startswith(('├', '│', '└', '─')):
                names.append(name)
    
    return names


def tag_chapter_speakers(
    chapter_text: str,
    character_names: list,
    interface_format: str,
    api_key: str,
    base_url: str,
    model_name: str,
    temperature: float = 0.3,
    max_tokens: int = 4096,
    timeout: int = 600
) -> str:
    """
    为章节文本添加说话人标记
    
    参数：
        chapter_text: 章节正文
        character_names: 角色名列表
        interface_format: LLM 接口格式
        api_key: API 密钥
        base_url: API 地址
        model_name: 模型名称
        temperature: 温度参数
        max_tokens: 最大 token 数
        timeout: 超时时间（秒）
    
    返回：
        带说话人标记的文本
    """
    if not chapter_text or not character_names:
        logging.warning("Empty chapter text or character names, skipping speaker tagging")
        return chapter_text
    
    # 构建角色名字符串
    names_str = "、".join(character_names)
    
    # 格式化 prompt
    prompt = prompt_definitions.speaker_tag_prompt.format(
        character_names=names_str,
        chapter_text=chapter_text
    )
    
    # 调用 LLM
    llm_adapter = create_llm_adapter(
        interface_format=interface_format,
        base_url=base_url,
        model_name=model_name,
        api_key=api_key,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout
    )
    
    try:
        tagged_text = invoke_with_cleaning(llm_adapter, prompt)
        
        if not tagged_text or not tagged_text.strip():
            logging.error("Speaker tagging returned empty text")
            return chapter_text
        
        # 验证标记格式
        if not re.search(r'\[说话人:', tagged_text):
            logging.warning("Speaker tagging did not add any markers")
            return chapter_text
        
        logging.info(f"Speaker tagging completed: {len(tagged_text)} chars")
        return tagged_text
        
    except Exception as e:
        logging.error(f"Error in speaker tagging: {str(e)}")
        return chapter_text


def tag_chapter_file(
    chapter_file_path: str,
    character_state_file: str,
    output_file_path: str = None,
    interface_format: str = "openai",
    api_key: str = "",
    base_url: str = "",
    model_name: str = "",
    temperature: float = 0.3,
    max_tokens: int = 4096,
    timeout: int = 600
) -> str:
    """
    为章节文件添加说话人标记
    
    参数：
        chapter_file_path: 章节文件路径
        character_state_file: 角色状态文件路径
        output_file_path: 输出文件路径（默认覆盖原文件）
        其他参数同上
    
    返回：
        带说话人标记的文本
    """
    # 读取章节文本
    chapter_text = read_file(chapter_file_path)
    if not chapter_text.strip():
        logging.warning(f"Empty chapter file: {chapter_file_path}")
        return ""
    
    # 读取角色状态
    character_state_text = read_file(character_state_file)
    character_names = extract_character_names(character_state_text)
    
    if not character_names:
        logging.warning("No character names found in character_state.txt")
        return chapter_text
    
    logging.info(f"Extracted {len(character_names)} characters: {character_names[:10]}...")
    
    # 调用标记函数
    tagged_text = tag_chapter_speakers(
        chapter_text=chapter_text,
        character_names=character_names,
        interface_format=interface_format,
        api_key=api_key,
        base_url=base_url,
        model_name=model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout
    )
    
    # 保存结果
    if output_file_path is None:
        output_file_path = chapter_file_path
    
    clear_file_content(output_file_path)
    save_string_to_txt(tagged_text, output_file_path)
    logging.info(f"Tagged chapter saved to: {output_file_path}")
    
    return tagged_text
