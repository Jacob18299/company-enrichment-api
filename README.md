# Company & Topic Enrichment API

Send this service a company name or topic, and it gives you back a short,
structured brief about it — a summary, the industry, a few key facts, and a
one-line pitch.

It does this in two steps: first it looks the topic up on **Wikipedia** to get
real facts, then it uses a **local AI model** to turn those facts into a clean
brief. Everything runs on your own machine — the AI part is free and private,
with no accounts or API keys.

## Why this project is interesting

Most projects either *use* an API or *are* an API. This one does both:

- It **uses** an external API (Wikipedia's free public API) to fetch real
  information.
- It **is** an API itself — other programs can send it requests and get
  structured answers back.

There's no web page here. The service *is* the product, which is exactly how
real companies ship features that other software plugs into.

## The best part: an interactive docs page for free

This is built with **FastAPI**, a popular Python tool for making APIs. One of
its nicest features: it automatically creates a live documentation page from
the code. Once the service is running, open \`http://127.0.0.1:8000/docs\` and
you'll see every endpoint laid out, with a "Try it out" button to test them
right in the browser — no extra work required.

## How it works

\`\`\`
your request  ──►  this API (main.py)
                        │
                        ├─►  Wikipedia API   (sources.py)   — get the facts
                        │
                        └─►  local AI / Ollama (enrich.py)  — write the brief
                        │
                   structured brief  ◄────────────────────────────────────────
\`\`\`

The files:

- \`main.py\` — the API: defines the two endpoints (\`/health\` and \`/enrich\`).
- \`sources.py\` — calls Wikipedia to fetch the facts.
- \`enrich.py\` — sends those facts to the local AI and gets back a brief.
- \`models.py\` — describes the exact shape of requests and responses (this is
  what powers the validation and the docs page).

## Getting started

**You'll need** [Ollama](https://ollama.com) installed, with the AI model
downloaded once:

\`\`\`bash
ollama pull llama3:8b
\`\`\`

Then install the project's requirements:

\`\`\`bash
pip3 install -r requirements.txt
\`\`\`

## How to use it

1. Make sure Ollama is running.
2. Start the API:
   \`\`\`bash
   uvicorn main:app --reload
   \`\`\`
3. Open \`http://127.0.0.1:8000/docs\` in your browser.
4. Click on **POST /enrich**, then **Try it out**, type a company or topic
   (e.g. \`Anthropic\`) into the \`query\` box, and click **Execute**. You'll see
   the structured brief come back below.

## The endpoints

- \`GET /health\` — returns \`{"status": "ok"}\` so you can check the service is
  running.
- \`POST /enrich\` — send \`{"query": "..."}\`, get back a brief.

## Good to know

- A brief takes a few seconds, since the AI runs on your own machine — that's
  the trade-off for keeping it free and private.
- Easy things to add next: a second source besides Wikipedia, an API key so
  only approved callers can use it, or caching so repeated lookups are instant.
- The brief is written by an AI model, which can occasionally add details
  that weren't in the Wikipedia source or state things with more confidence
  than the source supports (a limitation known as "hallucination"). Treat the
  brief as a fast first draft, not a verified fact sheet — the `source_url` is
  included so any claim can be checked. Smaller models do this a little more
  often; a larger model (a one-line change) reduces it.

## License

MIT
