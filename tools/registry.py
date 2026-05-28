from tools.search import web_search

TOOLS: dict[str,callable] = {
    "web_search": web_search
}

TOOL_DESCRIPTIONS = """
You have access to the following tool:

web_search(query)
  - Searches the internet using DuckDuckGo and returns relevant results
  - Use this for ANY question that requires current facts, names, events, or information
  - Input: a specific search query string (make it specific for better results)
  - Output: a text summary of the most relevant search results
  - Examples:
      web_search("current president of India 2024")
      web_search("director of Baahubali movie")
      web_search("top 5 tallest mountains on Earth")
      web_search("population of Japan 2024")
"""

# tools/registry.py
#
# The tool registry — a central place that maps tool names to functions.
#
# The agent reads TOOL_DESCRIPTIONS to know what tools exist.
# The agent uses TOOLS to look up and call the right function.
#
# Adding a new tool = add a function + add an entry here.
# The agent code never needs to change
# TOOL DESCRIPTIONS -----> 
"""
 This is what the LLM reads to understand what tools are available.
 Write this like documentation — clear, specific, with examples.
 The quality of this text directly affects how well the agent picks tools.
 TOOL_DESCRIPTIONS has examples inside it. This is few-shot prompting —
 showing the LLM exactly what good inputs look like improves accuracy significantly.

 
"""
#Limitations that I have noticed while testing --->
"""
when queried web_search("what is the capital of Telangana") 
or web_search("what is the capital of Delhi")
or web_search("first president of the United States")  
 - DuckDuckGo did not return any data and it is the APIs limitation on knowledge
"""