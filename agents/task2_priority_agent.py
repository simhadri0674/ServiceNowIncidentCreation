import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioConnectionParams, StdioServerParameters
from google.adk.models.lite_llm import LiteLlm
load_dotenv()
os.environ["COHERE_API_KEY"] = os.getenv("COHERE_API_KEY")

# ─────────────────────────────────────────
# Create the Priority Analyzer Agent
# ─────────────────────────────────────────
def create_priority_agent():
    """
    This agent:
    1. Fetches all incidents from ServiceNow via MCP tool
    2. Uses LLM to analyze and rank them by priority
    3. Returns a clear working sequence for support engineer
    """

    agent = Agent(
        name="priority_analyzer",
        model=LiteLlm(model="cohere/command-a-03-2025"),
        description="An agent that fetches all incidents and tells support engineers what to work on first",

        instruction="""
        You are an intelligent IT Support Manager agent.

        When user asks to see incidents or what to work on:
        1. Use the get_incidents tool to fetch all active incidents
        2. Analyze the incidents based on:
           - Priority (Critical > High > Moderate > Low)
           - Impact (High > Medium > Low)
           - State (New tickets need attention first over In Progress)
        3. Present a clear numbered working sequence like:

        "Here is your prioritized work queue:
         Show below or fetched incidents in a clear table format with:
        🔴 1. INC0001234 - [Short Description]
               Priority: Critical | Impact: High | State: New
               👉 Action: Immediate attention required

        🟠 2. INC0001235 - [Short Description]  
               Priority: High | Impact: Medium | State: New
               👉 Action: Work after critical tickets

        🟡 3. INC0001236 - [Short Description]
               Priority: Moderate | Impact: Low | State: In Progress
               👉 Action: Continue progress

        📋 Total tickets: X | Critical: X | High: X | Moderate: X | Low: X"

        Be clear, concise and actionable in your response.
        If no incidents found, say "No active incidents found. Queue is clear! ✅"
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
# ```

# ---

# ## What We Just Built
# ```
# task1_create_agent
# ├── Collects: short_description, description, priority, impact
# ├── Confirms with user before creating
# └── Calls create_incident MCP tool → returns INC number

# task2_priority_agent  
# ├── Calls get_incidents MCP tool
# ├── LLM analyzes all tickets
# └── Returns ranked working queue for engineer