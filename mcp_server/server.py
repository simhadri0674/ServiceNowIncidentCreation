from mcp.server.fastmcp import FastMCP
from mcp_server.servicenow_client import ServiceNowClient

# Initialize MCP server with a name
mcp = FastMCP("ServiceNow Incident Manager")

# Initialize ServiceNow client
client = ServiceNowClient()


# ─────────────────────────────────────────
# TOOL 1: Create Incident
# ─────────────────────────────────────────
@mcp.tool()
def create_incident(
    short_description: str,
    description: str,
    priority: str,
    impact: str
) -> dict:
    """
    Creates a new incident in ServiceNow.

    Args:
        short_description: Brief one-line summary of the incident
        description: Detailed explanation of the incident
        priority: Priority level - critical, high, moderate, or low
        impact: Business impact - high, medium, or low

    Returns:
        dict with success status and incident number
    """
    result = client.create_incident(
        short_description=short_description,
        description=description,
        priority=priority,
        impact=impact
    )
    return result


# ─────────────────────────────────────────
# TOOL 2: Get All Incidents
# ─────────────────────────────────────────
@mcp.tool()
def get_incidents() -> dict:
    """
    Fetches all active incidents from ServiceNow.

    Returns:
        dict with list of incidents and their details
    """
    result = client.get_incidents()
    return result


# ─────────────────────────────────────────
# Run the MCP Server
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("Starting ServiceNow MCP Server...")
    mcp.run()
# ```

# ---

# ## What Just Happened?
# ```
# @mcp.tool()  ← This decorator is the magic!
#               It tells MCP "this function is a TOOL"
#               Now agents can discover and call it automatically
# ```

# So our agent will see two tools available:
# ```
# Available Tools:
# ├── create_incident(short_description, description, priority, impact)
# └── get_incidents()