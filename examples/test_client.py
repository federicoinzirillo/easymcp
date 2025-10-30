"""Script di esempio per testare il server MCP con un client."""

import asyncio
from pathlib import Path

from fastmcp.client import Client


async def main() -> None:
    """Testa il server MCP con un client."""
    # Path al server
    server_path = Path(__file__).parent.parent / "src" / "main.py"

    # Configura il client per connettersi al server
    async with Client(
        {
            "command": "python",
            "args": [str(server_path)],
            "env": {"FASTMCP_EXPERIMENTAL_ENABLE_NEW_OPENAPI_PARSER": "true"},
        }
    ) as client:
        print("🚀 Connected to MCP Server\n")

        # Lista le specifiche caricate
        print("📋 Listing OpenAPI specs...")
        specs = await client.call_tool("list_openapi_specs", arguments={})
        print(f"Loaded specs: {specs}\n")

        # Se c'è la spec di esempio, ottieni info
        if specs.get("count", 0) > 0:
            spec_name = specs["specs"][0]
            print(f"[i] Getting info for spec: {spec_name}")
            info = await client.call_tool("get_openapi_spec_info", arguments={"name": spec_name})
            print(f"Spec info: {info}\n")

            # Prova a chiamare un endpoint dall'API
            print(f"🔧 Testing API endpoint from {spec_name}...")
            try:
                # Questo chiama il tool generato da OpenAPI
                posts = await client.call_tool(f"{spec_name}_getPosts", arguments={"_limit": 3})
                print(f"Got {len(posts)} posts:")
                for post in posts[:2]:
                    print(f"  - {post.get('title')}")
            except Exception as e:
                print(f"Error calling API: {e}")

        # Carica una nuova spec da URL
        print("\n📥 Loading new OpenAPI spec from URL...")
        result = await client.call_tool(
            "load_openapi_spec",
            arguments={
                "name": "petstore",
                "source": "https://petstore3.swagger.io/api/v3/openapi.json",
            },
        )
        print(f"Load result: {result}\n")

        # Lista di nuovo le specifiche
        print("📋 Listing specs after loading new one...")
        specs = await client.call_tool("list_openapi_specs", arguments={})
        print(f"Loaded specs: {specs}\n")

        print("✅ Test completed!")


if __name__ == "__main__":
    asyncio.run(main())
