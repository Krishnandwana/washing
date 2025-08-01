import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SLACK_BOT_TOKEN = os.environ.get("SLACK_BOT_TOKEN")
    SLACK_APP_TOKEN = os.environ.get("SLACK_APP_TOKEN")
    SLACK_SIGNING_SECRET = os.environ.get("SLACK_SIGNING_SECRET")
    
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
    
    MANTIS_API_TOKEN = os.environ.get("MANTISHUB_API_TOKEN")
    MANTIS_PROJECT_ID = os.environ.get("MANTISHUB_PROJECT_ID")
    MANTIS_API_BASE_URL = os.environ.get("MANTISHUB_BASE_URL", "https://mantishub.io") + "/api/rest"