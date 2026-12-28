import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.dirname(here);
const modules = path.join(process.env.USERPROFILE, '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const {Marked} = await import(pathToFileURL(path.join(modules, 'marked/lib/marked.esm.js')));
const source = await fs.readFile(path.join(here, '学习笔记.md'), 'utf8');
const meta = JSON.parse(await fs.readFile(path.join(here, 'source.json'), 'utf8'));
const images = new Map();
for (const match of source.matchAll(/!\[[^\]]*\]\(([^)]+)\)/g)) {
  images.set(match[1], 'data:image/jpeg;base64,' + (await fs.readFile(path.join(here, match[1]))).toString('base64'));
}
const escape = text => text.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const toc = [];
const marked = new Marked({renderer: {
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
    return `<img src="${src}" alt="${escape(token.text)}" width="1656" height="1080" loading="lazy">`;
  },
  link(token) {
    const href = token.href.endsWith('.html') ? token.href.replace(/^\.\.\//, '') : token.href;
    return `<a href="${escape(href)}">${this.parser.parseInline(token.tokens)}</a>`;
  },
  table(token) {
    const cell = (item, tag) => `<${tag}>${this.parser.parseInline(item.tokens)}</${tag}>`;
    const head = `<thead><tr>${token.header.map(item => cell(item, 'th')).join('')}</tr></thead>`;
    const body = `<tbody>${token.rows.map(row => `<tr>${row.map(item => cell(item, 'td')).join('')}</tr>`).join('')}</tbody>`;
    return `<div class="table-wrap" tabindex="0" role="region" aria-label="对照表"><table>${head}${body}</table></div>\n`;
  }
}});
const article = marked.parse(source);
// Reuse the typography and navigation of the existing note series. Output stays standalone.
const previous = await fs.readFile(path.join(root, 'π0.5学习笔记.html'), 'utf8');
const style = previous.match(/<style>([\s\S]*?)<\/style>/)[1];
const html = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="可lip π*0.6 视频学习笔记：外卖骑手、奖励与价值、RECAP、优势条件策略、七阶段训练。含原视频截图、时间索引与自测。">
<title>π*0.6 学习笔记 · 强化学习进 VLA</title>
<style>${style}
sub,sup{font-size:.75em;line-height:0}main details summary{padding-top:8px;padding-bottom:8px}
</style></head><body><div class="layout">
<aside><div class="brand">π*0.6 · 学习笔记</div><p class="sequence">经验 → 价值 → 优势 → 策略</p>
<details class="toc" open><summary>目录 · ${toc.length} 节</summary><nav aria-label="笔记目录"><ol>${toc.map(item => `<li><a href="#${item.id}">${escape(item.title)}</a></li>`).join('')}</ol></nav></details>
<a class="source-link" href="${meta.source_url}">原视频 · 可lip · 24:07</a></aside>
<main>${article}<footer>可lip视频学习笔记 · ${meta.review_date}</footer></main></div>
<script>
const tocDisclosure = document.querySelector('.toc');
const compact = matchMedia('(max-width:1080px)');
const updateToc = () => tocDisclosure.open = !compact.matches;
compact.addEventListener('change', updateToc);
updateToc();
const links = [...document.querySelectorAll('nav a')];
const observer = new IntersectionObserver(entries => {
  for (const entry of entries) if (entry.isIntersecting) {
    for (const link of links) link.removeAttribute('aria-current');
    const link = links.find(item => item.hash === '#' + entry.target.id);
    if (link) link.setAttribute('aria-current', 'location');
  }
}, {rootMargin:'-5% 0px -75% 0px'});
document.querySelectorAll('h2[id]').forEach(heading => observer.observe(heading));
let printState = [];
addEventListener('beforeprint', () => {
  printState = [...document.querySelectorAll('main details')].map(item => [item, item.open]);
  printState.forEach(([item]) => item.open = true);
});
addEventListener('afterprint', () => printState.forEach(([item, open]) => item.open = open));
</script></body></html>`;
const output = path.join(root, 'π0.6学习笔记.html');
await fs.writeFile(output, html, 'utf8');
console.log(JSON.stringify({output, bytes: Buffer.byteLength(html), sections: toc.length, images: images.size}, null, 2));
