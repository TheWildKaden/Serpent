import { getVercelOidcToken } from '@vercel/oidc';
import { MODEL, SYSTEM, validateMessages, gatewayError, decodeCompletion } from '../../../lib/chat.mjs';
export const runtime = 'nodejs';
export const maxDuration = 60;
export async function POST(request) {
  const origin = request.headers.get('origin');
  if (origin && new URL(origin).host !== request.headers.get('host')) return Response.json({error:'Cross-origin requests are not allowed.'}, {status:403});
  let messages;
  try {
    const raw = await request.text();
    if (raw.length > 100000) return Response.json({error:'Request too large.'}, {status:413});
    messages = validateMessages(JSON.parse(raw));
  } catch (error) { return Response.json({error:error.message}, {status:400}); }
  let token;
  try { token = process.env.AI_GATEWAY_API_KEY || await getVercelOidcToken(); }
  catch { return Response.json({error:'AI Gateway is not configured. Enable Vercel OIDC or set AI_GATEWAY_API_KEY on the server.'}, {status:503}); }
  let upstream;
  try {
    upstream = await fetch('https://ai-gateway.vercel.sh/v1/chat/completions', {
      method:'POST', headers:{Authorization:`Bearer ${token}`,'Content-Type':'application/json'},
      body:JSON.stringify({model:MODEL,messages:[{role:'system',content:SYSTEM},...messages],max_tokens:2048,stream:true}),
      signal:AbortSignal.any([request.signal,AbortSignal.timeout(55000)])
    });
  } catch { return Response.json({error:'Connection to the model timed out. Please try again.'}, {status:504}); }
  if (!upstream.ok) {
    console.error('AI Gateway request failed', {status:upstream.status});
    return Response.json({error:gatewayError(upstream.status)}, {status:upstream.status});
  }
  const encoder = new TextEncoder();
  const iterator = decodeCompletion(upstream.body);
  const body = new ReadableStream({
    async pull(controller) {
      try {
        const {value,done} = await iterator.next();
        if (done) controller.close(); else controller.enqueue(encoder.encode(value));
      } catch { controller.error(new Error('Response interrupted. Please retry.')); }
    },
    async cancel() { await iterator.return(); }
  });
  return new Response(body, {headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
}
