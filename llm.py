from config import PROVIDER, MODEL, ANTHROPIC_API_KEY, OPENAI_API_KEY

def get_llm(temperature=0.7):
    if PROVIDER == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=MODEL, api_key=ANTHROPIC_API_KEY, temperature=temperature)
    elif PROVIDER == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=MODEL, api_key=OPENAI_API_KEY, temperature=temperature)
    else:
        raise ValueError(f"Unknown provider: {PROVIDER}")
