# Endpoint Contract Template (Binance Dev Docs)

Fill this out *before* writing code for an endpoint/stream. Keep it short but unambiguous.

## Doc

- Product: (Spot / Margin / Futures / Options / Wallet / etc.)
- Doc URL: (exact URL to the endpoint/stream section)
- Retrieved: (YYYY-MM-DD)

## Endpoint / Stream

- Type: REST / WebSocket
- Base URL: (from docs)
- Method: (GET / POST / etc.)
- Path / Stream name: (exact)
- Security type: (use doc terminology)
- Weight / limits: (weight + any special limits, as documented)

## Parameters

| name | in | type | required | default | constraints | description |
|---|---|---|---|---|---|---|
| | | | | | | |

## Response (REST) / Message schema (WebSocket)

- Success status / event type:
- Sample fields to parse:
- Notes on optional fields / versioning:

## Errors

| http | error code | message | meaning | retry? |
|---|---|---|---|---|
| | | | | |

## Implementation decisions

- Time sync needed? (yes/no + why)
- Retry strategy: (what is safe to retry and why)
- Idempotency key: (if applicable; doc field name)
