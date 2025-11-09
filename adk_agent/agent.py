from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool import MCPToolset, StdioConnectionParams
import os
from pathlib import Path

mcp_server_dir = Path(__file__).parent.parent / "gitHub-mcp-server"

# Load the .env file
from dotenv import load_dotenv
env_path = mcp_server_dir / ".env"
load_dotenv(env_path)

# Verify GITHUB_TOKEN is loaded
github_token = os.getenv("GITHUB_TOKEN")
if github_token:
    print("GITHUB_TOKEN loaded successfully")
else:
    raise ValueError("GITHUB_TOKEN not found in environment variables")

server_env = os.environ.copy()
server_env.pop('VIRTUAL_ENV', None)

# Ensure GITHUB_TOKEN is in the environment
if github_token:
    server_env['GITHUB_TOKEN'] = github_token

try:
    toolSet = MCPToolset(
        connection_params=StdioConnectionParams(
            server_params={
                "command": "uv",
                "args": ["run", "--isolated", "main.py"],
                "cwd": str(mcp_server_dir),
                "env": server_env
            }
        )
    )
except Exception as e:
    print(f"Failed to create MCPToolset: {e}")
    raise

root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='A helpful assistant which can interact with different tools that are available.',
    instruction='You can help users interact with different mcp tools that are available.',
    tools=[toolSet]
)
