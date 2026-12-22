from app.ai import get_ai_provider
from app.config.settings import settings


print("\n========== AI PROVIDER TEST ==========")

print(f"Configured provider: {settings.ai_provider}")

provider = get_ai_provider()

print(
    f"Provider loaded: {provider.__class__.__name__}"
)

print("AI provider configuration successful!")

print("======================================")