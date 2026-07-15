# Task Plan: 深渊战记对话说话人标记系统

## Goal
为 AI_NovelGenerator 项目新增"对话说话人标记"功能，实现：
1. 章节生成后自动用 LLM 标注每段对话的说话人
2. 打包 HTML 时解析标记输出 `<p speaker="角色名">` 属性
3. 生成带颜色高亮的检查版 HTML 方便用户 review
4. 最终输出配音版 HTML，供 TTS 脚本准确识别角色

## Current Phase
Phase 0 — 规划中（等待用户说"开始实现"）

## Phases

### Phase 1: 调研与方案设计（已完成）
- [x] 分析 AI_NovelGenerator 项目架构
- [x] 确认章节生成流程：`build_chapter_prompt()` → `generate_chapter_draft()` → `chapter_N.txt`
- [x] 确认 HTML 打包流程：`build-unified.js` 的 `textToHtml()`
- [x] 确认角色数据来源：`character_state.txt`
- [x] 确定方案 B：新增后处理步骤 + 改造打包脚本
- **Status:** complete

### Phase 2: 新增说话人标记 Prompt
- [ ] 在 `prompt_definitions.py` 末尾添加 `speaker_tag_prompt`
- [ ] Prompt 设计要点：
  - 输入：章节正文 + 角色列表（从 character_state.txt 提取）
  - 输出：带 `[说话人:XXX]` 标记的文本
  - 规则：拆分旁白和对话，多人对话分段标注，内心独白标 `type="thought"`
- **Status:** pending

### Phase 3: 新增后处理模块
- [ ] 创建 `novel_generator/speaker_tagger.py`
- [ ] 实现 `tag_chapter_speakers(chapter_text, character_names)` 函数
- [ ] 调用 LLM 添加说话人标记
- [ ] 保存带标记的 txt 文件（如 `chapter_N_tagged.txt`）
- **Status:** pending

### Phase 4: 集成到生成流程
- [ ] 修改 `run_pipeline.py` 的 `step_batch_chapters()`
- [ ] 在草稿生成后、定稿前调用说话人标记
- [ ] 可选：在 GUI (`ui/generation_handlers.py`) 添加"为当前章节添加说话人标记"按钮
- **Status:** pending

### Phase 5: 改造 HTML 打包脚本
- [ ] 修改 `build-unified.js` 的 `textToHtml()` 函数
- [ ] 解析 `[说话人:XXX]` 标记
- [ ] 输出 `<p speaker="XXX">` 或 `<p speaker="XXX" type="thought">`
- [ ] 生成两个文件：
  - `深渊战记_配音版.html` — 带 speaker 标记的完整 HTML
  - `深渊战记_配音检查.html` — 带颜色高亮的版本
- **Status:** pending

### Phase 6: 测试与验证
- [ ] 用第 1 章测试完整流程
- [ ] 验证标记准确率
- [ ] 验证 HTML 输出格式
- [ ] 验证 TTS 脚本能正确读取 speaker 属性
- **Status:** pending

### Phase 7: 批量处理已有章节（可选）
- [ ] 为已有 44 章批量添加说话人标记
- [ ] 生成检查版 HTML 供用户 review
- [ ] 修正标记错误
- **Status:** pending

## Key Decisions
| Decision | Rationale |
|----------|-----------|
| 标记格式用 `[说话人:XXX]` | 纯文本可读，不影响阅读，打包脚本可解析 |
| 后处理而非改生成 Prompt | 隔离性好，不影响小说生成质量 |
| 复用 character_state.txt | 已有完整角色列表，无需额外维护 |
| 输出两个 HTML 文件 | 配音版用于 TTS，检查版用于人工 review |
| 内心独白用 `type="thought"` | 区分实际对话和内心活动，TTS 可做不同处理 |

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|
| — | — | 尚未开始实现 |

## Notes
- 等待用户说"开始实现"后开始 Phase 2
- 标记格式示例：
  ```
  [说话人:汤姆]"你好。"
  他笑了笑。
  [说话人:莉莉]"走吧。"
  [说话人:汤姆 type="thought"]这次恐怕凶多吉少。
  ```
- HTML 输出示例：
  ```html
  <p speaker="汤姆">"你好。"</p>
  <p>他笑了笑。</p>
  <p speaker="莉莉">"走吧。"</p>
  <p speaker="汤姆" type="thought">这次恐怕凶多吉少。</p>
  ```
