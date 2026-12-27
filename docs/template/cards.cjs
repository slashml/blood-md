const panels={
 'getting-started':['Install Blood Web and serve your first docs folder.',
 '<span class="window"><span class="toolbar">● ● ● <b>● Live</b></span><span class="lines"><i></i><i></i><i></i></span></span>'],
 templates:['Insert a name into your HTML on each request.',
 '<span class="snippet"><span>Hello, <b>{{name}}</b></span><span>↓</span><span>Hello, <b>Ada</b></span></span>'],
 'self-hosting':['Start with DocsAlot Cloud or bring your own host.',
 '<span class="network"><span>›_</span><i></i><span class="rack"><i></i><i></i></span></span>'],
 'http-reference':['Explore clean URLs, Markdown, gzip and cache headers.',
 '<span class="http"><span><b>GET</b> / <b>200 OK</b></span><span>Cache-Control: public</span><span>max-age=<b>60</b></span></span>'],
 benchmarks:['Compare static files, HTML and template throughput.',
 '<span class="plot"><i></i><i></i><i></i><i></i><i></i></span>']
}
module.exports=function cards(groups,titles){
 return [groups[0].pages,groups.slice(1).flatMap(g=>g.pages)].map((pages,i)=>
 `<div class="explore"><h2>${i?'Reference and performance':'Get started'}</h2><div class="features">${pages.map(slug=>{
 const [copy,panel]=panels[slug]
 return `<a href="#${slug}"><span class="art" aria-hidden="true">${panel}</span><strong>${titles[slug]} <span>→</span></strong>${copy}</a>`
 }).join('')}</div></div>`).join('')
}
