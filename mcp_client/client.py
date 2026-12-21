from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
import asyncio

load_dotenv()


async def main():
    client = MultiServerMCPClient(
        {
            "news": {
                "transport": "stdio",
                "command": "uv",
                "args": [
                    "--directory",
                    r"c:\Users\Sharad\.gemini\antigravity\scratch\MCP server\news_server",
                    "run",
                    "news.py",
                ],
            },
            "weather": {
                "transport": "stdio",
                "command": "uv",
                "args": [
                    "--directory",
                    r"c:\Users\Sharad\.gemini\antigravity\scratch\MCP server\simple_server",
                    "run",
                    "weather.py",
                ],
            },
            "stocks": {
                "transport": "http",
                "url": "http://127.0.0.1:8000/mcp",
            },
        }
    )

    tools = await client.get_tools()
    print("Loaded tools:", [tool.name for tool in tools])

    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="You are a helpful assistant. Use the available tools when needed.",
    )

    while True:
        query = input("\n You or type(exit or quit) to quit: \n").strip()
        if not query:
            continue
        if query.lower() in ("exit", "quit"):
            break

        response = await agent.ainvoke(
            {"messages": [{"role": "user", "content": query}]}
        )

        print("\n Answer:", response["messages"][-1].text)


if __name__ == "__main__":
    asyncio.run(main())
