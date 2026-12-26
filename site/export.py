"""Export the public Blood HTML pages from the DocsAlot draft."""
from pathlib import Path
import re,sys,json
root=Path(sys.argv[1])
out=Path('public')
url='https://blood.docsalot.dev'
pages={'introduction':('Blood HTML','Serve HTML from memory.','Blood HTML loads a single file at startup and serves it from memory. This documentation site uses a dedicated Blood build with additional Markdown and discovery routes.\n\n[Quick start]('+url+'/getting-started.md) · [GitHub](https://github.com/slashml/blood-md)')}
for group in json.loads((root/'layout.json').read_text())['navigation']['languages'][0]['groups']:
 for slug in group['pages']:
  _,head,body=(root/(slug+'.mdx')).read_text().split('---',2)
  title,desc=re.findall(r'^\w+: "(.+)"',head,re.M)
  body=re.sub(r'</?CardGroup[^>]*>','',body)
  body=re.sub(r' *<Card title="([^"]+)" icon="[^"]+" href="([^"]+)">([^<]+)</Card>',r'- [\1](\2) — \3',body)
  body=re.sub(r'\]\(/([a-z-]+)\)',r']('+url+r'/\1.md)',body)
  pages[slug]=(title,desc,body.strip())
index='# Blood HTML\n\n> A single-file HTTP server written in Blood.\n\n## Documentation\n\n'
full=[]
for slug,(title,desc,body) in pages.items():
 text=f'# {title}\n\n{desc}\n\n{body}\n'
 (out/(slug+'.md')).write_text(text)
 full.append(text)
 index+=f'- [{title}]({url}/{slug}.md): {desc}\n'
(out/'llms.txt').write_text(index+f'\n## Optional\n\n- [Full documentation]({url}/llms-full.txt)\n- [Source](https://github.com/slashml/blood-md)\n')
(out/'llms-full.txt').write_text('\n---\n\n'.join(full))
(out/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {url}/sitemap.xml\n')
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{url}/{s}</loc></url>' for s in ['',*list(pages)[1:]])+'</urlset>\n')
