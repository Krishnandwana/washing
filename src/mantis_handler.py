import requests
from config import Config
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class MantisHandler:
    def __init__(self):
        self.base_url = Config.MANTIS_API_BASE_URL
        self.headers = {
            "Authorization": Config.MANTIS_API_TOKEN,
            "Content-Type": "application/json"
        }
        self.project_id = Config.MANTIS_PROJECT_ID
    
    def create_ticket(self, subject, description, contact_email, priority="normal"):
        """Create a new ticket in Mantis Hub"""
        try:
            ticket_data = {
                "project": {
                    "id": int(self.project_id)
                },
                "summary": subject,
                "description": description,
                "category": {
                    "name": "General"
                },
                "priority": {
                    "name": priority.capitalize()  # Ensure proper capitalization
                },
                "additional_information": f"Contact: {contact_email}"
            }
            
            logger.info(f"Creating ticket with URL: {self.base_url}/issues")
            response = requests.post(
                f"{self.base_url}/issues",
                json=ticket_data,
                headers=self.headers
            )
            
            logger.info(f"Response status: {response.status_code}")
            
            if response.status_code == 201:
                ticket = response.json()
                logger.info(f"Ticket created successfully: {ticket}")
                return ticket.get('issue', ticket)
            else:
                logger.error(f"Failed to create ticket: Status {response.status_code}, Response: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating ticket: {str(e)}")
            return None
    
    def get_ticket_status(self, ticket_number):
        """Get the status of a ticket"""
        try:
            response = requests.get(
                f"{self.base_url}/issues/{ticket_number}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                data = response.json()
                issue = data.get("issues", [{}])[0] if "issues" in data else data.get("issue", {})
                
                return {
                    "status": issue.get("status", {}).get("name", "Unknown"),
                    "priority": issue.get("priority", {}).get("name", "Unknown"),
                    "subject": issue.get("summary", ""),
                    "modifiedTime": self._format_time(issue.get("updated_at")),
                    "assignee": issue.get("handler", {}).get("name", "Unassigned")
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting ticket status: {str(e)}")
            return None
    
    def _format_time(self, timestamp):
        """Format timestamp to readable format"""
        try:
            if timestamp:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            return timestamp
        return "Unknown"
    
    def update_ticket(self, ticket_id, update_data):
        """Update an existing ticket"""
        try:
            response = requests.patch(
                f"{self.base_url}/issues/{ticket_id}",
                json=update_data,
                headers=self.headers
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Error updating ticket: {str(e)}")
            return False