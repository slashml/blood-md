const {chromium}=require('/tmp/browser/node_modules/playwright-core')
;(async()=>{
const b=await chromium.launch({channel:'chrome'})
const size={width:1280,height:800}
const ctx=await b.newContext({viewport:size,recordVideo:{dir:'capture',size}})
const p=await ctx.newPage()
await p.goto('http://127.0.0.1:8102/demo')
await p.waitForTimeout(1200)
await p.evaluate(()=>document.querySelector('.demo-card').scrollIntoView({behavior:'smooth',block:'center'}))
await p.waitForTimeout(1100)
console.log(await p.locator('button').allTextContents())
const add=p.locator('.demo-card').first().locator('button').last()
if(await add.count()){
 for(let i=0;i<3;i++){await add.click();await p.waitForTimeout(550)}
}
await p.waitForTimeout(1000)
await p.evaluate(()=>window.scrollTo({top:0,behavior:'smooth'}))
await p.waitForTimeout(1200)
await ctx.close()
await b.close()
})().catch(e=>{console.error(e);process.exit(1)})
