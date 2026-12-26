import { render, valid, headers } from '../../../shared.mjs'
export const dynamic = 'force-dynamic'
export async function GET(request, context) {
  const { name } = await context.params
  if (!valid(name)) return new Response(null, { status: 400 })
  return new Response(render(name), { headers: headers(true) })
}
