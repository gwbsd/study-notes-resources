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
const imageFiles = [...source.matchAll(/!\[[^\]]*\]\(([^)]+)\)/g)].map(match => match[1]);
const images = new Map();
for (const name of imageFiles) {
  images.set(name, 'data:image/jpeg;base64,' + (await fs.readFile(path.join(here, name))).toString('base64'));
}
const toc = [];
const escape = text => text.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const marked = new Marked({renderer: {
  heading(token) {
    const title = this.parser.parseInline(token.tokens);
    if (token.depth === 2) {
      const id = `section-${toc.length + 1}`;
      toc.push({id, title:token.text});
      return `<h2 id="${id}">${title}</h2>\n`;
    }
    return `<h${token.depth}>${title}</h${token.depth}>\n`;
  },
  image(token) {
    const src = images.get(token.href);
    if (!src) throw new Error(`Missing image: ${token.href}`);
    return `<img src="${src}" alt="${escape(token.text)}" width="1720" height="1080" loading="lazy">`;
  },
  link(token) {
    const href = token.href.startsWith('../') ? token.href.slice(3) : token.href;
    return `<a href="${escape(href)}">${this.parser.parseInline(token.tokens)}</a>`;
  },
  table(token) {
    const cell = (item, tag) => `<${tag}>${this.parser.parseInline(item.tokens)}</${tag}>`;
    const head = `<thead><tr>${token.header.map(item=>cell(item,'th')).join('')}</tr></thead>`;
    const body = `<tbody>${token.rows.map(row=>`<tr>${row.map(item=>cell(item,'td')).join('')}</tr>`).join('')}</tbody>`;
    return `<div class="table-wrap" tabindex="0" role="region" aria-label="内容对照表"><table>${head}${body}</table></div>\n`;
  }
}});
const article = marked.parse(source);
const html = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="可lip《一口气看懂VLA》90分钟合集学习笔记：RT-2、OpenVLA、π0、π0.5、π*0.6、π0.7，原视频画面、版本对照、记忆线索与自测。">
<title>一口气看懂 VLA · 90 分钟回忆笔记</title>
<style>${styles}
aside{font-size:12px}nav li{margin:7px 0}.sequence{line-height:1.9}
main{max-width:1000px}h2{font-size:25px}h3{font-size:20px}
main>p,li,td,th,summary{overflow-wrap:anywhere}main>p:has(>img){margin-bottom:0}
main>h2:first-of-type+blockquote{background:#f2f8f7;border-color:var(--accent);font-size:18px}
@media(max-width:600px){h2{font-size:22px}h3{font-size:19px}main>h2:first-of-type+blockquote{font-size:16px}}
</style></head><body><div class="layout">
<aside><div class="brand">VLA · 合集笔记</div><p class="sequence">RT-2 → OpenVLA → π0<br>π0.5 → π*0.6 → π0.7</p>
<details class="toc" open><summary>目录 · ${toc.length} 节</summary><nav aria-label="笔记目录"><ol>${toc.map(item=>`<li><a href="#${item.id}">${escape(item.title)}</a></li>`).join('')}</ol></nav></details>
<a class="source-link" href="https://www.douyin.com/video/7689847370904882472">原视频 · 可lip · 90:00</a></aside>
<main>${article}<footer>可lip视频学习笔记 · 依据原视频整理 · 2026-11-25</footer></main></div>
<script>
const tocDisclosure = document.querySelector('.toc');
const compact = matchMedia('(max-width:1080px)');
const updateToc = () => tocDisclosure.open = !compact.matches;
compact.addEventListener('change', updateToc);
updateToc();
const links = [...document.querySelectorAll('nav a')];
const observer = new IntersectionObserver(entries => {
  for (const entry of entries) if (entry.isIntersecting) {
    links.forEach(link => link.removeAttribute('aria-current'));
    links.find(link => link.hash === '#' + entry.target.id)?.setAttribute('aria-current','location');
  }
}, {rootMargin:'-5% 0px -75% 0px'});
document.querySelectorAll('h2[id]').forEach(heading=>observer.observe(heading));
let printState = [];
addEventListener('beforeprint', () => {
  printState = [...document.querySelectorAll('main details')].map(item=>[item,item.open]);
  printState.forEach(([item])=>item.open=true);
});
addEventListener('afterprint', () => printState.forEach(([item,open])=>item.open=open));
</script></body></html>`;
const output = path.join(root, '一口气看懂VLA学习笔记.html');
await fs.writeFile(output, html, 'utf8');
console.log(JSON.stringify({output, bytes:Buffer.byteLength(html), sections:toc.length, images:images.size, characters:source.length}, null, 2));
