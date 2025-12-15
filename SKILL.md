---
name: binance-dev-docs
description: Doc-first workflow for implementing Binance REST/WebSocket integrations strictly according to the official Binance Developers documentation (developers.binance.com). Use when building clients for Spot/Margin/Futures/Options/etc., including endpoint selection, auth/signing, timestamps, rate limits/weights, error handling, and testnet vs mainnet configuration.
---

# Binance Dev Docs (Doc-first)

## Hard rules (anti-hallucination)

1. Treat the official docs as the source of truth: open the exact page/section for every endpoint or stream you implement.
2. If `developers.binance.com` is not reachable from this environment, ask the user to paste the relevant doc section(s) or provide an offline copy; do not guess parameters, weights, security types, or response fields.
3. When correctness depends on details (security type, required params, signing rules, rate limits, error codes), cite the doc URL(s) you used in the final answer.
4. Confirm region and host (binance.com vs binance.us vs other regional domains) before coding anything.

## Workflow

1. Identify the product surface
   - Determine Spot / Margin / Futures (USD-M or COIN-M) / Options / Wallet / etc.
   - Determine REST vs WebSocket and mainnet vs testnet.
   - Confirm the correct host for the chosen region/product.
   - Base URLs (quick map - verify per doc page)
     - Spot REST: `https://api.binance.com` 
     - Margin/Wallet/Simple Earn  REST: `https://sapi.binance.com` 
     - USD-M Futures REST: `https://fapi.binance.com`
     - COIN-M Futures REST: `https://dapi.binance.com`
     - Options REST: `https://eapi.binance.com`
2. Gather requirements
   - Choose language/runtime, HTTP/WebSocket client, sync/async model, logging requirements.
   - Confirm which endpoints/streams must be implemented and what "done" means (example usage, tests, CLI, library API).
3. Build an endpoint contract (before coding)
   - Method + path + base URL (from docs)
   - Security type (use the exact doc terminology)
   - Rate-limit weight and any relevant headers
   - Parameters: name, location (query/body/path/header), type, required, defaults, constraints, examples
   - Response schema and sample response fields (from docs)
   - Errors: HTTP status + Binance error model (from docs)
   - Use `references/endpoint-contract-template.md` as the default format.
4. Implement with guardrails
   - Config: keep API key/secret out of source; read from env vars or secret manager.
   - Request encoding: follow the doc's rules for encoding, ordering, and where params live (query vs body).
   - Authentication: verify the required auth mechanism for the selected product and key type (HMAC vs RSA/Ed25519, where supported per region/product).
   - Signing (if required): implement the doc-defined canonical string and signature placement; use `scripts/binance_hmac_sign.py` to validate HMAC signatures.
   - Time sync: call server time endpoints and apply drift; set `recvWindow` explicitly and honor per-product limits from the specific doc page.
   - ListenKey lifecycle (WebSocket user data): create before subscribing; keepalive cadence and expiry/TTL must follow the specific product doc; on reconnect, refresh listenKey and resubscribe as documented.
   - Retries: only retry idempotent requests; for non-idempotent operations (e.g., order placement), use doc-provided idempotency fields (client IDs) before retrying.
   - Rate limiting: honor per-endpoint weights; read rate-limit headers as documented (e.g., `X-MBX-USED-WEIGHT-*` for some products); respect IP vs UID buckets; handle 429/418 lockouts per docs and surface headers to callers.
   - Error handling: parse error payloads as defined in docs and return typed/structured errors.
5. Validate
   - Add at least one "known-answer" signature test (string -> signature) using `scripts/binance_hmac_sign.py`.
   - Add a minimal smoke example (prefer testnet or read-only endpoints where possible).
   - Cross-check response parsing against the doc's sample response.
6. Deliver clearly
   - Start with doc links and the endpoint contract summary.
   - Provide code + a short "How to use" section.
   - List assumptions and any unverified items (for example, when the doc page could not be accessed).

## Output template (recommended)

Use this structure when replying:

- **Doc links**: (URLs + section titles)
- **Contract summary**: (table copied from the contract)
- **Code**: (implementation)
- **How to run/test**: (commands + env vars)
- **Notes/assumptions**: (anything not verified)

## Bundled resources

- `scripts/fetch_doc_url.py`: best-effort fetch + text extraction for a specific doc URL (fallback when browser tooling is unavailable)
- `scripts/binance_hmac_sign.py`: compute HMAC-SHA256 signatures for a given query string (debug + tests)
- `references/endpoint-contract-template.md`: template for writing an endpoint contract before coding
- `references/pitfalls-checklist.md`: quick checklist for common Binance integration mistakes
