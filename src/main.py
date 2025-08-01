import logging
from slack_bot import SlackBot
from llm_handler import LLMHandler
from mantis_handler import MantisHandler  
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def validate_config():
    """Validate that all required configuration is present"""
    required_configs = [
        ("SLACK_BOT_TOKEN", Config.SLACK_BOT_TOKEN),
        ("SLACK_APP_TOKEN", Config.SLACK_APP_TOKEN),
        ("SLACK_SIGNING_SECRET", Config.SLACK_SIGNING_SECRET),
        ("OPENAI_API_KEY", Config.OPENAI_API_KEY),
        ("MANTIS_API_TOKEN", Config.MANTIS_API_TOKEN),
        ("MANTIS_PROJECT_ID", Config.MANTIS_PROJECT_ID),
    ]
    
    missing_configs = []
    for config_name, config_value in required_configs:
        if not config_value:
            missing_configs.append(config_name)
    
    if missing_configs:
        raise ValueError(f"Missing required configuration: {', '.join(missing_configs)}")
    
    logger.info("Configuration validated successfully")

def main():
    try:
        validate_config()
        
        logger.info("Initializing LLM handler...")
        llm_handler = LLMHandler()
        
        logger.info("Initializing Mantis handler...")
        mantis_handler = MantisHandler()
        
        logger.info("Initializing Slack bot...")
        slack_bot = SlackBot(llm_handler, mantis_handler)
        
        logger.info("Starting Slack bot...")
        slack_bot.start()
        
    except Exception as e:
        logger.error(f"Failed to start bot: {str(e)}")
        raise

if __name__ == "__main__":
    main()
