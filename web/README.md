# Study Hub web app

The React + TypeScript front end of Study Hub, built with Vite and deployed to Cloudflare Workers as static assets
(`wrangler.jsonc`). It talks to the backend only through the gateway.

```bash
npm install
npm run dev      # http://localhost:5173, against the gateway at http://localhost:8000
npm run lint     # oxlint
npm run build    # type-check (strict) and build to dist/
```

Settings are read at build time (see `.env.example`): `VITE_GATEWAY_URL` (the gateway; defaults to
`http://localhost:8000`) and `VITE_INTERVIEWPAL_URL` (InterviewPal; defaults to the local or the published app).

Where things are: `src/pages` (one file per route), `src/components`, `src/api` (one module per backend service),
`src/lib` (small pure helpers), `src/index.css` (all styles, with the colour themes as tokens at the top). The whole
project, including the backend, is described in the repository's main `README.md` and `docs/`.
