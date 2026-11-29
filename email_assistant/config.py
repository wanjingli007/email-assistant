from dotenv import load_dotenv

load_dotenv()


# LLM models
TRIAGE_MODEL = "openai:gpt-4o-mini"
RESPONSE_MODEL = "openai:gpt-4o"
OPTIMIZER_MODEL = "openai:gpt-4o"
EMBEDDING_MODEL = "openai:text-embedding-3-small"


# User profile
profile = {
    "name": "Jasmine",
    "full_name": "Jasmine Li",
    "user_profile_background": (
        "A master's student in computer and data science."
    ),
}