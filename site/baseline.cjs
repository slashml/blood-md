// Comparison server, limited to the three benchmark URLs.
const http = require('node:http')
const fs = require('node:fs')
const files = new Map(['index.html','getting-started.md','llms.txt'].map((name,i) => {
  const body = fs.readFileSync('public/'+name)
  return [i ? '/'+name : '/', [body, {
    'Content-Type': ['text/html','text/markdown','text/plain'][i]+'; charset=utf-8',
    'Content-Length': body.length,
    'Cache-Control': 'public, max-age=60', 'Vary':'Accept',
    'X-Content-Type-Options':'nosniff', 'X-Served-By':'Node'
  }]]
}))
http.createServer((req,res)=>{
  const file = files.get(req.url)
  if (!file) return res.writeHead(404).end()
  res.writeHead(200,file[1]).end(file[0])
}).listen(8097,'127.0.0.1')
