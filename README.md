# fd-shilun

> **Part of the [Lex line (寻数·识律)](https://www.finddatatech.cloud/products/lex)** — Law made understandable — for practitioners and the public alike.
>
> [English](README.md) · [简体中文](README.zh-CN.md)

Shilun (实论) is a standalone product-line facade repo: three web entrances (the `/` landing page, the `/workbench` workbench, and the `/admin` admin console) plus a FastAPI server (the personal layer: user-owned storage for stance cards, the tension ledger, and thought rings).

Built from `openspec/changes/shilun-serious-writing` (task 6.1, skeleton). The stack follows the fd fleet recipe: React 19 + Vite + TS + Tailwind v4 + i18next bilingual; Python FastAPI server; deployed on cheap `fd-prod` + TCR + ArgoCD.

The reference-frame retrieval engine lives in the separate repo `fd-zhesi-reference` (an MCP service); this repo does not host that implementation — following the fd-lex / fd-legal-search-mcp split precedent.

## Skeleton-stage scope

- All three web entrances are real, renderable placeholder pages (task 6.2 lands the three closed-loop UIs).
- The server exposes `/healthz` and `/api/version`; personal-layer API mounts land with task 3.x.
- Privacy stance: the personal layer records a user's beliefs and lives only in this repo's own storage, never in the shared substrate (spec: "personal layer is privately owned").

## Local development

web: `cd web && npm install && npm run dev`
server: `cd server && pip install -e ".[dev]" && pytest && uvicorn fd__api.main:app --port 8010`

## Layout

```
web/      three-entrance front end (/ landing, /workbench, /admin), React 19 + Vite + TS
server/   FastAPI personal-layer service: own storage for stance cards / tension ledger / thought rings
openspec/ this repo's spec root (capabilities and changes governed in place)
```

## Relationship to sibling repos

Reference-frame retrieval (the ontology MCP service) lives in `fd-zhesi-reference`; this repo does not host it.
This split follows `fd-lex` and `fd-legal-search-mcp`: the facade and the retrieval engine are separate repos,
released independently, and the facade reaches the retrieval surface over an HTTP contract — it never imports the other's code.

## Current status

Skeleton stage: all three entrances are real, renderable placeholder pages; `/healthz` and `/api/version` are live.
Personal-layer API mounts (stance cards / tension ledger / thought rings) land with task 3.x. In production it runs on
cheap `fd-prod`, images ship through TCR, and the deploy manifest lives in `fd-infra-deploy` (not in this repo).