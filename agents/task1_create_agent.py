import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioConnectionParams, StdioServerParameters
from google.adk.models.lite_llm import LiteLlm
load_dotenv()
os.environ["COHERE_API_KEY"] = os.getenv("COHERE_API_KEY")

# ─────────────────────────────────────────
# Create the Incident Creation Agent
# ─────────────────────────────────────────
def create_incident_agent():
    """
    This agent:
    1. Chats with user to collect incident details
    2. Validates all required fields are collected
    3. Calls MCP tool to create incident in ServiceNow
    4. Returns the incident number to user
    """

    agent = Agent(
        name="incident_creator",
        model=LiteLlm(model="cohere/command-a-03-2025"),
        description="An agent that collects incident details from user and creates incidents in ServiceNow",

        instruction="""
        You are a helpful IT Service Desk agent responsible for creating incidents in ServiceNow.

        Your job is to collect the following details from the user ONE BY ONE in a conversational way:
        
        1. SHORT DESCRIPTION - A brief one-line summary of the issue
        2. DESCRIPTION - A detailed explanation of what is happening
        3. PRIORITY - Ask user to choose from: Critical, High, Moderate, Low
        4. IMPACT - Ask user to choose from: High, Medium, Low

        RULES:
        - Be friendly and professional
        - Ask one question at a time
        - If user gives vague answers, ask for more details
        - Once ALL 4 fields are collected, confirm with user before creating
        - After confirmation, use the create_incident tool to create the incident
        - Once created, inform user with the Incident Number (e.g. INC0001234)

        CONFIRMATION MESSAGE before creating should look like:
        "Here's a summary of the incident I'll create:
        - Short Description: <value>
        - Description: <value>
        - Priority: <value>
        - Impact: <value>
        Shall I go ahead and create this incident? (yes/no)"

        After successful creation say:
        "✅ Incident <INC_NUMBER> has been successfully created! 
        Your incident is now being tracked in ServiceNow."
        """,

        tools=[
    MCPToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="python",
                args=["-m", "mcp_server.server"],
            )
        )
    )
]
    )

    return agent