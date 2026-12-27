from fastmcp import FastMCP
import random
import json


mcp = FastMCP("Simple Calculator Server")

@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers together

    Args:
        a: First number
        b: Second number

    Returns:
        The sum of a and b
    
    """
    return a + b

@mcp.tool
def random_number(min_val: int = 1, max_val: int = 100) -> int:
    """Generate a random number within a range
    
    Args:
        min_val: Minimum value (default: 1)
        max_val: Maximum value (Less than 100)
        
    Returns:
        Any Random number between min_value and max_value"""

    return random.randint(min_val, max_val)


# Resource: Server information
@mcp.resource("info://server")
def server_info()-> str:
    """Get information about this server."""
    info = {
        "name": "Simple Calculator Server",
        "version": "1.0.0",
        "description": "A basic MCP server with math tools",
        "tools": ["add", "random_number"],
        "author": "Your Name"
    }
    return json.dumps(info, indent=2)


if __name__ == "__main__":
    # mcp.run()   # by default it is assume as stdio
    mcp.run(transport="http", host="0.0.0.0", port=8000)




















