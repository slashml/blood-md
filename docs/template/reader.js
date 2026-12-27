const $=s=>document.querySelector(s)
const pages=[...document.querySelectorAll('[data-page]')]
const side=$('#side'), menu=$('#menu'), modal=$('dialog'), input=$('input')
function toggle(open){
 side.classList.toggle('open',open)
 menu.setAttribute('aria-expanded',String(open))
 menu.textContent=open?'×':'☰'
}
menu.onclick=()=>toggle(!side.classList.contains('open'))
function route(){
 const page=pages.find(p=>'#'+p.dataset.page===(location.hash||'#'+location.pathname.slice(1).replace(/\.html$/, '')))||pages[0]
 for(const p of pages)p.hidden=p!==page
 $('#md').href='/'+page.dataset.page+'.md'
 for(const a of document.querySelectorAll('nav a')){
  const slug=side.contains(a)?page.dataset.page:page.dataset.tab
  if(a.hash==='#'+slug)a.setAttribute('aria-current','page')
  else a.removeAttribute('aria-current')
 }
 document.title=(page===pages[0]?'Introduction':page.querySelector('h1').textContent)+' · Blood Web'
 toggle(false)
 scrollTo(0,0)
}
document.addEventListener('click',e=>{
 const a=e.target.closest('a[href^="#"]')
 if(a){modal.close();toggle(false);if(a.hash===location.hash)scrollTo(0,0)}
})
addEventListener('hashchange',route);route()
function results(){
 const box=$('#results')
 box.replaceChildren()
 for(const a of side.querySelectorAll('a')){
  const page=pages.find(p=>'#'+p.dataset.page===a.hash)
  if((a.textContent+' '+page.textContent).toLowerCase().includes(input.value.trim().toLowerCase()))box.append(a.cloneNode(true))
 }
 if(!box.children.length)box.textContent='No pages found.'
}
$('#search').onclick=()=>{input.value='';results();modal.showModal();input.focus()}
$('dialog button').onclick=()=>modal.close()
input.oninput=results
input.onkeydown=e=>{if(e.key==='Enter')$('#results a')?.click()}
document.addEventListener('keydown',e=>{
 if(e.key==='Escape')toggle(false)
 if((e.metaKey||e.ctrlKey)&&e.key==='k'){e.preventDefault();$('#search').click()}
})
function copy(button,text){
 const original=button.innerHTML
 button.onclick=async()=>{
  try{await navigator.clipboard.writeText(text);button.textContent='Copied'}
  catch{window.prompt('Copy this text',text)}
  setTimeout(()=>button.innerHTML=original,1500)
 }
}
for(const cap of document.querySelectorAll('figcaption')){
 const button=document.createElement('button')
 button.append($('#clone svg').cloneNode(true))
 button.setAttribute('aria-label','Copy code')
 copy(button,cap.nextElementSibling.textContent.trimEnd())
 cap.append(button)
}
copy($('#clone'),'git clone https://github.com/slashml/blood-web.git')
