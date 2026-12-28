import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.dirname(here);
const modules = path.join(process.env.USERPROFILE, '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const { Marked } = await import(pathToFileURL(path.join(modules, 'marked/lib/marked.esm.js')));
const source = await fs.readFile(path.join(here, '学习笔记.md'), 'utf8');
const images = new Map();
for (const match of source.matchAll(/!\[[^\]]*\]\(([^)]+)\)/g)) {
  images.set(match[1], 'data:image/jpeg;base64,' + (await fs.readFile(path.join(here, match[1]))).toString('base64'));
}
const toc = [];
const escape = text => text.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const marked = new Marked({renderer:{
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
    return `<img src="${src}" alt="${escape(token.text)}" width="1656" height="1080" loading="lazy">`;
  },
  link(token) {
    const href = token.href.replace('../VLA入门学习笔记.html', 'VLA入门学习笔记.html');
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
const html = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="可lip π0.5 视频学习笔记：FAST、Hi Robot、五类数据、分层推理、两阶段训练与实验回顾。含原视频画面与十道自测题。">
<title>π0.5 学习笔记 · 机器人怎么进没见过的家干活</title>
<style>
:root{color-scheme:light;--ink:#20292a;--muted:#617174;--line:#dce5e5;--accent:#136b64;--blue:#245da4}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:26px}body{margin:0;background:#fff;color:var(--ink);font:17px/1.9 "Microsoft YaHei","PingFang SC",sans-serif;letter-spacing:0}
a{color:var(--accent);text-underline-offset:4px}a:focus-visible,summary:focus-visible,.table-wrap:focus-visible{outline:2px solid var(--blue);outline-offset:5px}
.layout{max-width:1460px;margin:auto;display:grid;grid-template-columns:250px minmax(0,1fr);gap:56px;padding:38px 40px 96px}
aside{position:sticky;top:30px;align-self:start;max-height:calc(100vh - 60px);overflow:auto;font-size:13px;line-height:1.7;border-top:3px solid var(--accent);padding-top:18px}
.brand{font-size:20px;font-weight:700}.sequence{color:var(--muted);margin:5px 0 20px;font-size:12px}.toc{border:0;padding:0;font-size:13px}.toc>summary{display:none}.toc[open]{padding-bottom:0}nav ol{list-style:none;margin:0;padding:0}nav li{margin:10px 0}nav a{text-decoration:none;color:var(--muted);display:block;padding:3px 0}nav a:hover,nav a[aria-current="location"]{color:var(--accent)}.source-link{display:block;border-top:1px solid var(--line);margin-top:18px;padding-top:14px}
main{min-width:0;max-width:1050px}h1{font-size:36px;line-height:1.4;margin:0 0 16px;font-weight:750}h2{font-size:26px;line-height:1.55;margin:66px 0 22px;padding-top:24px;border-top:1px solid var(--line)}h3{font-size:21px;line-height:1.6;margin:32px 0 14px}p{margin:16px 0}h1+p{font-size:19px;color:#345351}h1+p+p{font-size:13px;color:var(--muted)}main>h2:first-of-type{margin-top:35px}strong{font-weight:700}
ul,ol{padding-left:26px}li{margin:9px 0;padding-left:3px}blockquote{border-left:3px solid #c26947;margin:24px 0;padding:1px 20px;background:#faf8f6;color:#465552;font-size:16px}
img{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:4px;margin:28px 0 0}p:has(>em:only-child){font-size:13px;line-height:1.75;color:var(--muted);margin-top:9px}em{font-style:normal}
.table-wrap{overflow-x:auto;margin:24px 0;border-bottom:1px solid var(--line)}table{border-collapse:collapse;width:100%;min-width:560px;line-height:1.75;font-size:15px}th{text-align:left;background:#edf5f3;color:#295b54;font-weight:700}td,th{padding:12px 14px;vertical-align:top;border-bottom:1px solid var(--line)}tr:last-child td{border-bottom:0}td:first-child{font-weight:550}td:first-child,th:first-child{min-width:110px}
pre{background:#f3f6f8;border-left:3px solid #7b98b7;margin:25px 0;padding:20px 22px;overflow-x:auto;font-size:14px;line-height:1.85;tab-size:2}code{font-family:Consolas,"Microsoft YaHei",monospace;font-size:.9em;overflow-wrap:anywhere}pre code{font-size:inherit;white-space:pre-wrap;overflow-wrap:anywhere}
main details{border-bottom:1px solid var(--line);padding:15px 0;font-size:16px}summary{cursor:pointer;font-weight:600;color:#244e54;line-height:1.7;padding:4px 0}main details p{margin:12px 0 3px;padding-left:20px;color:#465759}main details[open]{padding-bottom:20px}footer{border-top:1px solid var(--line);padding-top:20px;margin-top:40px;color:var(--muted);font-size:12px}
@media(max-width:1080px){.layout{display:block;max-width:930px;padding:28px 30px 64px}aside{position:static;max-height:none;margin-bottom:36px}.toc>summary{display:list-item;font-size:14px}nav ol{display:grid;grid-template-columns:1fr 1fr;gap:2px 22px}nav li{margin:2px 0}.source-link{margin-top:10px;padding-top:10px}.sequence{margin-bottom:10px}h1{font-size:32px}}
@media(max-width:600px){body{font-size:16px;line-height:1.9}.layout{padding:22px 18px 54px}aside{margin-bottom:30px}.brand{font-size:19px}nav{margin-top:12px}nav ol{display:block}nav li{margin:4px 0}h1{font-size:28px}h1+p{font-size:17px}h2{font-size:23px;margin-top:48px}h3{font-size:20px}table{font-size:14px}th,td{padding:11px 12px}pre{font-size:12px;padding:16px 14px}blockquote{font-size:15px;padding:1px 14px}img{margin-top:22px}main details{font-size:15px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{aside{display:none}.layout{display:block;max-width:none;padding:0}main{max-width:none}body{font-size:10.5pt;line-height:1.7}h1{font-size:24pt}h2{font-size:17pt;margin-top:28px;break-after:avoid}h3{font-size:13pt;break-after:avoid}a{color:inherit;text-decoration:none}p:has(img){break-inside:avoid}img{max-height:17cm;object-fit:contain}pre{white-space:pre-wrap;font-size:9pt}.table-wrap{overflow:visible}table{min-width:0;font-size:9pt}td,th{padding:7px 9px}tr,details{break-inside:avoid}blockquote{background:none}footer{display:none}}
</style></head><body><div class="layout">
<aside><div class="brand">π0.5 · 学习笔记</div><p class="sequence">FAST → Hi Robot → π0.5</p><details class="toc" open><summary>目录 · ${toc.length} 节</summary><nav aria-label="笔记目录"><ol>${toc.map(item=>`<li><a href="#${item.id}">${escape(item.title)}</a></li>`).join('')}</ol></nav></details><a class="source-link" href="https://www.douyin.com/video/7683831263609867546">原视频 · 可lip · 22:06</a></aside>
<main>${article}<footer>可lip视频学习笔记 · 2026-11-25</footer></main></div>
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
document.querySelectorAll('h2[id]').forEach(heading=>observer.observe(heading));
let printState = [];
addEventListener('beforeprint',()=>{
  printState=[...document.querySelectorAll('main details')].map(item=>[item,item.open]);
  printState.forEach(([item])=>item.open=true);
});
addEventListener('afterprint',()=>printState.forEach(([item,open])=>item.open=open));
</script></body></html>`;
const output = path.join(root, 'π0.5学习笔记.html');
await fs.writeFile(output, html, 'utf8');
console.log(JSON.stringify({output, bytes:Buffer.byteLength(html), sections:toc.length, images:images.size}, null, 2));
