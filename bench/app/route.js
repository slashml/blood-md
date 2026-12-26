import { page, headers } from '../shared.mjs'
export const dynamic = 'force-static'
export function GET() {
  return new Response(page, { headers: headers(false) })
}
