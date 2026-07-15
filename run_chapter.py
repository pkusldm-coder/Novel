#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成单个章节（用于逐个运行）
用法: python run_chapter.py <章节号>
"""
import sys
import os
import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    CONFIG = json.load(f)
PARAMS = CONFIG["other_params"]
FILEPATH = PARAMS["filepath"]

def get_llm_params(config_name):
    c = CONFIG["llm_configs"][config_name]
    return {
        "interface_format": c["interface_format"],
        "api_key": c["api_key"],
        "base_url": c["base_url"],
        "model_name": c["model_name"],
        "temperature": c["temperature"],
        "max_tokens": c["max_tokens"],
        "timeout": c["timeout"],
    }

def get_embedding_params():
    emb_name = CONFIG.get("last_embedding_interface_format", "OpenAI")
    if emb_name in CONFIG.get("embedding_configs", {}):
        c = CONFIG["embedding_configs"][emb_name]
        return {
            "embedding_api_key": c.get("api_key", ""),
            "embedding_url": c.get("base_url", ""),
            "embedding_interface_format": c.get("interface_format", ""),
            "embedding_model_name": c.get("model_name", ""),
            "embedding_retrieval_k": int(c.get("retrieval_k", 4)),
        }
    return {"embedding_api_key": "", "embedding_url": "", "embedding_interface_format": "", "embedding_model_name": "", "embedding_retrieval_k": 4}

def generate_one_chapter(chapter_num):
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    from novel_generator.chapter import generate_chapter_draft, build_chapter_prompt
    from novel_generator.finalization import finalize_chapter, enrich_chapter_text
    from utils import get_word_count, read_file

    draft_llm = get_llm_params(CONFIG["choose_configs"]["prompt_draft_llm"])
    final_llm = get_llm_params(CONFIG["choose_configs"]["final_chapter_llm"])
    emb = get_embedding_params()

    chapters_dir = os.path.join(FILEPATH, "chapters")
    os.makedirs(chapters_dir, exist_ok=True)

    logger.info(f"\n========= 第 {chapter_num} 章 =========")

    # 构建 prompt
    logger.info("构建提示词...")
    try:
        prompt_text = build_chapter_prompt(
            api_key=draft_llm["api_key"], base_url=draft_llm["base_url"],
            model_name=draft_llm["model_name"], filepath=FILEPATH,
            novel_number=chapter_num, word_number=int(PARAMS["word_number"]),
            temperature=draft_llm["temperature"],
            user_guidance=PARAMS.get("user_guidance", ""),
            characters_involved=PARAMS.get("characters_involved", ""),
            key_items=PARAMS.get("key_items", ""), scene_location=PARAMS.get("scene_location", ""),
            time_constraint=PARAMS.get("time_constraint", ""),
            embedding_api_key=emb["embedding_api_key"], embedding_url=emb["embedding_url"],
            embedding_interface_format=emb["embedding_interface_format"],
            embedding_model_name=emb["embedding_model_name"],
            embedding_retrieval_k=emb["embedding_retrieval_k"],
            interface_format=draft_llm["interface_format"],
            max_tokens=draft_llm["max_tokens"], timeout=draft_llm["timeout"],
        )
    except Exception as e:
        logger.error(f"构建提示词失败: {e}")
        return False

    # 生成草稿
    logger.info(f"生成第{chapter_num}章草稿...")
    try:
        draft_text = generate_chapter_draft(
            api_key=draft_llm["api_key"], base_url=draft_llm["base_url"],
            model_name=draft_llm["model_name"], filepath=FILEPATH,
            novel_number=chapter_num, word_number=int(PARAMS["word_number"]),
            temperature=draft_llm["temperature"],
            user_guidance=PARAMS.get("user_guidance", ""),
            characters_involved=PARAMS.get("characters_involved", ""),
            key_items=PARAMS.get("key_items", ""), scene_location=PARAMS.get("scene_location", ""),
            time_constraint=PARAMS.get("time_constraint", ""),
            embedding_api_key=emb["embedding_api_key"], embedding_url=emb["embedding_url"],
            embedding_interface_format=emb["embedding_interface_format"],
            embedding_model_name=emb["embedding_model_name"],
            embedding_retrieval_k=emb["embedding_retrieval_k"],
            interface_format=draft_llm["interface_format"],
            max_tokens=draft_llm["max_tokens"], timeout=draft_llm["timeout"],
            custom_prompt_text=prompt_text,
        )
    except Exception as e:
        logger.error(f"生成草稿失败: {e}")
        return False

    if not draft_text.strip():
        logger.error("草稿为空")
        return False

    wc = get_word_count(draft_text)
    logger.info(f"字数：{wc}")

    # 扩写（如果需要）
    min_words = int(int(PARAMS["word_number"]) * 0.7)
    if wc < min_words:
        logger.info(f"字数不足 ({wc} < {min_words})，扩写中...")
        try:
            enriched = enrich_chapter_text(
                chapter_text=draft_text, word_number=int(PARAMS["word_number"]),
                api_key=draft_llm["api_key"], base_url=draft_llm["base_url"],
                model_name=draft_llm["model_name"], temperature=draft_llm["temperature"],
                interface_format=draft_llm["interface_format"],
                max_tokens=draft_llm["max_tokens"], timeout=draft_llm["timeout"],
            )
            draft_text = enriched
            logger.info(f"扩写后字数：{get_word_count(draft_text)}")
        except Exception as e:
            logger.warning(f"扩写失败，使用原文: {e}")

    # 定稿
    logger.info(f"定稿第{chapter_num}章...")
    try:
        finalize_chapter(
            novel_number=chapter_num, word_number=int(PARAMS["word_number"]),
            api_key=final_llm["api_key"], base_url=final_llm["base_url"],
            model_name=final_llm["model_name"], temperature=final_llm["temperature"],
            filepath=FILEPATH,
            embedding_api_key=emb["embedding_api_key"], embedding_url=emb["embedding_url"],
            embedding_interface_format=emb["embedding_interface_format"],
            embedding_model_name=emb["embedding_model_name"],
            interface_format=final_llm["interface_format"],
            max_tokens=final_llm["max_tokens"], timeout=final_llm["timeout"],
        )
    except Exception as e:
        logger.warning(f"定稿过程出错（但章节已保存）: {e}")

    logger.info(f"✅ 第{chapter_num}章完成！")
    return True

if __name__ == "__main__":
    chap = int(sys.argv[1])
    success = generate_one_chapter(chap)
    sys.exit(0 if success else 1)
