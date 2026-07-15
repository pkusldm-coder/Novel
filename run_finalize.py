#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单独定稿指定章节"""
import sys, os, json, logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    CONFIG = json.load(f)
PARAMS = CONFIG["other_params"]
FILEPATH = PARAMS["filepath"]

def get_llm_params(config_name):
    c = CONFIG["llm_configs"][config_name]
    return {"interface_format": c["interface_format"], "api_key": c["api_key"], "base_url": c["base_url"],
            "model_name": c["model_name"], "temperature": c["temperature"], "max_tokens": c["max_tokens"],
            "timeout": c["timeout"]}

os.chdir(os.path.dirname(os.path.abspath(__file__)))
from novel_generator.finalization import finalize_chapter
from utils import read_file

chap = int(sys.argv[1])
final_llm = get_llm_params(CONFIG["choose_configs"]["final_chapter_llm"])
emb_name = CONFIG.get("last_embedding_interface_format", "OpenAI")
emb = {"embedding_api_key": "", "embedding_url": "", "embedding_interface_format": "", "embedding_model_name": ""}
if emb_name in CONFIG.get("embedding_configs", {}):
    c = CONFIG["embedding_configs"][emb_name]
    emb = {"embedding_api_key": c.get("api_key",""), "embedding_url": c.get("base_url",""),
           "embedding_interface_format": c.get("interface_format",""), "embedding_model_name": c.get("model_name","")}

logger.info(f"定稿第{chap}章...")
finalize_chapter(
    novel_number=chap, word_number=int(PARAMS["word_number"]),
    api_key=final_llm["api_key"], base_url=final_llm["base_url"],
    model_name=final_llm["model_name"], temperature=final_llm["temperature"],
    filepath=FILEPATH,
    embedding_api_key=emb["embedding_api_key"], embedding_url=emb["embedding_url"],
    embedding_interface_format=emb["embedding_interface_format"],
    embedding_model_name=emb["embedding_model_name"],
    interface_format=final_llm["interface_format"],
    max_tokens=final_llm["max_tokens"], timeout=final_llm["timeout"],
)
logger.info(f"✅ 第{chap}章定稿完成")
