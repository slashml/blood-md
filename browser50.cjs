const {chromium}=require('/tmp/browser/node_modules/playwright-core'),fs=require('fs')
;(async()=>{
const browser=await chromium.launch({channel:'chrome',args:['--no-sandbox']})
const samples=[], pages=[]
for(let i=0;i<5;i++){
 const ctx=await browser.newContext({viewport:{width:1280,height:800}})
 for(const port of (i%2?[8102,8101]:[8101,8102])){
 const p=await ctx.newPage()
 await p.addInitScript(()=>new PerformanceObserver(list=>window.lcp=list.getEntries().at(-1).startTime).observe({type:'largest-contentful-paint',buffered:true}))
 const cdp=await ctx.newCDPSession(p)
 await cdp.send('Network.enable')
 await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:60,downloadThroughput:1250000,uploadThroughput:625000})
 pages.push({i,p,port})
 }}
for(const phase of ['cold','repeat']){
 for(const {p,i,port} of pages){
 await p.bringToFront()
 await p.goto('http://127.0.0.1:'+port+'/demo')
 await p.waitForTimeout(500)
 if(i===0)await p.screenshot({path:'capture/'+phase+port+'.png'})
 await p.evaluate(()=>window.scrollTo(0,document.body.scrollHeight))
 await p.waitForTimeout(400)
 const data=await p.evaluate(()=>({ttfb:performance.getEntriesByType('navigation')[0].responseStart,lcp:window.lcp,assets:performance.getEntriesByType('resource').filter(r=>r.name.includes('/assets/')).map(r=>[new URL(r.name).pathname,r.transferSize,r.encodedBodySize])}))
 samples.push({phase,i,port,...data})
 console.log(JSON.stringify(samples.at(-1)))
 fs.writeFileSync('capture/browser.json',JSON.stringify(samples))
 await p.goto('about:blank')
 }
 if(phase==='cold')await new Promise(r=>setTimeout(r,70000))
}
await browser.close()
})().catch(e=>{console.error(e);process.exit(1)})
