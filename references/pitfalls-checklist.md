# Pitfalls Checklist (Binance integrations)

Use this as a quick sanity check after you read the docs and before you ship code.

## Docs & scope

- [ ] Using the correct product docs (Spot vs Margin vs Futures vs Options, etc.)
- [ ] Using the correct environment (mainnet vs testnet) and base URL(s)
- [ ] Captured the exact doc URL(s) + retrieval date for each endpoint/stream

## Auth & signing

- [ ] Correct security type for the endpoint (NONE / API-KEY / SIGNED, or the doc-equivalent)
- [ ] Correct API key placement (header/query/etc. as documented)
- [ ] Correct key type and signing algorithm (HMAC vs RSA/Ed25519, if supported for your product)
- [ ] Canonical string rules match docs (query/body order, encoding, separators)
- [ ] Timestamp units and clock-skew handling match docs (server time offset if needed)

## Rate limits & retries

- [ ] Honoring documented weights/limits for each endpoint/stream
- [ ] Backoff/retry behavior follows docs; no blind retries on non-idempotent operations
- [ ] Idempotency fields used where available (e.g., client-generated IDs) before retrying

## Parsing & errors

- [ ] Response parsing matches the doc sample response and field types
- [ ] Error parsing matches the documented error model (fields, codes, messages)
- [ ] Helpful, structured errors returned to callers (no raw secrets in logs)

## Security hygiene

- [ ] Secrets are loaded from env/secret store and never committed
- [ ] Logs redact API keys/secrets/signatures and sensitive payloads
