# Serpent web chat

Next.js chat UI with a server-side streaming route through Vercel AI Gateway. It uses the catalog ID `google/gemma-4-26b-a4b-it` with Serpent instructions. The local Ollama E2B weights remain a separate runtime: Vercel hosts the app and Gateway routes inference to model providers.

## Local development

Use Node.js 22+:

```sh
npm ci
npm test
npm run dev
```

Set `AI_GATEWAY_API_KEY` in an uncommitted `.env.local`, or link a Vercel project and use its local OIDC setup. Never place credentials in `NEXT_PUBLIC_` variables. Without credentials, chat returns an actionable setup error rather than a simulated answer.

## Vercel deployment

Import `TheWildKaden/Serpent` into the **KDev** team, set **Root Directory** to `web`, choose **Next.js**, and enable project OIDC. Use Vercel Authentication for all deployments while this is a personal app; otherwise add application authentication and durable rate limiting before opening it to public traffic. Gateway must have available credits/account verification. Inference consumes the team's Gateway credits.

Deploy the `main` branch. After it is ready, sign in to the protected production URL and send a message to verify a real model response. Check Gateway logs to verify usage and model routing. Deployment is not considered verified until that succeeds.

The API accepts at most 40 messages, 12,000 characters per message and 48,000 characters total, and caps model output at 2,048 tokens. These limits bound a single request, not aggregate billing. Credentials stay on the server. Each request gets a current OIDC token. No conversation database is created; reloading clears the UI, but messages are transmitted to Vercel and the inference provider.

Web chat does not run commands, browse the web, or connect to the local Python MCP server. Those remain local coding-client capabilities. This is not an Ollama-compatible hosted API for Codex/OpenCode/Claude Code.

## Verification

`npm test` covers input/role validation, fragmented UTF-8 streaming, upstream stream errors and billing error messaging. `npm run build` compiles the production application. Live inference needs deployment access and Gateway credentials/credits.
