#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pipeline: 架构生成 → 章节目录 → 批量章节生成
"""
import sys
import os
import json
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# 加载配置
CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    CONFIG = json.load(f)

PARAMS = CONFIG["other_params"]
FILEPATH = PARAMS["filepath"]
NUM_CHAPTERS = int(PARAMS["num_chapters"])
WORD_NUMBER = int(PARAMS["word_number"])

def get_llm_params(config_name):
    """从配置中提取 LLM 参数"""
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
    """从 latest embedding config 提取参数"""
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
    return {
        "embedding_api_key": "", "embedding_url": "",
        "embedding_interface_format": "", "embedding_model_name": "",
        "embedding_retrieval_k": 4,
    }

def step_architecture():
    """1. 生成小说架构"""
    logger.info("=" * 50)
    logger.info("步骤 1/4: 生成小说架构")
    logger.info("=" * 50)

    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    from novel_generator import Novel_architecture_generate

    llm = get_llm_params(CONFIG["choose_configs"]["architecture_llm"])
    Novel_architecture_generate(
        interface_format=llm["interface_format"],
        api_key=llm["api_key"],
        base_url=llm["base_url"],
        llm_model=llm["model_name"],
        topic=PARAMS["topic"],
        genre=PARAMS["genre"],
        number_of_chapters=NUM_CHAPTERS,
        word_number=WORD_NUMBER,
        filepath=FILEPATH,
        temperature=llm["temperature"],
        max_tokens=llm["max_tokens"],
        timeout=llm["timeout"],
        user_guidance=PARAMS.get("user_guidance", ""),
    )
    logger.info("✅ 小说架构生成完成")

def step_blueprint():
    """2. 生成章节目录"""
    logger.info("=" * 50)
    logger.info("步骤 2/4: 生成章节目录")
    logger.info("=" * 50)

    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    from novel_generator import Chapter_blueprint_generate

    llm = get_llm_params(CONFIG["choose_configs"]["chapter_outline_llm"])
    Chapter_blueprint_generate(
        interface_format=llm["interface_format"],
        api_key=llm["api_key"],
        base_url=llm["base_url"],
        llm_model=llm["model_name"],
        number_of_chapters=NUM_CHAPTERS,
        filepath=FILEPATH,
        temperature=llm["temperature"],
        max_tokens=llm["max_tokens"],
        timeout=llm["timeout"],
        user_guidance=PARAMS.get("user_guidance", ""),
    )
    logger.info("✅ 章节目录生成完成")

def step_batch_chapters():
    """3. 批量生成并定稿所有章节"""
    logger.info("=" * 50)
    logger.info("步骤 3/4: 批量生成章节 (1-{})".format(NUM_CHAPTERS))
    logger.info("=" * 50)

    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    from novel_generator.chapter import generate_chapter_draft, build_chapter_prompt
    from novel_generator.finalization import finalize_chapter, enrich_chapter_text
    from utils import save_string_to_txt, clear_file_content, read_file, get_word_count

    draft_llm = get_llm_params(CONFIG["choose_configs"]["prompt_draft_llm"])
    final_llm = get_llm_params(CONFIG["choose_configs"]["final_chapter_llm"])
    emb = get_embedding_params()

    chapters_dir = os.path.join(FILEPATH, "chapters")
    os.makedirs(chapters_dir, exist_ok=True)

    for i in range(1, NUM_CHAPTERS + 1):
        logger.info(f"\n--- 第 {i} 章 ---")

        # 3a. 构建 prompt
        logger.info("构建提示词...")
        prompt_text = build_chapter_prompt(
            api_key=draft_llm["api_key"],
            base_url=draft_llm["base_url"],
            model_name=draft_llm["model_name"],
            filepath=FILEPATH,
            novel_number=i,
            word_number=WORD_NUMBER,
            temperature=draft_llm["temperature"],
            user_guidance=PARAMS.get("user_guidance", ""),
            characters_involved=PARAMS.get("characters_involved", ""),
            key_items=PARAMS.get("key_items", ""),
            scene_location=PARAMS.get("scene_location", ""),
            time_constraint=PARAMS.get("time_constraint", ""),
            embedding_api_key=emb["embedding_api_key"],
            embedding_url=emb["embedding_url"],
            embedding_interface_format=emb["embedding_interface_format"],
            embedding_model_name=emb["embedding_model_name"],
            embedding_retrieval_k=emb["embedding_retrieval_k"],
            interface_format=draft_llm["interface_format"],
            max_tokens=draft_llm["max_tokens"],
            timeout=draft_llm["timeout"],
        )

        # 3b. 生成草稿
        logger.info(f"生成第{i}章草稿...")
        draft_text = generate_chapter_draft(
            api_key=draft_llm["api_key"],
            base_url=draft_llm["base_url"],
            model_name=draft_llm["model_name"],
            filepath=FILEPATH,
            novel_number=i,
            word_number=WORD_NUMBER,
            temperature=draft_llm["temperature"],
            user_guidance=PARAMS.get("user_guidance", ""),
            characters_involved=PARAMS.get("characters_involved", ""),
            key_items=PARAMS.get("key_items", ""),
            scene_location=PARAMS.get("scene_location", ""),
            time_constraint=PARAMS.get("time_constraint", ""),
            embedding_api_key=emb["embedding_api_key"],
            embedding_url=emb["embedding_url"],
            embedding_interface_format=emb["embedding_interface_format"],
            embedding_model_name=emb["embedding_model_name"],
            embedding_retrieval_k=emb["embedding_retrieval_k"],
            interface_format=draft_llm["interface_format"],
            max_tokens=draft_llm["max_tokens"],
            timeout=draft_llm["timeout"],
            custom_prompt_text=prompt_text,
        )

        if not draft_text.strip():
            logger.error(f"❌ 第{i}章草稿生成失败，跳过")
            continue

        # 3c. 检查字数，不够则扩写
        wc = get_word_count(draft_text)
        logger.info(f"第{i}章草稿字数：{wc}")
        if wc < 0.7 * WORD_NUMBER:
            logger.info(f"字数不足 ({wc} < {int(0.7 * WORD_NUMBER)})，开始扩写...")
            enriched = enrich_chapter_text(
                chapter_text=draft_text,
                word_number=WORD_NUMBER,
                api_key=draft_llm["api_key"],
                base_url=draft_llm["base_url"],
                model_name=draft_llm["model_name"],
                temperature=draft_llm["temperature"],
                interface_format=draft_llm["interface_format"],
                max_tokens=draft_llm["max_tokens"],
                timeout=draft_llm["timeout"],
            )
            draft_text = enriched
            logger.info(f"扩写后字数：{get_word_count(draft_text)}")

        # 3d. 保存文件 + 定稿
        chapter_path = os.path.join(chapters_dir, f"chapter_{i}.txt")
        clear_file_content(chapter_path)
        save_string_to_txt(draft_text, chapter_path)

        logger.info(f"定稿第{i}章...")
        finalize_chapter(
            novel_number=i,
            word_number=WORD_NUMBER,
            api_key=final_llm["api_key"],
            base_url=final_llm["base_url"],
            model_name=final_llm["model_name"],
            temperature=final_llm["temperature"],
            filepath=FILEPATH,
            embedding_api_key=emb["embedding_api_key"],
            embedding_url=emb["embedding_url"],
            embedding_interface_format=emb["embedding_interface_format"],
            embedding_model_name=emb["embedding_model_name"],
            interface_format=final_llm["interface_format"],
            max_tokens=final_llm["max_tokens"],
            timeout=final_llm["timeout"],
        )

        # 3e. 添加说话人标记（后处理）
        logger.info(f"为第{i}章添加说话人标记...")
        try:
            from novel_generator.speaker_tagger import tag_chapter_file
            character_state_file = os.path.join(FILEPATH, "character_state.txt")
            tagged_text = tag_chapter_file(
                chapter_file_path=chapter_path,
                character_state_file=character_state_file,
                output_file_path=chapter_path,  # 覆盖原文件
                interface_format=draft_llm["interface_format"],
                api_key=draft_llm["api_key"],
                base_url=draft_llm["base_url"],
                model_name=draft_llm["model_name"],
                temperature=0.3,  # 标记任务用低温
                max_tokens=draft_llm["max_tokens"],
                timeout=draft_llm["timeout"],
            )
            if tagged_text:
                logger.info(f"✅ 第{i}章说话人标记添加完成")
            else:
                logger.warning(f"⚠️ 第{i}章说话人标记添加失败，保留原文")
        except Exception as e:
            logger.error(f"⚠️ 第{i}章说话人标记添加失败：{str(e)}，保留原文")

        logger.info(f"✅ 第{i}章完成！")

    logger.info("\n" + "=" * 50)
    logger.info("🎉 全部完成！")
    logger.info(f"保存路径：{FILEPATH}")
    logger.info("=" * 50)


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"

    if step == "architecture":
        step_architecture()
    elif step == "blueprint":
        step_blueprint()
    elif step == "chapters":
        step_batch_chapters()
    else:
        step_architecture()
        step_blueprint()
        step_batch_chapters()
