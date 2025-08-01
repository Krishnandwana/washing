from config import Config
import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

class LLMHandler:
    def __init__(self):
        self.api_key = Config.OPENAI_API_KEY
        self.client = OpenAI(api_key=self.api_key)
        logger.info("LLM Handler initialized with OpenAI")
        
    def process_query(self, query, conversation_history=None):
        try:
            messages = [
                {
                    "role": "system",
                    "content": """You are a helpful washing machine support assistant. Your role is to:
1. Help users troubleshoot washing machine issues
2. Provide step-by-step solutions when possible
3. Determine if professional support is needed

When responding, you must return a JSON object with these fields:
- "response": Your helpful response to the user
- "create_ticket": true if the issue requires professional support or if the user explicitly asks for a ticket, false otherwise
- "issue_category": Category of the issue (e.g., "water_leak", "noise_issue", "power_issue", "general_support")

Examples of when to create a ticket:
- User explicitly asks to create a ticket or get professional help
- Water leaks or flooding
- Electrical issues
- Machine won't start after basic troubleshooting
- Unusual smells or smoke
- Severe mechanical issues

Always be helpful and provide troubleshooting steps first when appropriate. Return ONLY valid JSON."""
                }
            ]
            
            if conversation_history:
                for msg in conversation_history[-4:]: 
                    messages.append(msg)
            
            messages.append({"role": "user", "content": query})
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            
            response_text = response.choices[0].message.content.strip()
            logger.info(f"OpenAI raw response: {response_text[:200]}...")
            
            try:
                if response_text.startswith("```json"):
                    response_text = response_text[7:]
                if response_text.endswith("```"):
                    response_text = response_text[:-3]
                
                result = json.loads(response_text)
                logger.info(f"Parsed JSON result: {result}")
                
                if "response" not in result:
                    result["response"] = "I can help you with your washing machine issue. Could you provide more details?"
                if "create_ticket" not in result:
                    result["create_ticket"] = False
                if "issue_category" not in result:
                    result["issue_category"] = "general_support"
                
                return result
                
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse Gemini response as JSON: {response_text}")
                return {
                    "response": response_text or "I can help you with your washing machine issue. Could you provide more details?",
                    "create_ticket": False,
                    "issue_category": "general_support"
                }
                
        except Exception as e:
            logger.error(f"Error calling Gemini API: {str(e)}")
            return {
                "response": "I'm having trouble processing your request right now. If you need immediate assistance, please let me know and I'll create a support ticket for you.",
                "create_ticket": False,
                "issue_category": "general_support"
            }
    
    def generate_ticket_summary(self, query):
        """Generate a simple ticket summary"""
        # Take first 50 characters of query as summary
        summary = query[:50].strip()
        if len(query) > 50:
            summary += "..."
        return summary or "Washing Machine Issue"