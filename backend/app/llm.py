import json
import os

PROMPT = """You are a professional resume reviewer. Review the resume below{jd_note}.
Return ONLY JSON with keys:
"summary" (2 sentences), "strengths" (list of 3 strings), "improvements" (list of 3 strings),
"rewrites" (list of up to 3 objects with "original" and "improved" bullet text; the improved
version must not invent facts, use placeholders like [X%] when a number is unknown).

RESUME:
{resume}
{jd}"""


def llm_feedback(resume: str, jd: str = "") -> dict | None:
    """Optional AI feedback. Returns None if no API key is set or the call fails."""
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=key)
        msg = client.messages.create(
            model=os.getenv("LLM_MODEL", "claude-sonnet-4-6"),
            max_tokens=1200,
            messages=[{
                "role": "user",
                "content": PROMPT.format(
                    resume=resume[:8000],
                    jd_note=" against the job description" if jd else "",
                    jd=f"\nJOB DESCRIPTION:\n{jd[:4000]}" if jd else "",
                ),
            }],
        )
        raw = msg.content[0].text.replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except Exception:
        return None
