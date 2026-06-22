"""
main.py - the API itself.

This is the "building an API" half of the project. It defines a web service
that other programs can call. Unlike projects 1 and 2, there's no web page
here - the product IS the API.

Run it with:
    uvicorn main:app --reload

Then open http://127.0.0.1:8000/docs in your browser. FastAPI automatically
builds an interactive documentation page there from the code below, where you
can try the API out live.
"""

from __future__ import annotations

from fastapi import FastAPI

from models import Brief, EnrichRequest, EnrichResponse
import enrich
import sources


# The title / description / version below all appear on the auto-generated
# docs page, giving it a polished, professional look for free.
app = FastAPI(
    title="Company & Topic Enrichment API",
    description=(
        "Send a company name or topic. The API looks it up on Wikipedia, "
        "then uses a local AI model to return a clean, structured brief. "
        "Runs entirely on your own machine via Ollama - no cloud, no API keys."
    ),
    version="1.0.0",
)


@app.get("/health")
def health() -> dict:
    """A simple check that the service is up. Common in real-world APIs."""
    return {"status": "ok"}


@app.post("/enrich", response_model=EnrichResponse)
def enrich_endpoint(request: EnrichRequest) -> EnrichResponse:
    """Look up a company or topic and return an AI-generated brief.

    Steps:
    1. Fetch factual text from Wikipedia (an external API).
    2. Ask the local model to turn it into a structured brief.
    3. Return it as JSON.
    """
    # Step 1 - consume the external API.
    source_data = sources.fetch_summary(request.query)

    if source_data is None:
        # Nothing found - respond gracefully instead of erroring out.
        return EnrichResponse(
            query=request.query,
            found=False,
            message=(
                f"Couldn't find a reliable source for '{request.query}'. "
                "Try a more specific or well-known name."
            ),
        )

    # Step 2 - run the facts through the local AI.
    brief_data = enrich.build_brief(request.query, source_data["extract"])

    # Step 3 - return a clean, structured response.
    return EnrichResponse(
        query=request.query,
        found=True,
        source="Wikipedia",
        source_url=source_data["url"],
        brief=Brief(**brief_data),
    )
