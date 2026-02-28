import httpx
import os
from dotenv import load_dotenv

# Load credentials from .env file
load_dotenv()

class ServiceNowClient:
    """
    This class handles all communication with ServiceNow.
    Think of it as a dedicated phone line to ServiceNow.
    """

    def __init__(self):
        self.instance = os.getenv("SNOW_INSTANCE")
        self.username = os.getenv("SNOW_USERNAME")
        self.password = os.getenv("SNOW_PASSWORD")

        # Base URL for ServiceNow Table API
        self.base_url = f"{self.instance}/api/now/table"

        # Auth tuple (username, password) for Basic Authentication
        self.auth = (self.username, self.password)

        # Headers to tell ServiceNow we're sending/receiving JSON
        self.headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def create_incident(self, short_description: str, description: str, 
                        priority: str, impact: str) -> dict:
        """
        Creates a new incident in ServiceNow.
        
        Priority values:  1-Critical, 2-High, 3-Moderate, 4-Low
        Impact values:    1-High, 2-Medium, 3-Low
        """

        # Map human-readable values to ServiceNow codes
        priority_map = {
            "critical": "1", "high": "2",
            "moderate": "3", "medium": "3", "low": "4"
        }
        impact_map = {
            "high": "1", "medium": "2", "low": "3"
        }

        # Build the payload (data to send to ServiceNow)
        payload = {
            "short_description": short_description,
            "description": description,
            "priority": priority_map.get(priority.lower(), "3"),
            "impact": impact_map.get(impact.lower(), "2"),
            "state": "1"  # 1 = New
        }

        # Make the POST request to ServiceNow
        response = httpx.post(
            url=f"{self.base_url}/incident",
            auth=self.auth,
            headers=self.headers,
            json=payload
        )

        # Check if request was successful
        if response.status_code == 201:  # 201 = Created successfully
            result = response.json()["result"]
            return {
                "success": True,
                "incident_number": result["number"],
                "incident_id": result["sys_id"],
                "message": f"Incident {result['number']} created successfully!"
            }
        else:
            return {
                "success": False,
                "message": f"Failed to create incident. Error: {response.text}"
            }

    def get_incidents(self) -> list:
        """
        Fetches all active incidents from ServiceNow.
        Returns a list of incidents sorted by priority.
        """

        # Query parameters - fetch open incidents, ordered by priority
        params = {
            "sysparm_query": "state!=6^state!=7",  # Exclude Resolved & Closed
            "sysparm_fields": "number,short_description,description,priority,impact,state,sys_created_on,assigned_to",
            "sysparm_limit": "50",  # Max 50 incidents
            "sysparm_order_by": "priority"
        }

        # Make the GET request
        response = httpx.get(
            url=f"{self.base_url}/incident",
            auth=self.auth,
            headers=self.headers,
            params=params
        )

        if response.status_code == 200:
            incidents = response.json()["result"]

            # Map numeric codes back to readable labels
            priority_labels = {
                "1": "Critical", "2": "High",
                "3": "Moderate", "4": "Low", "5": "Planning"
            }
            state_labels = {
                "1": "New", "2": "In Progress", "3": "On Hold",
                "4": "Resolved", "5": "Closed", "6": "Cancelled"
            }

            # Format each incident for easy reading
            formatted = []
            for inc in incidents:
                formatted.append({
                    "number": inc.get("number"),
                    "short_description": inc.get("short_description"),
                    "description": inc.get("description"),
                    "priority": priority_labels.get(inc.get("priority"), "Unknown"),
                    "impact": inc.get("impact"),
                    "state": state_labels.get(inc.get("state"), "Unknown"),
                    "created_on": inc.get("sys_created_on"),
                    "assigned_to": inc.get("assigned_to", {}).get("display_value", "Unassigned") if isinstance(inc.get("assigned_to"), dict) else inc.get("assigned_to", "Unassigned")
                })

            return {"success": True, "incidents": formatted, "count": len(formatted)}
        else:
            return {"success": False, "message": f"Failed to fetch incidents. Error: {response.text}"}



## What This Code Does

# ServiceNowClient
# ├── __init__()          ← loads credentials, sets up connection
# ├── create_incident()   ← POST to ServiceNow → creates ticket → returns INC number
# └── get_incidents()     ← GET from ServiceNow → returns all open tickets