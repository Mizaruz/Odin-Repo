import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    TINDER_TOKEN: str = os.getenv("TINDER_TOKEN", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    MAX_SWIPES: int = int(os.getenv("MAX_SWIPES", "50"))
    DEFAULT_LIKE_RATE: float = float(os.getenv("DEFAULT_LIKE_RATE", "0.7"))
    AI_SWIPE_ANALYSIS: bool = os.getenv("AI_SWIPE_ANALYSIS", "true").lower() == "true"

    YOUR_NAME: str = os.getenv("YOUR_NAME", "")
    YOUR_BIO: str = os.getenv("YOUR_BIO", "")
    CHAT_STYLE: str = os.getenv("CHAT_STYLE", "witty")
    TARGET_AUDIENCE: str = os.getenv("TARGET_AUDIENCE", "")

    TINDER_BASE_URL: str = "https://api.gotinder.com"
    CLAUDE_MODEL: str = "claude-opus-4-6"

    def validate(self) -> None:
        if not self.TINDER_TOKEN:
            raise ValueError("TINDER_TOKEN is required. See .env.example for setup instructions.")
        if not self.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is required.")


config = Config()
