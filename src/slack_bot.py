from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SlackBot:
    def __init__(self, llm_handler, mantis_handler):
        self.app = App(
            token=Config.SLACK_BOT_TOKEN,
            signing_secret=Config.SLACK_SIGNING_SECRET
        )
        self.llm_handler = llm_handler
        self.mantis_handler = mantis_handler
        self.user_sessions = {}
        
        self._register_handlers()
    
    def _register_handlers(self):
        @self.app.event("message")
        def handle_message_events(body, client, logger):
            event = body.get("event", {})
            channel_id = event.get("channel")
            user_id = event.get("user")
            text = event.get("text", "")
            
            # Log for debugging
            logger.info(f"Received message from {user_id} in channel {channel_id}: {text}")
            
            if not text:
                return
            
            # Don't respond to bot's own messages
            if event.get("bot_id"):
                return
            
            # Process and respond in the same channel
            try:
                # Get or create user session
                if user_id not in self.user_sessions:
                    self.user_sessions[user_id] = {"history": [], "tickets": []}
                
                session = self.user_sessions[user_id]
                session["history"].append({"role": "user", "content": text})
                
                # Check if user is asking about a ticket
                if "ticket" in text.lower() and any(ticket in text for ticket in session["tickets"]):
                    # Handle ticket inquiry
                    response_text = self._handle_ticket_inquiry(user_id, text)
                else:
                    # Get LLM response
                    llm_response = self.llm_handler.process_query(
                        text, 
                        session["history"]
                    )
                    
                    # Get the AI response
                    response_text = llm_response.get("response", "I'm sorry, I couldn't process your request.")
                    
                    # Check if ticket creation is needed
                    if llm_response.get("create_ticket", False):
                        ticket_response = self._create_ticket(user_id, text, llm_response)
                        # Combine AI response with ticket creation message
                        response_text = f"{response_text}\n\n{ticket_response}"
                
                # Reply in the same channel where the message was received
                client.chat_postMessage(
                    channel=channel_id,
                    text=response_text
                )
                
                # Update history
                session["history"].append({
                    "role": "assistant", 
                    "content": response_text
                })
                
            except Exception as e:
                logger.error(f"Error processing message: {str(e)}")
                client.chat_postMessage(
                    channel=channel_id,
                    text="I'm sorry, I encountered an error. Please try again."
                )
    
    
    def _create_ticket(self, user_id, issue_description, llm_response):
        try:
            # Create ticket in Mantis Hub
            issue_category = llm_response.get("issue_category", "general_support")
            
            # Create ticket with just the user's problem
            ticket_data = self.mantis_handler.create_ticket(
                subject=f"Washing Machine Issue - {issue_category.replace('_', ' ').title()}",
                description=issue_description,  # Only include the user's original message
                contact_email=f"{user_id}@slack.user",  # You might want to get real email
                priority="Medium"
            )
            
            if ticket_data and "id" in ticket_data:
                ticket_number = ticket_data["id"]
                self.user_sessions[user_id]["tickets"].append(ticket_number)
                
                return (
                    f"I've created a support ticket for your washing machine issue.\n\n"
                    f"*Ticket Number: #{ticket_number}*\n\n"
                    f"A support agent will review your case and get back to you soon. "
                    f"You can check the status by mentioning your ticket number."
                )
            else:
                return "I tried to create a ticket but encountered an issue. Please try again or contact support directly."
                
        except Exception as e:
            logger.error(f"Error creating ticket: {str(e)}")
            return "I couldn't create a ticket at this time. Please try again later."
    
    def _handle_ticket_inquiry(self, user_id, text):
        # Extract ticket number from text
        tickets = self.user_sessions[user_id]["tickets"]
        for ticket in tickets:
            if ticket in text:
                try:
                    ticket_info = self.mantis_handler.get_ticket_status(ticket)
                    if ticket_info:
                        return (
                            f" *Ticket #{ticket} Status:*\n"
                            f"• Status: {ticket_info.get('status', 'Unknown')}\n"
                            f"• Priority: {ticket_info.get('priority', 'Unknown')}\n"
                            f"• Last Updated: {ticket_info.get('modifiedTime', 'Unknown')}"
                        )
                except Exception as e:
                    logger.error(f"Error fetching ticket: {str(e)}")
        
        return "I couldn't find information about that ticket. Please check the ticket number."
    
    def start(self):
        handler = SocketModeHandler(self.app, Config.SLACK_APP_TOKEN)
        logger.info("Starting Slack bot in Socket Mode...")
        logger.info("Bot is ready! Users can now message me for washing machine support.")
        logger.info("Press Ctrl+C to stop the bot.")
        handler.start()