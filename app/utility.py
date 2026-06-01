import os

import langchain
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_openai import AzureChatOpenAI

# Load environment variables from .env file before constructing API clients.
load_dotenv()

langchain.verbose = False
langchain.debug = False
langchain.llm_cache = False


class Helperclass:
    def openai_client(self) -> AzureChatOpenAI:
        return AzureChatOpenAI(
            azure_deployment=os.getenv("AZURE_DEPLOYMENT"),
            azure_endpoint=os.getenv("AZURE_ENDPOINT"),
            model=os.getenv("AZURE_MODEL"),
            api_version=os.getenv("AZURE_API_VERSION"),
            api_key=os.getenv("AZURE_API_KEY"),
            openai_api_type="azure",
            temperature=0.0,
        )

    def gemini_client(self) -> GoogleGenerativeAIEmbeddings:
        """Create a Gemini embedding client using the configured API key."""
        return GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=os.getenv("GEMINI_API_KEY"),
        )
