import express from 'express'
import Fastify from 'fastify'
import http from 'node:http'
import { page, render, valid, headers } from './shared.mjs'

const host = '127.0.0.1'
const app = express()
app.disable('x-powered-by')
app.disable('etag')
app.get('/', (_, res) => res.set(headers(false)).send(page))
app.get('/hello/:name', (req, res) => {
  if (!valid(req.params.name)) return res.sendStatus(400)
  res.set(headers(true)).send(render(req.params.name))
})
app.listen(8101, host)

const fast = Fastify()
fast.get('/', (_, reply) => reply.headers(headers(false)).send(page))
fast.get('/hello/:name', (req, reply) => {
  if (!valid(req.params.name)) return reply.code(400).send()
  return reply.headers(headers(true)).send(render(req.params.name))
})
await fast.listen({port: 8102, host})

http.createServer((req, res) => {
  if (req.url === '/') return res.writeHead(200, headers(false)).end(page)
  const name = req.url.slice(7)
  if (!req.url.startsWith('/hello/') || !valid(name)) return res.writeHead(400).end()
  res.writeHead(200, headers(true)).end(render(name))
}).listen(8103, host)
