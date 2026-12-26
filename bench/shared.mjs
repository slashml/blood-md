import { readFileSync } from 'node:fs'
const parts = readFileSync('fixture.html', 'utf8').split('{{name}}')
export const render = name => parts.join(name)
export const valid = name => /^[A-Za-z0-9_-]{1,64}$/.test(name)
export const page = render('World')
export const headers = dynamic => ({
  'Content-Type': 'text/html; charset=utf-8',
  'X-Content-Type-Options': 'nosniff',
  'Cache-Control': dynamic ? 'no-store' : 'public, max-age=60'
})
