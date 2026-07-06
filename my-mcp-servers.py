from dotenv import load_dotenv
from agents import Agent, Runner, trace

from agents.mcp import MCPServerStdio
import asyncio
import os


load_dotenv(override=True)

fetch_params = {
    "command" : "uvx",
    "args" : ["mcp-server-fetch"]
}

playwright_params = {
    "command" : "npx",
    "args" : ["--yes", "--silent", "@playwright/mcp@latest"]
}
sandbox_path=os.path.abspath(os.path.join(os.getcwd(), "sandbox"))
files_params = {
    "command" : "npx",
    "args" : ["--yes", "--silent", "@modelcontextprotocol/server-filesystem", sandbox_path],
}

async def main():
    # print("\n###  Fetch MCP server   ###\n") 
    # async with MCPServerStdio(params=fetch_params, client_session_timeout_seconds=60) as fetch_server:
    #     fetch_tools = await fetch_server.list_tools()
    # print([item.description for item in fetch_tools])

    # print("\n###  Playwright MCP server   ###\n")  
    # async with MCPServerStdio(params=playwright_params, client_session_timeout_seconds=60) as playwright_server:
    #     playright_tools = await playwright_server.list_tools()
    # print([item.description for item in playright_tools])

    # print("\n###  File System MCP server   ###\n")  
    # async with MCPServerStdio(params=files_params, client_session_timeout_seconds=60) as filesystem_server:
    #     filesystem_tools = await filesystem_server.list_tools()
    # print([item.description for item in filesystem_tools])

    instructions = """
        You browse the internet to accomplish your instructions.
        You are highly capable at browsing the internet independently to accomplish your task, 
        including accepting all cookies and clicking 'not now' as
        appropriate to get to the content you need. If one website isn't fruitful, try another. 
        Be persistent until you have solved your assignment, trying different options and sites as needed.
        When you need to write files, you do that inside the sandbox folder only.
        When the user asks you to write a file, write it without asking for confirmation.
    """

    async with MCPServerStdio(params=files_params, client_session_timeout_seconds=60) as filesystem_server:
        async with MCPServerStdio(params=fetch_params, client_session_timeout_seconds=60) as fetch_server:
            async with MCPServerStdio(params=playwright_params, client_session_timeout_seconds=60) as playwright_server:
                agent = Agent(
                    name="investigator",
                    model="gpt-5.4-mini",
                    instructions=instructions,
                    mcp_servers=[filesystem_server, fetch_server, playwright_server]
                )
                with trace('Investigate'):
                    result = await Runner.run(
                        agent,
                        """
                        I am going to New Vrindavan, West Virginia, USA with family tomorrow.
                        Tell me more about the place I am visiting.
                        Also check current weather conditions and food options around New Vrindaban.
                        If there are any wineries along the way, please suggest them.
                        Summarize it in markdown and write the finished answer to vrindaban.md.
                        Do not ask for confirmation before writing the file.
                        """,
                        max_turns=50,
                    )
                    print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
