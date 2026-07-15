#!/usr/bin/env python3
"""
rewrite_novel.py — 用 qwen3.7-max 逐章重写《六楼》
10 章合并为 8 章，每章写完后自动跑机械检测。
"""
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, "/Users/gemii/Desktop/Opencode/autonovel")
from api_client import call_api, WRITER_MODEL

ORIGINAL_DIR = Path("/Users/gemii/Desktop/Opencode/AI_NovelGenerator/六楼小说原稿")
OUTPUT_DIR = Path("/Users/gemii/Desktop/Opencode/AI_NovelGenerator/六楼小说修订稿")
CHAPTERS_OUT = OUTPUT_DIR / "chapters"

SETTING = (ORIGINAL_DIR / "完整设定.md").read_text(encoding="utf-8")

CHAPTER_MAP = [
    {"new": 1, "sources": [1], "title": "清洁工的尖叫"},
    {"new": 2, "sources": [2], "title": "时间拼图"},
    {"new": 3, "sources": [3], "title": "各怀鬼胎"},
    {"new": 4, "sources": [4], "title": "天台上的耳朵"},
    {"new": 5, "sources": [5], "title": "匿名信"},
    {"new": 6, "sources": [6, 7], "title": "领带"},
    {"new": 7, "sources": [8, 9], "title": "推理秀"},
    {"new": 8, "sources": [10], "title": "第四天"},
]

FIXES = {
    1: """- 增加陈建国袖口脏污的细节（通过刘阿姨视角，比如"他衬衫袖口好像沾了什么脏东西"）
- 增加感官细节：杂物间的霉味、消毒水味
- 消除所有 AI 味词汇""",

    2: """- 在调监控时，把 0:18 的模糊人影直接展示给读者（公平性：让读者也能看到这条线索）
- 消除所有 AI 味词汇
- 何明的推理过程用行为展示，不要直接说"何明知道这意味着什么" """,

    3: """- 增加李武的阴暗行为铺垫（比如电脑里发现跟踪偷拍的照片，作为红鲱鱼）
- 区分角色对话风格：王金贵市井粗粝、陈建国圆滑官腔、金小林油滑、张强直率情绪化、李武低声局促、王洁尖锐带四川口音
- 消除所有 AI 味词汇""",

    4: """- 金小林不要说"记不清了"，而是描述声音特征："那个女的声音很尖，带点南方口音；男的说话很平缓，尾音有点上扬"
- 增加王金贵"似乎折返"的假线索（比如楼梯间发现外卖包装袋）
- 消除所有 AI 味词汇""",

    5: """- 揭示王洁是匿名信的发送者
- 增加陈建国对王洁的 PUA 铺垫（深夜找她倾诉婚姻不幸、暗示她是唯一理解他的人）
- 消除所有 AI 味词汇""",

    6: """【本章合并原第 6 章和第 7 章】
- P0 修复：增加搜查陈建国小卧室的情节，在衣柜中发现深蓝色领带（与其他领带混在一起），林姐提取到疑似皮屑和纤维
- 化验袖口污渍
- 何明让林姐拍照固定陈建国手臂抓痕（不当众要求挽袖子）
- 消除所有 AI 味词汇
- 精简节奏，删减重复复盘和抽烟感叹""",

    7: """【本章合并原第 8 章和第 9 章】
- P0 修复：推理秀增加逻辑推演过程（为什么王洁一个人搬不动尸体、水渍大小的破绽）
- P0 修复：推理秀末尾当众揭开动机（赌球+勒索，"孙小美不是情人，是债主"）
- P1 修复：何明出示法医拍摄的抓痕特写照片（不当众挽袖子）
- P1 修复：王洁先狡辩"指纹是白天拿清洁剂留的"，再被铁证击溃
- P1 修复：陈建国要求律师在场，直到何明点破"老婆会知道你赌球"才崩溃
- 消除所有 AI 味词汇""",

    8: """- 压缩陈建国的认罪独白，不要大段自述
- 何明冷冷地把证据摆出来击溃防线
- 以何明下班吃面、看儿子照片作为余韵结尾
- 消除所有 AI 味词汇""",
}

WRITING_RULES = """## 写作规则
1. 保持阿加莎·克里斯蒂风格：封闭空间、有限嫌疑人、侦探视角叙事
2. 绝对禁止使用以下词汇（出现任何一个就是失败）：微微、缓缓、轻轻、默默、静静、淡淡、渐渐、悄悄、慢慢、暗暗、不禁、仿佛、宛如、犹如
3. 绝对禁止使用以下表达：瞳孔收缩、空气凝固、像一尊雕像、脸色苍白、心如刀割、一股电流
4. 展示而非告诉：用具体行为和感官细节表达情绪，绝不直接写"他感到恐惧""她很紧张"
5. 每个角色的说话方式必须有明确辨识度：
   - 王金贵（外卖员）：市井、粗粝、带抱怨，"老子起早贪黑跑单"
   - 陈建国（合伙人）：圆滑、打官腔、滴水不漏，用词讲究
   - 金小林（小偷）：油滑、察言观色、说话留余地
   - 张强（男朋友）：直率、情绪化、声音大
   - 李武（数据分析）：声音低、说话少、局促不安
   - 王洁（咨询顾问）：尖锐、偶尔冒出四川口音
   - 何明（刑警队长）：沉稳、问话精准、不废话、不表态
6. 增加感官细节：嗅觉（霉味、咖啡酸味）、触觉（冰凉的门把手）、声音（空调嗡嗡声）
7. 不增加原稿和设定中没有的剧情设定，只修复逻辑漏洞和润色文笔
8. 字数控制在原稿的 80%-120% 范围内
9. 纯文本输出，不要 markdown 格式、不要子标题、不要 emoji
10. 章节开头写"第X章 标题"，然后直接开始正文"""


def read_original(chapter_num: int) -> str:
    path = ORIGINAL_DIR / "chapters" / f"chapter_{chapter_num}.txt"
    return path.read_text(encoding="utf-8")


def get_prev_ending(new_chapter_num: int) -> str:
    if new_chapter_num <= 1:
        return ""
    prev_path = CHAPTERS_OUT / f"chapter_{new_chapter_num - 1}.txt"
    if prev_path.exists():
        text = prev_path.read_text(encoding="utf-8")
        return text[-500:] if len(text) > 500 else text
    return ""


def build_prompt(new_ch: int, sources: list[int], title: str, fixes: str, prev_ending: str) -> str:
    originals = ""
    for src in sources:
        text = read_original(src)
        if len(sources) > 1:
            originals += f"\n\n--- 原第 {src} 章 ---\n\n{text}"
        else:
            originals += text

    prev_section = ""
    if prev_ending:
        prev_section = f"\n\n## 前一章结尾（衔接用，不要重复）\n{prev_ending}"

    return f"""你是一个推理小说作家，正在重写《六楼》的第 {new_ch} 章「{title}」。

## 完整设定文档
{SETTING}
{prev_section}

## 原稿（第 {new_ch} 章，来源：原第 {','.join(str(s) for s in sources)} 章）
{originals}

## 本章修复要求
{fixes}

{WRITING_RULES}

现在请输出完整的第 {new_ch} 章正文："""


TIER2_WORDS = [
    "微微", "缓缓", "轻轻", "默默", "静静", "淡淡",
    "渐渐", "悄悄", "慢慢", "暗暗",
]

FICTION_TELLS = [
    r"瞳孔.*?收缩", r"空气.*?凝固", r"像.*?雕像",
    r"脸色.*?苍白", r"声音.*?颤抖",
]


def quick_check(text: str) -> dict:
    issues = {}
    for w in TIER2_WORDS:
        count = text.count(w)
        if count > 0:
            issues[w] = count
    for p in FICTION_TELLS:
        matches = re.findall(p, text)
        if matches:
            issues[p] = len(matches)
    return issues


def main():
    CHAPTERS_OUT.mkdir(parents=True, exist_ok=True)

    start_from = int(sys.argv[1]) if len(sys.argv) > 1 else 1

    for ch_info in CHAPTER_MAP:
        new_num = ch_info["new"]
        if new_num < start_from:
            continue

        sources = ch_info["sources"]
        title = ch_info["title"]
        fixes = FIXES[new_num]

        print(f"\n{'='*60}")
        print(f"重写第 {new_num} 章「{title}」（来源：原第 {','.join(str(s) for s in sources)} 章）")
        print(f"{'='*60}")

        prev_ending = get_prev_ending(new_num)
        prompt = build_prompt(new_num, sources, title, fixes, prev_ending)

        print(f"Prompt 长度: {len(prompt):,} 字符")
        print(f"调用 {WRITER_MODEL}...")

        start_time = time.time()
        result = call_api(
            model=WRITER_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=16000,
            temperature=0.8,
            timeout=600,
        )
        elapsed = time.time() - start_time

        result = result.strip()
        char_count = len(result)
        print(f"完成！耗时 {elapsed:.1f}s，输出 {char_count:,} 字")

        issues = quick_check(result)
        if issues:
            print(f"⚠️ 检测到 AI 味词汇: {issues}")
        else:
            print("✅ 无 AI 味词汇")

        output_path = CHAPTERS_OUT / f"chapter_{new_num}.txt"
        output_path.write_text(result, encoding="utf-8")
        print(f"已保存: {output_path}")

    print(f"\n{'='*60}")
    print("全部章节重写完成！")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
