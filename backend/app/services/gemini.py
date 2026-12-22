from google import genai
from app.config import settings

client =  genai.Client(api_key=settings.gemini_api_key)
SYSTEM_INSTRUCTION = (
    "You are a concise, patient computer science tutor. "
    "Explain concepts clearly and include short code examples when helpful."
)

def generate_reply( 
    message: str,
    previous_interaction_id: str | None = None,
) -> tuple[str, str]:
    kwargs = {
        "model": settings.gemini_model,
        "input": message,
        "system_instruction": SYSTEM_INSTRUCTION,
    }
    if previous_interaction_id:
        kwargs['previous_interaction_id'] = previous_interaction_id

    interaction = client.interactions.create(**kwargs)
    reply_text = interaction.output_text or ""
    return reply_text, interaction.id