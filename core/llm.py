# core/llm.py
import os
from typing import List, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# choose a good default reasoning model for summaries/RCA
MODEL = "gpt-4.1-mini"

def summarize_events(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Take a few recent events from a cluster and return a compact JSON summary.
    Keep it tiny: this is a smoke test that our LLM calls work.
    """
    # create a short, bounded context
    samples = []
    for e in events[:5]:
        samples.append(f"[{e.get('timestamp')}] {e.get('app')} {e.get('level')}: {e.get('message')}")

    system = "You are a senior SRE. Return concise JSON only."
    user = (
        "Summarize the failure pattern in 2 lines and list 2-3 likely causes. "
        "Return JSON: {\"summary\":\"...\",\"likely_causes\":[\"...\",\"...\"]}\n\n"
        "Sample logs:\n" + "\n".join(samples)
    )

    resp = _client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},  # enforce valid JSON
    )
    return resp.choices[0].message.content  # JSON string
