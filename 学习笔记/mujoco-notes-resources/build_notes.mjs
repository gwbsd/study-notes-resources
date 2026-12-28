import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.dirname(here);
const modules = path.join(process.env.USERPROFILE, '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const { Marked } = await import(pathToFileURL(path.join(modules, 'marked/lib/marked.esm.js')));
const source = await fs.readFile(path.join(here, '学习笔记.md'), 'utf8');
const reference = await fs.readFile(path.join(root, 'VLA入门学习笔记.html'), 'utf8');
const styles = reference.match(/<style>([\s\S]*?)<\/style>/)[1];
const images = new Map();
for (const match of source.matchAll(/!\[[^\]]*\]\(([^)]+)\)/g)) {
  images.set(match[1], 'data:image/jpeg;base64,' + (await fs.readFile(path.join(here, match[1]))).toString('base64'));
}
const toc = [];
const escape = text => text.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const marked = new Marked({ renderer: {
  heading(token) {
    const title = this.parser.parseInline(token.tokens);
    if (token.depth === 2) {
      const id = `section-${toc.length + 1}`;
      toc.push({id, title: token.text});
      return `<h2 id="${id}">${title}</h2>\n`;
    }
    return `<h${token.depth}>${title}</h${token.depth}>\n`;
  },
  image(token) {
    const src = images.get(token.href);
    if (!src) throw new Error(`Missing image: ${token.href}`);
    return `<img src="${src}" alt="${escape(token.text)}" width="978" height="578" loading="lazy">`;
  },
  table(token) {
    const cell = (item, tag) => `<${tag}>${this.parser.parseInline(item.tokens)}</${tag}>`;
    return `<div class="table-wrap" tabindex="0" role="region" aria-label="内容对照表"><table><thead><tr>${token.header.map(item => cell(item, 'th')).join('')}</tr></thead><tbody>${token.rows.map(row => `<tr>${row.map(item => cell(item, 'td')).join('')}</tr>`).join('')}</tbody></table></div>\n`;
  }
}});
const article = marked.parse(source);
const html = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="可lip具身智能仿真视频学习笔记：MuJoCo物理计算、LIBERO成功判定、π0.5抓碗实战与benchmark，配15张原视频画面和12道自测。">
<title>具身智能仿真 · MuJoCo 学习笔记</title>
<style>${styles}
aside{font-size:12px}nav li{margin:7px 0}.sequence{line-height:1.9}
main{max-width:1000px}h2{font-size:25px}h3{font-size:20px}
main>p,li,td,th,summary{overflow-wrap:anywhere}main>p:has(>img){margin-bottom:0}
main>h2:first-of-type+blockquote{background:#f2f8f7;border-color:var(--accent);font-size:18px}
img{aspect-ratio:978/578;object-fit:contain}pre code{line-height:1.8}
@media(max-width:600px){h2{font-size:22px}h3{font-size:19px}main>h2:first-of-type+blockquote{font-size:16px}}
</style></head><body><div class="layout">
<aside><div class="brand">具身智能仿真</div><p class="sequence">MuJoCo → LIBERO → π0.5<br>小球落地 → 抓碗 → 新 benchmark</p>
<details class="toc" open><summary>目录 · ${toc.length} 节</summary><nav aria-label="笔记目录"><ol>${toc.map(item => `<li><a href="#${item.id}">${escape(item.title)}</a></li>`).join('')}</ol></nav></details>
<a class="source-link" href="https://www.douyin.com/video/7690641480163101987">原视频 · 可lip · 30:47</a></aside>
<main>${article}<footer>可lip视频学习笔记 · 依据原视频画面与字幕抽样整理 · 2026-11-26</footer></main></div>
<script>
const tocDisclosure = document.querySelector('.toc');
const compact = matchMedia('(max-width:1080px)');
const updateToc = () => tocDisclosure.open = !compact.matches;
compact.addEventListener('change', updateToc);
updateToc();
const links = [...document.querySelectorAll('nav a')];
const observer = new IntersectionObserver(entries => {
  for (const entry of entries) {
    if (entry.isIntersecting) {
      links.forEach(link => link.removeAttribute('aria-current'));
      document.querySelector('nav a[href="#' + entry.target.id + '"]')?.setAttribute('aria-current', 'location');
    }
  }
}, {rootMargin:'-5% 0px -75% 0px', threshold:0});
document.querySelectorAll('h2[id]').forEach(heading => observer.observe(heading));
</script></body></html>`;
const output = path.join(root, 'MuJoCo具身智能仿真学习笔记.html');
await fs.writeFile(output, html, 'utf8');
console.log(JSON.stringify({output, sections:toc.length, images:images.size, bytes:Buffer.byteLength(html)}, null, 2));
