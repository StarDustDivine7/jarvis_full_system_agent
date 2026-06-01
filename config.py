import os
from dotenv import load_dotenv

# config.py
# This file contains configuration settings for the application.
# It loads environment variables and defines constants used throughout the project.

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

BASE_URL = "https://openrouter.ai/api/v1"
MODEL_NAME = "openai/gpt-4o-mini"
