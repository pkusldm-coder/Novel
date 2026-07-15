const fs = require('fs');
const path = require('path');

// 配置
const baseDir = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator/猫鼠狗小说原稿/深渊战记';
const outputFile = path.join(baseDir, '深渊战记_配音版.html');
const checkFile = path.join(baseDir, '深渊战记_配音检查.html');

// 三个部的章节目录
const chapterGroups = [
  { name: '第一部·深渊苏醒', dir: path.join(baseDir, 'chapters'), bookNum: 1 },
  { name: '第二部·远征深渊', dir: path.join(baseDir, 'chapters_II'), bookNum: 2 },
  { name: '第三部·深渊终战', dir: path.join(baseDir, 'chapters_III'), bookNum: 3 },
];

// 角色声音映射（根据用户分配）
const ROLE_VOICES = {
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
  '朵拉': 'Xiaoxiao',
  '残魂': 'YunJian',
  '古斯塔夫': 'YunJian',
  '导师': 'YunJian',
  '猫族长老': 'Yunyang',
  '老者': 'Yunyang',
  '猫无敌': 'Yunyang',
  '鼠来宝': 'YunJian',
  // 龙套角色
  '宿主': 'Yunxi',
  '附魔师': 'Yunxi',
  '副官': 'Yunxi',
  '炮手': 'Yunxi',
  '守卫': 'Yunxi',
  '士兵': 'Yunxi',
  '信使': 'Yunxi',
  '工匠': 'Yunxi',
  '村民': 'Xiaoxiao',
  '幻象泰克': 'Yunxia',
};

// 角色颜色映射（用于检查版）
const ROLE_COLORS = {
  'narrator': '#d4c5a9',  // 旁白：默认米色
  '汤姆': '#4a90d9',      // 蓝色
  '杰瑞': '#d9a74a',      // 金色
  '斯派克': '#d94a4a',    // 红色
  '泰克': '#4ad94a',      // 绿色
  '泰菲': '#d94ad9',      // 紫色
  '莉莉': '#4ad9d9',      // 青色
  '阿宝': '#d97a4a',      // 橙色
  '铁翼': '#8b0000',      // 深红
  '利维坦': '#4b0082',    // 靛青
  '黑魔王': '#2f004f',    // 深紫
  '朵拉': '#ff69b4',      // 粉红
  '残魂': '#808080',      // 灰色
  '古斯塔夫': '#696969',  // 暗灰
  '导师': '#556b2f',      // 橄榄绿
  '猫族长老': '#8b4513',  // 鞍褐
  '老者': '#a0522d',      // 赭色
  '猫无敌': '#cd853f',    // 秘鲁色
  '鼠来宝': '#deb887',    // 实木色
  // 龙套角色
  '宿主': '#778899',      // 浅石板灰
  '附魔师': '#b0c4de',    // 浅钢蓝
  '副官': '#708090',      // 石板灰
  '炮手': '#5f9ea0',      // 军蓝
  '守卫': '#6b8e23',      // 橄榄绿
  '士兵': '#556b2f',      // 暗橄榄绿
  '信使': '#8fbc8f',      // 暗海绿
  '工匠': '#bc8f8f',      // 暗玫瑰棕
  '村民': '#d2b48c',      // 棕褐
  '幻象泰克': '#9370db',  // 中紫
  '未知': '#ff0000',      // 红色（标记错误）
};

/**
 * 解析带说话人标记的文本
 * 输入：[说话人:汤姆]"你好。"\n他笑了笑。\n[说话人:莉莉]"走吧。"
 * 输出：[{speaker: '汤姆', text: '"你好。"'}, {speaker: 'narrator', text: '他笑了笑。'}, ...]
 */
function parseSpeakerTags(text) {
  const lines = text.split('\n');
  const segments = [];
  let currentSpeaker = 'narrator';
  let currentType = null;
  let currentText = [];

  function flush() {
    if (currentText.length > 0) {
      segments.push({
        speaker: currentSpeaker,
        type: currentType,
        text: currentText.join('\n').trim()
      });
      currentText = [];
    }
  }

  for (const line of lines) {
    const match = line.match(/^\[说话人:([^\]]+)\]\s*(.*)/);
    if (match) {
      const speaker = match[1].trim();
      const isThought = speaker.includes('type="thought"');
      const cleanSpeaker = speaker.replace(/\s*type="thought"\s*/g, '').trim();
      
      flush();
      currentSpeaker = cleanSpeaker;
      currentType = isThought ? 'thought' : null;
      if (match[2].trim()) {
        currentText.push(match[2].trim());
      }
    } else if (line.trim()) {
      currentText.push(line);
    }
  }

  flush();
  return segments;
}

/**
 * 将文本段落转为 HTML
 */
function segmentsToHtml(segments, forCheck = false) {
  return segments.map(seg => {
    if (!seg.text) return '';
    
    const speaker = seg.speaker || 'narrator';
    const typeAttr = seg.type ? ` type="${seg.type}"` : '';
    const escapedText = escapeHtml(seg.text);
    
    if (forCheck) {
      const color = ROLE_COLORS[speaker] || ROLE_COLORS['未知'] || '#ff0000';
      const bgColor = speaker === 'narrator' ? 'transparent' : `${color}15`;
      const borderColor = speaker === 'narrator' ? 'transparent' : `${color}40`;
      const label = speaker === 'narrator' ? '' : `<span class="speaker-label" style="color:${color}">[${speaker}]</span> `;
      
      return `<p class="check-segment" data-speaker="${escapeHtml(speaker)}" style="background:${bgColor};border-left:3px solid ${borderColor};padding-left:8px;margin:4px 0;">${label}${escapedText}</p>`;
    }
    
    if (speaker === 'narrator') {
      return `<p>${escapedText}</p>`;
    }
    
    return `<p speaker="${escapeHtml(speaker)}"${typeAttr}>${escapedText}</p>`;
  }).filter(Boolean).join('\n');
}

function escapeHtml(text) {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

/**
 * 读取章节文件
 */
function readChapter(group, num) {
  const filePath = path.join(group.dir, `chapter_${num}.txt`);
  if (!fs.existsSync(filePath)) {
    return null;
  }
  return fs.readFileSync(filePath, 'utf-8').trim();
}

/**
 * 获取章节标题
 */
function getChapterTitle(num, text) {
  const lines = text.split('\n');
  for (const line of lines) {
    if (line.startsWith('[说话人:')) continue;
    if (line.trim() && line.length < 100) {
      return line.trim().substring(0, 50);
    }
  }
  return `第${num}章`;
}

// 主流程
console.log('📖 开始生成配音版 HTML...');

// 读取所有章节（三个部）
const chapters = [];
for (const group of chapterGroups) {
  console.log(`\n📚 ${group.name}:`);
  let num = 1;
  while (true) {
    const text = readChapter(group, num);
    if (!text) break;
    
    const segments = parseSpeakerTags(text);
    const title = getChapterTitle(num, text);
    
    chapters.push({
      num,
      bookNum: group.bookNum,
      bookName: group.name,
      title,
      text,
      segments
    });
    
    console.log(`  ✅ 第${num}章: ${title} (${segments.length}段)`);
    num++;
  }
}

console.log(`\n📊 共读取 ${chapters.length} 章`);

// 统计角色分布
const roleStats = {};
chapters.forEach(ch => {
  ch.segments.forEach(seg => {
    const speaker = seg.speaker || 'narrator';
    roleStats[speaker] = (roleStats[speaker] || 0) + 1;
  });
});

console.log('\n🎭 角色分布:');
Object.entries(roleStats)
  .sort((a, b) => b[1] - a[1])
  .forEach(([role, count]) => {
    const voice = ROLE_VOICES[role] || '未知';
    console.log(`  ${role}: ${count}段 → ${voice}`);
  });

// 生成章节 HTML（按部分组）
function generateChapterHtml(chapters, forCheck) {
  let html = '';
  let currentBook = 0;
  
  for (const ch of chapters) {
    if (ch.bookNum !== currentBook) {
      currentBook = ch.bookNum;
      html += `<div class="book-header"><h2>📖 ${ch.bookName}</h2></div>\n`;
    }
    html += `<div class="chapter" id="book${ch.bookNum}-ch${ch.num}">
  <h2>${escapeHtml(ch.title)}</h2>
  ${segmentsToHtml(ch.segments, forCheck)}
</div>\n`;
  }
  return html;
}

// 生成配音版 HTML
const dubbingHtml = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>深渊战记 · 配音版</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans SC", serif;
  background: #0a0a0a;
  color: #d4c5a9;
  line-height: 2;
  padding: 20px;
}
.book-header {
  text-align: center;
  padding: 40px 20px;
  margin: 40px 0 20px;
  border-top: 2px solid #f4d03f;
  border-bottom: 2px solid #f4d03f;
}
.book-header h2 {
  color: #f4d03f;
  font-size: 2em;
  letter-spacing: 4px;
}
.chapter {
  max-width: 800px;
  margin: 0 auto 60px;
  padding: 30px;
  background: #1a1a1a;
  border-radius: 16px;
  border: 1px solid rgba(255,255,255,0.06);
}
.chapter h2 {
  color: #f4d03f;
  font-size: 1.8em;
  margin-bottom: 20px;
  text-align: center;
  letter-spacing: 3px;
}
p {
  margin: 12px 0;
  text-indent: 2em;
}
p[speaker] {
  text-indent: 0;
  padding-left: 1em;
  border-left: 3px solid rgba(255,255,255,0.1);
}
p[speaker][type="thought"] {
  font-style: italic;
  color: #a09080;
  border-left-color: rgba(255,255,255,0.05);
}
</style>
</head>
<body>
<div class="header" style="text-align:center;padding:40px 20px;border-bottom:3px solid #f4d03f;margin-bottom:40px;">
  <h1 style="color:#f4d03f;font-size:2.4em;letter-spacing:6px;">深渊战记 · 配音版</h1>
  <p style="color:#a09080;margin-top:8px;">带说话人标记 · 供 TTS 使用 · 全集${chapters.length}章</p>
</div>
${generateChapterHtml(chapters, false)}
</body>
</html>`;

fs.writeFileSync(outputFile, dubbingHtml, 'utf-8');
console.log(`\n✅ 配音版 HTML 已保存: ${outputFile}`);

// 生成检查版 HTML（带颜色高亮）
const checkHtml = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>深渊战记 · 配音检查版</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans SC", serif;
  background: #0a0a0a;
  color: #d4c5a9;
  line-height: 2;
  padding: 20px;
}
.chapter {
  max-width: 900px;
  margin: 0 auto 60px;
  padding: 30px;
  background: #1a1a1a;
  border-radius: 16px;
  border: 1px solid rgba(255,255,255,0.06);
}
.chapter h2 {
  color: #f4d03f;
  font-size: 1.8em;
  margin-bottom: 20px;
  text-align: center;
  letter-spacing: 3px;
}
.check-segment {
  margin: 4px 0;
  padding: 8px 12px;
  border-radius: 4px;
}
.speaker-label {
  font-weight: bold;
  font-size: 0.85em;
  margin-right: 6px;
}
.book-header {
  text-align: center;
  padding: 40px 20px;
  margin: 40px 0 20px;
  border-top: 2px solid #f4d03f;
  border-bottom: 2px solid #f4d03f;
}
.book-header h2 {
  color: #f4d03f;
  font-size: 2em;
  letter-spacing: 4px;
}
.legend {
  position: fixed;
  top: 20px;
  right: 20px;
  background: rgba(26,26,26,0.95);
  padding: 16px;
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.1);
  max-height: 80vh;
  overflow-y: auto;
  font-size: 0.85em;
}
.legend h3 {
  color: #f4d03f;
  margin-bottom: 12px;
  font-size: 1em;
}
.legend-item {
  display: flex;
  align-items: center;
  margin: 6px 0;
}
.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 4px;
  margin-right: 8px;
  border: 1px solid rgba(255,255,255,0.2);
}
</style>
</head>
<body>
<div class="header" style="text-align:center;padding:40px 20px;border-bottom:3px solid #f4d03f;margin-bottom:40px;">
  <h1 style="color:#f4d03f;font-size:2.4em;letter-spacing:6px;">深渊战记 · 配音检查版</h1>
  <p style="color:#a09080;margin-top:8px;">不同角色用不同颜色高亮 · 请检查标记是否正确 · 全集${chapters.length}章</p>
</div>
<div class="legend">
  <h3>🎭 角色图例</h3>
  ${Object.entries(ROLE_COLORS)
    .filter(([role]) => role !== 'narrator' && role !== '未知')
    .map(([role, color]) => `
    <div class="legend-item">
      <div class="legend-color" style="background:${color}"></div>
      <span>${role} → ${ROLE_VOICES[role] || '未分配'}</span>
    </div>
  `).join('')}
</div>
${generateChapterHtml(chapters, true)}
</body>
</html>`;

fs.writeFileSync(checkFile, checkHtml, 'utf-8');
console.log(`✅ 检查版 HTML 已保存: ${checkFile}`);

console.log('\n🎉 全部完成！');
console.log('\n使用说明:');
console.log('1. 打开检查版 HTML 在浏览器中查看');
console.log('2. 检查标记是否正确（不同颜色代表不同角色）');
console.log('3. 如有错误，修改章节 txt 文件中的 [说话人:XXX] 标记');
console.log('4. 确认无误后，运行 TTS 脚本生成音频');
