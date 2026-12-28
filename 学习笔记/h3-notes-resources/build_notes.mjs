import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const modules = path.join(process.env.USERPROFILE, '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const {Marked} = await import(pathToFileURL(path.join(modules, 'marked/lib/marked.esm.js')));
const source = await fs.readFile(path.join(here, '学习笔记.md'), 'utf8');
const images = new Map();
for (const match of source.matchAll(/!\[[^\]]*\]\(([^)]+)\)/g)) {
  images.set(match[1], 'data:image/jpeg;base64,' + (await fs.readFile(path.join(here, match[1]))).toString('base64'));
}
const toc = [];
const escape = text => text.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const marked = new Marked({renderer: {
  heading(token) {
    const text = this.parser.parseInline(token.tokens);
    if (token.depth === 2) {
      const id = `section-${toc.length + 1}`;
      toc.push({id, title: token.text});
      return `<h2 id="${id}">${text}</h2>\n`;
    }
    return `<h${token.depth}>${text}</h${token.depth}>\n`;
  },
  image(token) {
    if (!images.has(token.href)) throw new Error(`Missing image: ${token.href}`);
    return `<img src="${images.get(token.href)}" alt="${escape(token.text)}" width="1280" height="720" loading="lazy">`;
  },
  table(token) {
    const cell = (item, tag) => `<${tag}>${this.parser.parseInline(item.tokens)}</${tag}>`;
    return `<div class="table-wrap" tabindex="0"><table><thead><tr>${token.header.map(item => cell(item, 'th')).join('')}</tr></thead><tbody>${token.rows.map(row => `<tr>${row.map(item => cell(item, 'td')).join('')}</tr>`).join('')}</tbody></table></div>`;
  }
}});
const article = marked.parse(source);
const html = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="可lip《一个视频看懂视频生成：以H3为例》学习笔记，含原视频截图、时间索引、关键公式及复习问答。">
<title>H3 视频生成学习笔记</title><style>
:root{color-scheme:light;--ink:#252b2c;--muted:#637174;--line:#dce5e5;--accent:#136b64;--blue:#245da4}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:22px}body{margin:0;background:#fff;color:var(--ink);font:17px/1.9 "Microsoft YaHei","PingFang SC",sans-serif;letter-spacing:0}
a{color:var(--accent);text-underline-offset:4px}a:focus-visible,summary:focus-visible,.table-wrap:focus-visible{outline:2px solid var(--blue);outline-offset:4px}
.layout{max-width:1460px;margin:auto;display:grid;grid-template-columns:238px minmax(0,1fr);gap:58px;padding:38px 40px 90px}main{min-width:0;max-width:1030px}
aside{position:sticky;top:28px;align-self:start;max-height:calc(100vh - 56px);overflow:auto;font-size:13px;line-height:1.75;border-top:3px solid var(--accent);padding-top:17px}.brand{font-size:20px;font-weight:700}.sequence{color:var(--muted);font-size:12px;margin:7px 0 22px}.toc>summary{display:none}nav ol{list-style:none;margin:0;padding:0}nav li{padding:0;margin:10px 0}nav a{display:block;color:var(--muted);text-decoration:none}nav a:hover,nav a[aria-current="location"]{color:var(--accent)}.source-link{display:block;border-top:1px solid var(--line);padding-top:15px;margin-top:20px}
h1{font-size:36px;line-height:1.45;margin:0 0 14px}h1+p{font-size:19px;color:#355753}h1+p+p{font-size:13px;color:var(--muted)}h2{font-size:26px;line-height:1.6;margin:64px 0 22px;padding-top:23px;border-top:1px solid var(--line)}main>h2:first-of-type{margin-top:32px}h3{font-size:21px;line-height:1.65;margin:32px 0 14px}p{margin:16px 0}li{padding-left:3px;margin:9px 0}ul,ol{padding-left:26px}strong{font-weight:700}
blockquote{border-left:3px solid #b66543;background:#faf8f5;color:#4a5755;font-size:16px;margin:26px 0;padding:1px 20px}img{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:4px;margin-top:26px}p:has(>em:only-child){font-size:13px;line-height:1.75;color:var(--muted);margin-top:9px}em{font-style:normal}
.table-wrap{overflow-x:auto;margin:24px 0}table{width:100%;border-collapse:collapse;min-width:580px;font-size:15px;line-height:1.8}th{text-align:left;background:#edf5f3;color:#295b54}td,th{vertical-align:top;padding:12px 14px;border-bottom:1px solid var(--line)}td:first-child{font-weight:550;min-width:100px}
pre{background:#f2f5f8;border-left:3px solid #829bb6;padding:18px 22px;font-size:14px;line-height:1.9;overflow-x:auto}code{font-family:Consolas,"Microsoft YaHei",monospace;font-size:.92em;overflow-wrap:anywhere}pre code{font-size:inherit;white-space:pre-wrap;overflow-wrap:anywhere}.formula{padding:16px 22px;border-left:3px solid #829bb6;background:#f2f5f8;font-family:Cambria,"Microsoft YaHei",serif;font-size:19px;line-height:2;overflow-wrap:anywhere}.formula small{display:block;font:14px/1.9 "Microsoft YaHei",sans-serif;color:var(--muted)}
main details{border-bottom:1px solid var(--line);padding:15px 0;font-size:16px}summary{font-weight:600;cursor:pointer;color:#294f54;padding:4px 0;line-height:1.7}main details p{padding-left:20px;color:#465759;margin:12px 0 4px}footer{border-top:1px solid var(--line);margin-top:45px;padding-top:18px;font-size:12px;color:var(--muted)}
@media(max-width:1080px){.layout{display:block;max-width:940px;padding:28px 30px 64px}aside{position:static;max-height:none;margin-bottom:30px}.toc>summary{display:list-item;font-size:14px}nav ol{display:grid;grid-template-columns:1fr 1fr;gap:2px 20px}nav li{margin:4px 0}.sequence{margin-bottom:12px}.source-link{margin-top:12px;padding-top:12px}h1{font-size:32px}}
@media(max-width:600px){body{font-size:16px}.layout{padding:22px 18px 54px}h1{font-size:28px}h1+p{font-size:17px}h2{font-size:23px;margin-top:46px}h3{font-size:20px}nav ol{display:block}nav{margin-top:10px}blockquote{font-size:15px;padding-left:14px}table{font-size:14px}td,th{padding:11px 12px}pre{font-size:12px;padding:15px 14px}.formula{font-size:17px;padding:15px 14px}main details{font-size:15px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{aside{display:none}.layout{display:block;padding:0;max-width:none}main{max-width:none}body{font-size:10.5pt;line-height:1.7}h1{font-size:24pt}h2{font-size:17pt;margin-top:28px;break-after:avoid}h3{font-size:13pt;break-after:avoid}img{max-height:16cm;object-fit:contain}p:has(img),tr,details{break-inside:avoid}.table-wrap{overflow:visible}table{min-width:0;font-size:9pt}td,th{padding:7px 8px}pre{font-size:9pt}.formula{font-size:12pt}a{color:inherit;text-decoration:none}footer{display:none}}
</style></head><body><div class="layout"><aside><div class="brand">H3 · 视频生成</div><p class="sequence">Flow Matching / 信息流<br>AdaLN / RoPE</p><details class="toc" open><summary>目录 · ${toc.length} 节</summary><nav aria-label="笔记目录"><ol>${toc.map(item=>`<li><a href="#${item.id}">${escape(item.title)}</a></li>`).join('')}</ol></nav></details><a class="source-link" href="https://www.douyin.com/video/7687158894170246435" target="_blank" rel="noopener">原视频 · 可lip · 42:24</a></aside><main>${article}<footer>根据原视频讲解页与字幕整理 · 2026-11-25</footer></main></div>
<script>
const toc=document.querySelector('.toc');
const compact=matchMedia('(max-width:1080px)');
const update=()=>toc.open=!compact.matches;
compact.addEventListener('change',update);update();
const links=[...document.querySelectorAll('nav a')];
const observer=new IntersectionObserver(entries=>{for(const entry of entries)if(entry.isIntersecting){for(const link of links)link.removeAttribute('aria-current');const active=links.find(link=>link.hash==='#'+entry.target.id);active?.setAttribute('aria-current','location');}},{rootMargin:'-5% 0px -75% 0px'});
document.querySelectorAll('h2[id]').forEach(heading=>observer.observe(heading));
let printState=[];
addEventListener('beforeprint',()=>{printState=[...document.querySelectorAll('main details')].map(item=>[item,item.open]);printState.forEach(([item])=>item.open=true);});
addEventListener('afterprint',()=>printState.forEach(([item,open])=>item.open=open));
</script></body></html>`;
const output=path.join(path.dirname(here),'H3视频生成学习笔记.html');
await fs.writeFile(output,html,'utf8');
console.log(JSON.stringify({output,sections:toc.length,images:images.size,bytes:Buffer.byteLength(html)},null,2));
