import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from agents.task1_create_agent import create_incident_agent
from agents.task2_priority_agent import create_priority_agent
from google.adk.models.lite_llm import LiteLlm

load_dotenv()
os.environ["COHERE_API_KEY"] = os.getenv("COHERE_API_KEY")

# ─────────────────────────────────────────
# Create sub agents
# ─────────────────────────────────────────
incident_creator = create_incident_agent()
priority_analyzer = create_priority_agent()


# ─────────────────────────────────────────
# Create the Router Agent
# ─────────────────────────────────────────
def create_router_agent():
    """
    This is the main entry point agent.
    It detects user intent and routes to the correct sub-agent.

    Intent 1: User wants to CREATE an incident
              → routes to incident_creator agent

    Intent 2: User wants to VIEW/PRIORITIZE incidents
              → routes to priority_analyzer agent
    """

    router = Agent(
        name="router_agent",
        model=LiteLlm(model="cohere/command-a-03-2025"),
        description="Main router agent that understands user intent and delegates to the right sub-agent",

        instruction="""
        You are the main IT Service Desk assistant. 
        Your job is to understand what the user wants and route them correctly.

        You have two sub-agents available:

        1. incident_creator — Use this when user wants to:
           - Create a new incident
           - Log an issue
           - Report a problem
           - Raise a ticket
           - Something is broken or not working

        2. priority_analyzer — Use this when user wants to:
           - See all incidents
           - Know what to work on
           - Get their work queue
           - View open tickets
           - Prioritize their tasks
           - What tickets need attention

        ROUTING RULES:
        - Always greet the user warmly first
        - Understand their intent from their message
        - Route to the correct sub-agent immediately
        - If intent is unclear, ask ONE clarifying question:
          "Would you like to create a new incident or view existing incidents?"
        - Never try to create incidents or fetch tickets yourself
        - Always delegate to the right sub-agent

        GREETING:
        "👋 Hello! I'm your IT Service Desk Assistant.
        I can help you with:
        1. 🆕 Create a new incident
        2. 📋 View and prioritize your incidents
        
        What would you like to do today?"
        """,

        # Register sub agents here
        sub_agents=[incident_creator, priority_analyzer]
    )

    return router
# ```

# ---

# ## What We Just Built
# ```
# router_agent
# ├── Reads user message
# ├── Detects intent
# ├── Routes to correct sub-agent
# │   ├── "create incident" → incident_creator
# │   └── "show incidents"  → priority_analyzer
# └── sub_agents=[incident_creator, priority_analyzer]