from typing import Optional

class APIS:
    OLLAMA_API_KEY : Optional[str] = None
    OPENAI_API_KEY : Optional[str] = None
    GEMINI_API_KEY : Optional[str] = None
    GROK_API_KEY : Optional[str] = None
    DEEPSEEK_API_KEY : Optional[str] = None
    CLAUDE_API_KEY : Optional[str] = None
    KIMI_API_KEY : Optional[str] = None

def api_keys(api_key : str, provider : str) ->str:
    """Set the api key according to the provider, must put the api key according to the provider.
        Args:
            api_key : api key of the provider model
            provider : name of the provider,\n Example gemini/claude/deepseek"""
    if provider.lower() == "gemini":
        APIS.GEMINI_API_KEY = api_key
    
    if provider.lower() == "openai":
        APIS.OPENAI_API_KEY = api_key

    if provider.lower() == "deepseek":
        APIS.DEEPSEEK_API_KEY = api_key

    if provider.lower() == "claude":
        APIS.CLAUDE_API_KEY = api_key

    if provider.lower() == "kimi":
        APIS.KIMI_API_KEY = api_key

    if provider.lower() == "grok":
        APIS.GROK_API_KEY = api_key

    if provider.lower() == "ollama":
        APIS.OLLAMA_API_KEY = api_key

    else:
        raise ValueError(""" Please enter valid provider or api_key\n The provider are only 7 :\n OLLAMA_API_KEY,
                            OPENAI_API_KEY,
                            GEMINI_API_KEY,
                            GROK_API_KEY,
                            DEEPSEEK_API_KEY,
                            CLAUDE_API_KEY,
                            KIMI_API_KEY """)
