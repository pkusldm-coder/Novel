const fs = require('fs');
const path = require('path');

const baseDir = '/Users/gemii/Desktop/Opencode/AI_NovelGenerator';
const book1Dir = path.join(baseDir, '小说原稿', '第一部');
const book2Dir = path.join(baseDir, '小说原稿', '第二部');
const book3Dir = path.join(baseDir, '小说原稿', '第三部');
const outputFile = path.join(baseDir, '猫鼠狗三国战记全集.html');

const books = [
  {
    id: 'book1',
    title: '钢铁丛林·战火燃起',
    shortTitle: '第一部',
    chapterPrefix: '第',
    dir: book1Dir,
    chapters: 10
  },
  {
    id: 'book2',
    title: '图腾寻宝·勇闯天涯',
    shortTitle: '第二部',
    chapterPrefix: '第',
    dir: book2Dir,
    chapters: 10
  },
  {
    id: 'book3',
    title: '万兽圣殿·终极决战',
    shortTitle: '第三部',
    chapterPrefix: '第',
    dir: book3Dir,
    chapters: 10
  }
];

function readChapter(book, n) {
  const filePath = path.join(book.dir, `chapter_${n}.txt`);
  const content = fs.readFileSync(filePath, 'utf-8');
  const lines = content.split('\n');
  const titleLine = lines[0].replace(/^#\s*/, '').trim();
  const text = lines.slice(1).join('\n').trim();
  return { title: titleLine, text };
}

// Read all chapters
const allChapters = [];
books.forEach(book => {
  for (let i = 1; i <= book.chapters; i++) {
    const ch = readChapter(book, i);
    allChapters.push({
      bookId: book.id,
      bookTitle: book.title,
      bookShort: book.shortTitle,
      num: i,
      title: ch.title,
      text: ch.text
    });
  }
});

// Convert plain text to HTML paragraphs
function textToHtml(text) {
  // Split by double newlines for paragraphs
  const blocks = text.split(/\n\n+/);
  return blocks.map(block => {
    block = block.trim();
    if (!block) return '';
    const lines = block.split('\n').filter(l => l.trim());
    // Check if it's a single line dialogue
    if (lines.length === 1 && (lines[0].startsWith('"') || lines[0].startsWith('"'))) {
      return `<p class="dialogue">${escapeHtml(lines[0])}</p>`;
    }
    if (lines.length <= 2) {
      return lines.map(l => {
        if (l.startsWith('"') || l.startsWith('"')) return `<p class="dialogue">${escapeHtml(l)}</p>`;
        return `<p>${escapeHtml(l)}</p>`;
      }).join('\n');
    }
    return lines.map(l => {
      if (l.startsWith('"') || l.startsWith('"')) return `<p class="dialogue">${escapeHtml(l)}</p>`;
      return `<p>${escapeHtml(l)}</p>`;
    }).join('\n');
  }).filter(b => b).join('\n');
}

function escapeHtml(text) {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

// Build sidebar links
const sidebarLinks = {};
books.forEach(book => {
  sidebarLinks[book.id] = [];
  for (let i = 0; i < book.chapters; i++) {
    const ch = allChapters.find(c => c.bookId === book.id && c.num === i + 1);
    const shortTitle = ch.title.replace(/第\d+章[：:\s]*/, '');
    sidebarLinks[book.id].push({ num: i + 1, shortTitle });
  }
});

// Build prologue (引子)
const prologueHtml = `
<div class="chapter visible" id="prologue" data-book="prologue">
  <div class="chapter-bookmark" style="background: var(--gold); color: var(--deep-blue);">引子</div>
  <h2>引子：三族与远古图腾</h2>
  <p>在很久很久以前，大陆上生活着三个古老的种族——猫族、鼠族和狗族。</p>
  <p>猫族栖息在钢铁丛林般的城邦之中，天生力大无穷，爪牙锋利如刀。他们的祖先铸造了一枚远古图腾——<strong>力量之爪</strong>，传说握住它的人，能获得劈开山岳的力量。</p>
  <p>鼠族居住在地下迷宫与蒸汽管道交织的洞穴深处。他们体型虽小，却拥有无与伦比的智慧。他们的图腾名为<strong>智慧之心</strong>，据说它能看穿一切谜题，甚至能读懂敌人的心思。</p>
  <p>狗族驰骋在广袤的荒原与冰川之上，以忠诚和勇气闻名。他们的图腾是<strong>忠诚之魂</strong>，传说它能让持有者刀枪不入，万夫莫敌。</p>
  <p>三族各据一方，相安无事度过了漫长的岁月。然而，大陆边缘的深渊之中，一股黑暗的力量正在苏醒。</p>
  <p>老鹰国的王子<strong>鹰无邪</strong>，野心勃勃，妄图征服整个大陆。他在远古战争中被猫族勇士击败，坠入深渊。但死亡并非终点——深渊的黑暗力量将他改造为半机械的怪物。他不再是鹰无邪，而是<strong>铁翼将军</strong>——一只翅膀化作钢铁、双眼燃烧红光的恐怖存在。</p>
  <p>铁翼将军统帅蛇国大军，驾驶着遮天蔽日的铁翼巨舰，向三族发动了毁灭性的战争。钢铁暴雨倾泻而下，城邦化为废墟，灵脉枯竭，大陆陷入前所未有的黑暗。</p>
  <p>在这生死存亡之际，三族不得不放下世代恩怨，寻找失散的远古图腾。而承担这一使命的，是三个年轻的灵魂——</p>
  <p>猫国的<strong>汤姆</strong>，蓝黑色毛发的大将军，猫无敌老国王的孙子，骄傲而勇敢；</p>
  <p>鼠国的<strong>杰瑞</strong>，足智多谋却胆小怕事的军师，和他七岁的小侄子<strong>泰菲</strong>，一个拥有神秘心灵之光的孩子；</p>
  <p>狗国的<strong>斯派克</strong>元帅和他的儿子<strong>泰克</strong>，一个身经百战的猛将，一个热血冲动的少年。</p>
  <p>他们的旅途，从一座崩塌的矿洞开始……</p>
  <p style="text-align: center; margin-top: 30px; color: var(--gold); font-size: 1.2em; letter-spacing: 4px;">⚔️ 故事由此展开 ⚔️</p>
</div>`;

// Build chapter content HTML
const chapterContents = allChapters.map((ch, idx) => {
  const html = textToHtml(ch.text);
  return `
<div class="chapter" id="ch-${idx}" data-book="${ch.bookId}">
  <div class="chapter-bookmark">${ch.bookShort}</div>
  <h2>${escapeHtml(ch.title)}</h2>
  ${html}
</div>`;
}).join('\n');

// Build appendix (人物小传)
const appendixHtml = `
<div class="chapter" id="appendix" data-book="appendix">
  <div class="chapter-bookmark" style="background: var(--gold); color: var(--deep-blue);">附录</div>
  <h2>人物小传与关系表</h2>

  <div class="appendix-section">
    <h3>🐱 猫国（力量之爪）</h3>

    <div class="char-card">
      <h4>猫无敌 <span class="char-title">猫国老国王</span></h4>
      <p>年迈的老猫国王，眼神锐利如星辰，声音像远古铜钟。威严而慈爱，年轻时曾救过藏羚羊族族长白角爷爷的命。在最终之战中为保护联军重伤昏迷，后坐轮椅见证三族和平，将王位传给孙子汤姆。</p>
      <p class="char-quote">"孩子们，你们知道那座圣殿意味着什么吗？"</p>
    </div>

    <div class="char-card">
      <h4>汤姆 <span class="char-title">猫国大将军·猫无敌之孙</span></h4>
      <p>蓝黑色毛发，金色瞳孔，战斗时身披黄金战甲。从骄傲自大的少年成长为真正的领袖。拥有金色雷电之力——不是金色毛发，是雷电。第一部与鼠狗交战，第二部踏上寻宝之旅，第三部成为三族联军核心，最终加冕为三族之王。</p>
      <p class="char-quote">"爷爷，这顶王冠应该属于您。"</p>
    </div>

    <div class="char-card">
      <h4>布奇 <span class="char-title">猫国副将·灰色大猫·叛徒</span></h4>
      <p>灰色毛发，体型健壮的猫。年轻时与狗国元帅斯派克是战场兄弟——一段猫与狗的跨种族友谊。后来背叛猫国，成为故事中最悲剧的人物。最终在猫国审判中被处决，斯派克出席葬礼，为这段友谊画上句号。</p>
    </div>
  </div>

  <div class="appendix-section">
    <h3>🐭 鼠国（智慧之心）</h3>

    <div class="char-card">
      <h4>鼠来宝 <span class="char-title">鼠国国王·泰菲之父</span></h4>
      <p>灰色皮毛，大眼睛（与泰菲一模一样），左臂因保护智慧之心而受伤。睿智平和，关键时刻有决断力。为保护图腾受伤坐轮椅，在三族联军会议上发挥关键作用，最终与泰菲团聚。</p>
    </div>

    <div class="char-card">
      <h4>杰瑞 <span class="char-title">鼠国军师·泰菲的叔叔</span></h4>
      <p>棕色小老鼠，胡须灵活。足智多谋但眼高于顶，勇气不足——他的成长弧线是从胆怯到勇敢的蜕变。红石机关天才，擅长发明创造。第一部聪明但躲在后面出主意，第二部在海底冒险中学会面对恐惧，第三部成为真正的智者。</p>
    </div>

    <div class="char-card">
      <h4>泰菲 <span class="char-title">鼠来宝之子·7岁·心灵之光</span></h4>
      <p>小老鼠，蓝色披风，大眼睛。天真善良，拥有与图腾共鸣的心灵之光。激活智慧之心时失去大部分快乐记忆，但保留了红石知识和战斗本能。最终与父亲团聚，找回部分记忆。标志性物品：蓝色小披风和带着表哥温度的芝士零食。</p>
    </div>

    <div class="char-card">
      <h4>表哥（肌肉男） <span class="char-title">杰瑞的表哥·鼠国战士·泰菲的表叔</span></h4>
      <p>肌肉发达，体型壮硕。勇敢忠诚，保护欲极强。矿洞塌方中为保护杰瑞受伤，后来为救泰菲一拳打碎机械触手、沉入水底。重伤后被救回，成为泰菲心中永远的英雄。泰菲叫他"表叔"，杰瑞叫他"表哥"。</p>
    </div>
  </div>

  <div class="appendix-section">
    <h3>🐶 狗国（忠诚之魂）</h3>

    <div class="char-card">
      <h4>神犬阿乐 <span class="char-title">狗国国王</span></h4>
      <p>体型巨大，灰白色毛发如钢针竖立，眼神深邃平静。沉稳如磐石，不紧不慢但坚定有力。与猫无敌、鼠来宝并称"三位老国王"，在三族联军中稳定军心，最终为汤姆加冕三族之王。</p>
      <p class="char-quote">"我的腿脚是不快，但比某些只会摆架子的老猫强。"</p>
    </div>

    <div class="char-card">
      <h4>斯派克 <span class="char-title">狗国兵马大元帅·泰克之父</span></h4>
      <p>穿蒸汽朋克风机械外骨骼，犬牙尖锐。勇猛果敢，对儿子严厉但深爱。年轻时与猫国副将布奇是跨种族的战场兄弟。奉神犬阿乐之命率军出征，在海底获得忠诚之魂的认可。出席布奇葬礼，见证那段猫狗友谊的终结。</p>
      <p class="char-quote">"泰克，跟紧爸爸！"</p>
    </div>

    <div class="char-card">
      <h4>泰克 <span class="char-title">斯派克之子·狗国小战士</span></h4>
      <p>白色小战士（不是王子！因为父亲是元帅不是国王）。热血冲动，崇拜父亲，与泰菲是好友。第一部跟随父亲出征理解战争，第二部在冒险中学会独立思考，第三部成为新一代勇士。</p>
      <p class="char-quote">"爸，你能挡住铁翼将军的攻击吗？"</p>
    </div>
  </div>

  <div class="appendix-section">
    <h3>🦅 老鹰国（反派）</h3>

    <div class="char-card char-villain">
      <h4>鹰无邪 → 铁翼将军 <span class="char-title">老鹰国王子→深渊改造体</span></h4>
      <p>王子时期年轻英俊，翅膀比钢铁坚硬。远古战争中被猫族勇士击败，跳入深渊。深渊的黑暗力量将他改造——左翅被钢铁机械取代，右翅羽毛变暗红，双眼变成两盏冰冷的红灯。他不再是鹰无邪，而是铁翼将军，统帅蛇国大军，成为最终Boss。</p>
      <p class="char-quote">"逐我？等我从深渊回来，你们会后悔的！"</p>
    </div>
  </div>

  <div class="appendix-section">
    <h3>🏔️ 藏羚羊族（中立）</h3>

    <div class="char-card">
      <h4>白角 <span class="char-title">藏羚羊族族长</span></h4>
      <p>苍老，皱纹像干裂的河床，拄拐杖。智慧慈祥，知恩图报。爷爷曾被猫无敌所救，因此收留汤姆和泰克，指引他们找到力量之爪，赠送乳白色羚羊角作为武器。</p>
      <p class="char-quote">"猫无敌救过我爷爷的命！"</p>
    </div>

    <div class="char-card">
      <h4>小羚毛 <span class="char-title">年轻藏羚羊</span></h4>
      <p>活泼好动，跑得快如雪豹。热情开朗，好奇心强。带领汤姆和泰克上山寻找图腾，对"狗"这个概念感到陌生（藏羚羊族与外界隔绝）。最终依依送别。</p>
      <p class="char-quote">"白角爷爷说——等你们打完了仗，一定要回来喝羚羊奶茶！"</p>
    </div>
  </div>

  <div class="appendix-section">
    <h3>🌊 底族（海底狗族后裔）</h3>

    <div class="char-card">
      <h4>海长老 <span class="char-title">底族长老</span></h4>
      <p>拄珊瑚杖，眼眶泛红。虔诚地守护传统，守护忠诚之魂千年。见证斯派克通过试炼、激活禁地，赠送深海红石珍珠作为礼物。</p>
      <p class="char-quote">"忠诚之魂……时隔千年，终于回到了犬族后裔的手中。"</p>
    </div>

    <div class="char-card">
      <h4>珊瑚 <span class="char-title">底族战士</span></h4>
      <p>眼睛大如灯笼，活泼好奇，重感情。在斯派克激活禁地时欢呼，依依不舍地送别三族勇士。</p>
      <p class="char-quote">"你们……还会回来吗？"</p>
    </div>
  </div>

  <div class="appendix-section">
    <h3>🔗 跨种族关系</h3>
    <table class="relation-table">
      <tr><th>关系</th><th>说明</th></tr>
      <tr><td>布奇 ↔ 斯派克</td><td>年轻时是战场兄弟（猫与狗的跨种族友谊）</td></tr>
      <tr><td>泰克 ↔ 泰菲</td><td>好友（狗族小战士与鼠族小孩）</td></tr>
      <tr><td>猫无敌 → 白角</td><td>猫无敌曾救过白角爷爷的命</td></tr>
    </table>
  </div>

  <div class="appendix-section">
    <h3>👪 三代关系图</h3>
    <div class="generation-chart">
      <div class="gen-row">
        <span class="gen-label">第一代（长辈）</span>
        <span>猫无敌（猫国老国王）、神犬阿乐（狗国国王）、鼠来宝（鼠国国王）、白角（藏羚羊族长）、海长老（底族长老）</span>
      </div>
      <div class="gen-row">
        <span class="gen-label">第二代（同辈）</span>
        <span>汤姆（猫国大将军·猫无敌之孙）、杰瑞（鼠国军师）、斯派克（狗国元帅）、布奇（猫国副将）</span>
      </div>
      <div class="gen-row">
        <span class="gen-label">第三代（晚辈）</span>
        <span>泰克（狗国小战士·斯派克之子）、泰菲（鼠国心灵之光·鼠来宝之子）、小羚毛（藏羚羊·白角之后）</span>
      </div>
    </div>
  </div>

  <div class="appendix-section">
    <h3>⚙️ 三大图腾</h3>
    <table class="relation-table">
      <tr><th>图腾</th><th>种族</th><th>能力</th><th>藏匿地</th></tr>
      <tr><td>力量之爪</td><td>猫国</td><td>劈开山岳的力量</td><td>珠峰附近</td></tr>
      <tr><td>智慧之心</td><td>鼠国</td><td>看穿一切谜题</td><td>由泰菲激活</td></tr>
      <tr><td>忠诚之魂</td><td>狗国</td><td>刀枪不入的守护</td><td>海底禁地</td></tr>
    </table>
  </div>
</div>`;

// Build sidebar
const sidebarSections = `
  <div class="sidebar-section">
    <a href="#" class="chapter-link special-link" data-special="prologue">📜 引子：故事背景</a>
  </div>
` + books.map(book => `
  <div class="sidebar-section">
    <div class="sidebar-book-title">${book.shortTitle}：${book.title}</div>
    ${sidebarLinks[book.id].map((ch, i) =>
      `<a href="#" class="chapter-link" data-index="${allChapters.findIndex(c => c.bookId === book.id && c.num === ch.num) + 1}">
        ${ch.num}. ${escapeHtml(ch.shortTitle)}
      </a>`
    ).join('\n')}
  </div>
`).join('\n') + `
  <div class="sidebar-section">
    <a href="#" class="chapter-link special-link" data-special="appendix">📖 人物小传与关系表</a>
  </div>
`;

const html = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>猫鼠狗三国战记 · 全集</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }

:root {
  --deep-blue: #0a1628;
  --ocean-teal: #1a5276;
  --snow-white: #f0f4f8;
  --ice-blue: #d6eaf8;
  --gold: #f4d03f;
  --warm-orange: #e67e22;
  --book1-accent: #e94560;
  --book2-accent: #3498db;
  --book3-accent: #27ae60;
  --text-dark: #1a1a2e;
  --card-bg: #ffffff;
}

body {
  font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
  background: linear-gradient(135deg, #0a1628 0%, #1a5276 50%, #2c3e50 100%);
  color: var(--text-dark);
  min-height: 100vh;
}

/* ===== HEADER ===== */
.header {
  background: linear-gradient(135deg, #0d2137 0%, #1a5276 50%, #2c3e50 100%);
  padding: 50px 20px 30px;
  text-align: center;
  border-bottom: 4px solid var(--gold);
  position: relative;
  overflow: hidden;
}
.header::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='80' height='80' viewBox='0 0 80 80'%3E%3Cpolygon points='40,2 76,20 76,60 40,78 4,60 4,20' fill='none' stroke='rgba(255,255,255,0.03)' stroke-width='1'/%3E%3C/svg%3E") repeat;
}
.header h1 {
  font-size: 2.4em;
  color: var(--gold);
  text-shadow: 0 0 30px rgba(244,208,63,0.3);
  position: relative;
  z-index: 1;
  letter-spacing: 6px;
}
.header .subtitle {
  color: var(--ice-blue);
  font-size: 1em;
  margin-top: 8px;
  position: relative;
  z-index: 1;
  letter-spacing: 3px;
  opacity: 0.8;
}

/* ===== BOOK SELECTOR TABS ===== */
.book-tabs {
  display: flex;
  justify-content: center;
  gap: 0;
  margin-top: 20px;
  position: relative;
  z-index: 1;
}
.book-tab {
  padding: 12px 32px;
  border: none;
  cursor: pointer;
  font-size: 1em;
  font-family: inherit;
  letter-spacing: 2px;
  transition: all 0.3s;
  background: rgba(255,255,255,0.06);
  color: rgba(255,255,255,0.5);
  border-bottom: 3px solid transparent;
}
.book-tab:first-child { border-radius: 12px 0 0 12px; }
.book-tab:last-child { border-radius: 0 12px 12px 0; }
.book-tab:hover { color: rgba(255,255,255,0.8); }
.book-tab.active-b1 { color: white; background: rgba(233,69,96,0.2); border-bottom-color: var(--book1-accent); }
.book-tab.active-b2 { color: white; background: rgba(52,152,219,0.2); border-bottom-color: var(--book2-accent); }
.book-tab.active-b3 { color: white; background: rgba(39,174,96,0.2); border-bottom-color: var(--book3-accent); }

/* ===== LAYOUT ===== */
.container { display: flex; max-width: 1200px; margin: 0 auto; padding: 20px; gap: 20px; }

/* ===== SIDEBAR ===== */
.sidebar {
  width: 250px;
  flex-shrink: 0;
  position: sticky;
  top: 20px;
  height: fit-content;
  max-height: 85vh;
  overflow-y: auto;
  background: rgba(255,255,255,0.08);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 16px;
  border: 1px solid rgba(255,255,255,0.1);
}
.sidebar-section { margin-bottom: 16px; }
.sidebar-section:last-child { margin-bottom: 0; padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.1); }
.sidebar-book-title {
  color: var(--gold);
  font-size: 0.85em;
  font-weight: bold;
  margin-bottom: 8px;
  letter-spacing: 1px;
  padding-left: 8px;
}
.chapter-link {
  display: block;
  padding: 6px 12px;
  color: var(--ice-blue);
  text-decoration: none;
  font-size: 0.85em;
  border-radius: 6px;
  margin-bottom: 2px;
  transition: all 0.2s;
  border-left: 3px solid transparent;
}
.chapter-link:hover { background: rgba(255,255,255,0.1); color: white; }
.chapter-link.active-b1 { background: rgba(233,69,96,0.15); color: #ff6b81; border-left-color: var(--book1-accent); }
.chapter-link.active-b2 { background: rgba(52,152,219,0.15); color: #5dade2; border-left-color: var(--book2-accent); }
.chapter-link.active-b3 { background: rgba(39,174,96,0.15); color: #2ecc71; border-left-color: var(--book3-accent); }

/* ===== MAIN CONTENT ===== */
.main-content { flex: 1; min-width: 0; }

.chapter {
  display: none;
  background: var(--card-bg);
  border-radius: 20px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.3);
  line-height: 2;
  font-size: 1.05em;
  position: relative;
}
.chapter.visible { display: block; animation: fadeIn 0.4s ease; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

.chapter-bookmark {
  position: absolute;
  top: 20px;
  right: 20px;
  padding: 4px 14px;
  border-radius: 20px;
  font-size: 0.75em;
  letter-spacing: 2px;
  color: white;
  background: var(--ocean-teal);
}
.chapter[data-book="book1"] .chapter-bookmark { background: var(--book1-accent); }
.chapter[data-book="book2"] .chapter-bookmark { background: var(--book2-accent); }
.chapter[data-book="book3"] .chapter-bookmark { background: var(--book3-accent); }

.chapter h2 {
  font-size: 1.6em;
  color: var(--deep-blue);
  text-align: center;
  padding-bottom: 16px;
  margin-bottom: 20px;
  border-bottom: 3px solid var(--gold);
  letter-spacing: 3px;
}

.chapter p {
  margin-bottom: 10px;
  text-indent: 2em;
  color: #333;
  font-size: 1em;
}
.chapter p.dialogue {
  text-indent: 0;
  color: #1a1a2e;
  font-weight: 500;
}

/* ===== NAV BUTTONS ===== */
.nav-buttons {
  display: flex;
  justify-content: space-between;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}
.nav-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 10px;
  color: white;
  font-size: 1em;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}
.nav-btn.prev-b1, .nav-btn.next-b1 { background: linear-gradient(135deg, #c0392b, var(--book1-accent)); }
.nav-btn.prev-b2, .nav-btn.next-b2 { background: linear-gradient(135deg, #1a5276, var(--book2-accent)); }
.nav-btn.prev-b3, .nav-btn.next-b3 { background: linear-gradient(135deg, #1e8449, var(--book3-accent)); }
.nav-btn:hover { transform: translateY(-2px); box-shadow: 0 4px 15px rgba(0,0,0,0.3); }
.nav-btn:disabled { opacity: 0.3; cursor: not-allowed; transform: none; }

/* ===== RESPONSIVE ===== */
@media (max-width: 768px) {
  .container { flex-direction: column; }
  .sidebar { width: 100%; position: static; max-height: none; }
  .sidebar-section { margin-bottom: 12px; }
  .header h1 { font-size: 1.6em; letter-spacing: 3px; }
  .book-tab { padding: 10px 16px; font-size: 0.85em; }
  .chapter { padding: 20px; }
  .chapter h2 { font-size: 1.3em; }
}

/* ===== SCROLLBAR ===== */
.sidebar::-webkit-scrollbar { width: 4px; }
.sidebar::-webkit-scrollbar-thumb { background: var(--gold); border-radius: 4px; }

/* ===== SPECIAL SIDEBAR LINKS ===== */
.chapter-link.special-link {
  color: var(--gold);
  font-weight: bold;
  border-left: 3px solid var(--gold);
  margin-bottom: 4px;
}
.chapter-link.special-link:hover { background: rgba(244,208,63,0.15); }
.chapter-link.active-special {
  background: rgba(244,208,63,0.2);
  color: var(--gold);
  border-left-color: var(--gold);
}

/* ===== APPENDIX STYLES ===== */
.appendix-section {
  margin: 30px 0;
  padding: 20px;
  background: #fafbfc;
  border-radius: 12px;
  border-left: 4px solid var(--gold);
}
.appendix-section h3 {
  font-size: 1.3em;
  color: var(--deep-blue);
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 2px solid var(--ice-blue);
}
.char-card {
  background: white;
  border-radius: 10px;
  padding: 16px 20px;
  margin-bottom: 14px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  border: 1px solid #eee;
}
.char-card h4 {
  font-size: 1.1em;
  color: var(--deep-blue);
  margin-bottom: 8px;
}
.char-card .char-title {
  font-weight: normal;
  font-size: 0.85em;
  color: var(--ocean-teal);
  margin-left: 8px;
}
.char-card p {
  text-indent: 0 !important;
  font-size: 0.95em;
  color: #444;
  margin-bottom: 6px;
  line-height: 1.7;
}
.char-quote {
  font-style: italic;
  color: var(--ocean-teal) !important;
  border-left: 3px solid var(--gold);
  padding-left: 12px;
  margin-top: 8px !important;
}
.char-villain {
  border-left: 4px solid #c0392b;
  background: #fff5f5;
}
.relation-table {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
  font-size: 0.95em;
}
.relation-table th {
  background: var(--deep-blue);
  color: white;
  padding: 10px 14px;
  text-align: left;
}
.relation-table td {
  padding: 10px 14px;
  border-bottom: 1px solid #eee;
}
.relation-table tr:hover td { background: #f8f9fa; }
.generation-chart {
  font-size: 0.95em;
}
.gen-row {
  padding: 10px 0;
  border-bottom: 1px dashed #ddd;
}
.gen-row:last-child { border-bottom: none; }
.gen-label {
  display: inline-block;
  background: var(--deep-blue);
  color: white;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 0.85em;
  margin-right: 10px;
  min-width: 120px;
}
</style>
</head>
<body>

<div class="header">
  <h1>🐱 猫鼠狗三国战记 🐭🐶</h1>
  <div class="subtitle">三部曲合集 · 完整版</div>
  <div class="book-tabs">
    <button class="book-tab active-b1" onclick="filterBook('book1')">⚔️ 第一部：钢铁丛林·战火燃起</button>
    <button class="book-tab" onclick="filterBook('book2')">🗺️ 第二部：图腾寻宝·勇闯天涯</button>
    <button class="book-tab" onclick="filterBook('book3')">🏛️ 第三部：万兽圣殿·终极决战</button>
  </div>
</div>

<div class="container">
  <div class="sidebar" id="sidebar">
    ${sidebarSections}
  </div>
  <div class="main-content">
    ${prologueHtml}
    ${chapterContents}
    ${appendixHtml}
  </div>
</div>

<script>
(function() {
  const chapters = document.querySelectorAll('.chapter');
  const links = document.querySelectorAll('.chapter-link');
  const tabs = document.querySelectorAll('.book-tab');
  let currentBook = 'book1';
  let currentIndex = 0;

  const bookIndices = { book1: [], book2: [], book3: [] };
  chapters.forEach((ch, i) => {
    if (ch.dataset.book && bookIndices[ch.dataset.book]) {
      bookIndices[ch.dataset.book].push(i);
    }
  });

  function showChapter(index) {
    chapters.forEach(c => c.classList.remove('visible'));
    links.forEach(l => {
      l.className = l.classList.contains('special-link') ? 'chapter-link special-link' : 'chapter-link';
    });
    const ch = chapters[index];
    ch.classList.add('visible');
    currentIndex = index;
    currentBook = ch.dataset.book;

    links.forEach(l => {
      if (parseInt(l.dataset.index) === index) {
        const bookNum = currentBook.replace('book', 'b');
        l.classList.add('active-' + bookNum);
      }
    });

    tabs.forEach((tab, i) => {
      tab.className = 'book-tab';
      const bookMap = ['book1', 'book2', 'book3'];
      if (bookMap[i] === currentBook) {
        const bookNum = currentBook.replace('book', 'b');
        tab.classList.add('active-' + bookNum);
      }
    });

    document.querySelector('.main-content').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function showSpecial(id) {
    chapters.forEach(c => c.classList.remove('visible'));
    links.forEach(l => {
      l.className = l.classList.contains('special-link') ? 'chapter-link special-link' : 'chapter-link';
    });
    const el = document.getElementById(id);
    if (el) {
      el.classList.add('visible');
      links.forEach(l => {
        if (l.dataset.special === id) {
          l.classList.add('active-special');
        }
      });
      tabs.forEach(tab => { tab.className = 'book-tab'; });
      document.querySelector('.main-content').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  function filterBook(bookId) {
    const indices = bookIndices[bookId];
    if (indices && indices.length > 0) {
      showChapter(indices[0]);
    }
  }

  links.forEach(link => {
    link.addEventListener('click', e => {
      e.preventDefault();
      if (link.dataset.special) {
        showSpecial(link.dataset.special);
      } else {
        showChapter(parseInt(link.dataset.index));
      }
    });
  });

  chapters.forEach((ch, i) => {
    if (ch.id === 'prologue' || ch.id === 'appendix') return;
    const nav = document.createElement('div');
    nav.className = 'nav-buttons';
    const prevBtn = document.createElement('button');
    prevBtn.className = 'nav-btn prev-' + ch.dataset.book;
    prevBtn.textContent = '← 上一章';
    prevBtn.disabled = i === 0;
    prevBtn.addEventListener('click', () => {
      if (i > 0) showChapter(i - 1);
    });
    const nextBtn = document.createElement('button');
    nextBtn.className = 'nav-btn next-' + ch.dataset.book;
    nextBtn.textContent = '下一章 →';
    nextBtn.disabled = i === chapters.length - 1;
    nextBtn.addEventListener('click', () => {
      if (i < chapters.length - 1) showChapter(i + 1);
    });
    nav.appendChild(prevBtn);
    nav.appendChild(nextBtn);
    ch.appendChild(nav);
  });

  showSpecial('prologue');
})();
</script>
</body>
</html>`;

fs.writeFileSync(outputFile, html, 'utf-8');
console.log(`✅ Unified HTML written to: ${outputFile}`);
console.log(`   Size: ${(Buffer.byteLength(html) / 1024 / 1024).toFixed(1)} MB`);
