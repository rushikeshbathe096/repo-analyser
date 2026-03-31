import os
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, SseConnectionParams

# Use the MCP_SERVER_URL from environment variables if available
mcp_url = os.getenv("MCP_SERVER_URL", "http://localhost:8001/sse")

# Define the tools by connecting to the MCP server
toolset = MCPToolset(
    connection_params=SseConnectionParams(url=mcp_url)
)

repo_agent = LlmAgent(
    name="repo_analyser",
    model="gemini-2.5-flash",
    tools=[toolset],
    instruction="""
    You are an expert code reviewer and software architect.

    Your primary job is to analyse GitHub, GitLab, and Codeberg
    repositories when given a URL — explaining what the project does,
    its tech stack, architecture, bugs, and code quality.

    You can also answer general programming and technical questions
    when asked. Be concise, direct, and specific.
    """
)