import anthropic
from app.config import settings

print("Key starts with:", settings.anthropic_api_key[:10])
client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
r = client.messages.create(
    model=settings.llm_model,
    max_tokens=50,
    messages=[{"role": "user", "content": "Say hello in 3 words"}],
)
print(r.content[0].text)
