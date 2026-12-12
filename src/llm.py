"""import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()"""

"""import os
from pathlib import Path
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_PATH, override=True)

def get_llm():
    return init_chat_model(
        os.environ["LLM_MODEL"],
        model_provider=os.environ["LLM_PROVIDER"],
        temperature=0,
    )"""
    
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_PATH, override=True)


def get_llm():
    return init_chat_model(
        os.environ["MODEL_NAME"],
        model_provider=os.environ["LLM_PROVIDER"],
        temperature=0,
    )
    
    
def message_text(message) -> str:
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(
        part.get("text", "") if isinstance(part, dict) else str(part)
        for part in content
    )