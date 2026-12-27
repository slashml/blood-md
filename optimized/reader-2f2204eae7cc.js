const $ = selector => document.querySelector(selector)
const menu = $('#menu'), side = $('#side'), modal = $('dialog'), input = $('input')
const indexURL = document.currentScript.dataset.index
const links = [...side.querySelectorAll('a[data-guide]')]
const legacy = links.find(a => '#' + a.dataset.guide === location.hash)
if (legacy) location.replace(legacy.href)

function toggle(open) {
  side.classList.toggle('open', open)
  menu.setAttribute('aria-expanded', String(open))
  menu.textContent = open ? '×' : '☰'
}
menu.onclick = () => toggle(!side.classList.contains('open'))

let search, loading
function results() {
  const box = $('#results'), query = input.value.trim().toLowerCase()
  box.replaceChildren()
  for (const a of links) {
    if ((a.textContent.toLowerCase() + ' ' + (search?.[a.dataset.guide] || '')).includes(query))
      box.append(a.cloneNode(true))
  }
  if (!box.children.length) box.textContent = loading ? 'Searching…' : search ? 'No pages found.' : 'Title search only.'
}
$('#search').onclick = () => {
  input.value = ''
  modal.showModal()
  input.focus()
  if (!search && !loading) {
    loading = fetch(indexURL).then(r => r.json()).then(data => { search = data })
      .catch(() => {}).finally(() => { loading = null; results() })
  }
  results()
}
$('dialog button').onclick = () => modal.close()
input.oninput = results
input.onkeydown = e => { if (e.key === 'Enter') $('#results a')?.click() }
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') toggle(false)
  if ((e.metaKey || e.ctrlKey) && e.key === 'k') { e.preventDefault(); $('#search').click() }
})

const requested = new Set([location.pathname])
let pending
document.addEventListener('pointerover', e => {
  const a = e.target.closest('a[data-guide]')
  if (!a || a.contains(e.relatedTarget) || e.pointerType !== 'mouse' || requested.has(a.pathname)) return
  const network = navigator.connection
  if (network?.saveData || /2g/.test(network?.effectiveType)) return
  clearTimeout(pending)
  pending = setTimeout(() => {
    if (!a.matches(':hover')) return
    requested.add(a.pathname)
    const hint = document.createElement('link')
    hint.rel = 'prefetch'
    hint.href = a.href
    document.head.append(hint)
  }, 120)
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
 button.append(document.querySelector('template').content.cloneNode(true))
 button.setAttribute('aria-label','Copy code')
 copy(button,cap.nextElementSibling.textContent.trimEnd())
 cap.append(button)
}
if ($('#clone')) copy($('#clone'),'git clone https://github.com/slashml/blood-web.git')
