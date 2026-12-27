const fs=require('fs')
process.chdir(__dirname)
const docs='../content/'
const sdk=process.env.DOCSALOT_MDX_BUILD
if (!sdk || !require('path').isAbsolute(sdk)) throw Error('Set DOCSALOT_MDX_BUILD to the absolute experimental renderer build directory')
const read=p=>fs.readFileSync(p,'utf8')
const config=require(docs+'layout.json')
const compile=require(sdk+'/getMdxSource.cjs').default
const {render}=require(sdk+'/render.cjs')
const github=config.topbarCtaButton.url
const icons={
 'introduction':'M3 4h7v7H3zM14 4h7v7h-7zM3 15h7v6H3zM14 15h7v6h-7z',
 'getting-started':'M13 2 4 14h7l-1 8 10-13h-8z',
 templates:'M7 6 1 12l6 6m10-12 6 6-6 6M14 3l-4 18',
 'self-hosting':'M2 4h20v6H2zM2 14h20v6H2zM6 7h1m-1 10h1',
 'http-reference':'M2 5h20v15H2zM6 9l3 3-3 3m6 0h5',
 benchmarks:'M3 3v18h18M8 16v-5m5 5V5m5 11V8',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0zm-2 5 6 6',
 copy:'M8 8h12v13H8zM4 16V3h11'
}
const icon=k=>`<svg aria-hidden="true" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[k]}"/></svg>`
async function build(){
 const groups=config.navigation.languages[0].groups.map(g=>({...g,pages:g.pages.filter(p=>p!=='introduction')}))
 const tabs=[{...config.topAnchor,url:'introduction'},...config.tabs]
 const nav=tabs.map(t=>`<a href="#${t.url}">${t.name}</a>`).join('')
 const link=(slug,title)=>`<a href="#${slug}">${icon(slug)}${title}</a>`
 let sidebar='',body=''
 const titles={}
 for(const [i,g] of groups.entries()){
  sidebar+='<h4>'+g.group+'</h4>'
  if(!i) sidebar+=link('introduction','Introduction')
  for(const slug of g.pages){
   const source=read(docs+slug+'.mdx').replace(/<\/?CardGroup[^>]*>/g,'').replace(/<Card title="([^"]+)" icon="[^"]+" href="([^"]+)">([^<]+)<\/Card>/g,'\n\n**[$1]($2)** — $3\n\n')
   const data=await compile(source,{pageMetadata:{}})
   const {title,description}=data.frontmatter
   const html=render(data).replaceAll('href="/','href="#').replace(/<figure><figcaption>Terminal<\/figcaption><pre([^>]*)>/g,(_,attr)=>'<figure><figcaption>'+(attr.includes('html')?'HTML':'Bash')+'</figcaption><pre'+attr+'>')
   sidebar+=link(slug,title)
   titles[slug]=title
   body+=`<section data-page="${slug}" data-tab="${tabs[i].url}" hidden><div class="crumb">${g.group}</div><h1>${title}</h1><p class="desc">${description}</p><article>${html}</article></section>`
  }
 }
 const font=fs.readFileSync('font/files/rethink-sans-latin-wght-normal.woff2').toString('base64')
 const mark=read('blood-light.svg').split('<text')[0].replace('width="792" height="144" viewBox="0 0 264 48"','width="30" height="30" viewBox="0 0 48 48"').replace('#C41236','#e4233f')+'</svg>'
 fs.writeFileSync('../public/index.html',`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Blood Web</title><link rel="alternate" type="text/plain" href="/llms.txt"><meta name="description" content="Serve a documentation folder with HTML, Markdown, static assets and llms.txt from one Blood Web executable.">
<!--${read('font/LICENSE')}-->
<style>footer{flex-wrap:wrap;gap:12px}@font-face{font-family:Rethink;src:url(data:font/woff2;base64,${font}) format('woff2');font-weight:400 800;font-display:optional}
${read('theme.css')}</style><body>
<header><div class="top"><a class="brand" href="#introduction">${mark}Blood Web</a><button id="search" aria-label="Search documentation">${icon('search')}<span>Search Blood Web docs...</span><kbd>⌘ K</kbd></button><a class="pill" href="${github}">GitHub ↗</a></div>
<nav class="tabs"><button id="menu" aria-label="Menu" aria-expanded="false" aria-controls="side">☰</button>${nav}<a class="issues" href="${github}/issues">Issues ↗</a></nav></header>
<div class="grid"><nav id="side">${sidebar}</nav><main>
<section data-page="introduction" data-tab="introduction">
<div class="hero"><div><h1>Serve your docs<br><em>from one folder</em></h1>
<p>Give readers HTML and agents Markdown at the same URL. Bring your built site, including styles, scripts, images and llms.txt.</p>
<div class="actions"><a class="pill" href="#getting-started">Quickstart</a><button id="clone">${icon('copy')}Copy git clone</button></div></div>
<div><div class="frame"><figure><figcaption>Bash</figcaption><pre><code><span class="comment"># From your cloned repository</span>
<span class="cmd">sh</span> install.sh
~/.local/bin/blood-web serve examples/site

<span class="comment"># In a second terminal</span>
<span class="cmd">curl</span> http://127.0.0.1:8080/shortcuts.md</code></pre></figure></div>
<small><a href="#getting-started">Linux and Apple Silicon builds</a> · <a href="#self-hosting">Deploy with DocsAlot</a></small></div></div>
<p class="demo"><a href="https://github.com/slashml/blood-web/releases/download/v0.2.0/Blood-Web-Comparison.mp4">Watch the 55-second demo (MP4, 17 MB)</a> · <a href="#benchmarks">See benchmark results</a></p>
<p>This site runs the same <code>blood-web serve</code> command. <a href="${github}/tree/main/docs#run-the-blood-server">Run these guides locally</a> or read the <a href="/llms.txt">Markdown index</a>.</p>
${require('./cards.cjs')(groups,titles)}</section>
${body}<footer><a id="md" href="/introduction.md">Markdown</a><a href="/llms.txt">llms.txt</a><a class="credit" href="https://docsalot.dev/">Powered by <b>DocsAlot</b></a><a href="${github}">GitHub ↗</a></footer></main></div>
<dialog><div><input aria-label="Search docs" placeholder="Search docs…" type="search"><button aria-label="Close search">Esc</button></div><div id="results"></div></dialog>
<script>${read('reader.js')}</script></body></html>`)
}
build().catch(e=>{console.error(e);process.exitCode=1})
