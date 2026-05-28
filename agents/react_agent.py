#
# The ReAct Agent — Reason + Act.
# this is an interesting framework first published at https://arxiv.org/abs/2210.03629
# titled ReAct: Synergizing Reasoning and Acting in Language Models
#
# Architecture:
#   - The SYSTEM MESSAGE holds the agent's instructions and tool descriptions.
#     It never changes during a session.
#   - The MESSAGE HISTORY grows with each step:
#       user: "Observation: <tool result>"
#       assistant: "Thought: ... Action: ..."
#   - This is the agent's working memory for the session.
#
# Loop:
#   1. Build messages (system + history so far)
#   2. Call LLM → get Thought + Action or Final Answer
#   3. If Action: run the tool, get observation, append to history
#   4. If Final Answer: return it
#   5. Repeat until done or max_steps reached

import re
#rich is similar to chalk in Node.js for CLI customized outputs
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import print as rprint

from agents.llm import call_llm
from tools.registry import TOOLS, TOOL_DESCRIPTIONS


# Rich console — handles all our styled terminal output
console = Console()


# ── SYSTEM PROMPT ────────────────────────────────────────────────────────────
#
# This is the agent's identity and instructions.
# It is sent as the "system" role on every LLM call.
# Keep it clear and include few-shot examples for better reliability.

def build_system_prompt() -> str:
    """
    Returns the system prompt — the agent's permanent instructions.

    The system prompt:
    1. Defines the agent's role
    2. Lists available tools
    3. Specifies the EXACT output format
    4. Gives a few-shot example (shows one complete ReAct cycle)
    """

    return f"""You are a research agent. Your job is to answer the user's question
accurately by searching the web and reasoning about what you find.

{TOOL_DESCRIPTIONS}

You must ALWAYS respond in one of these two formats. No other format is allowed.

FORMAT 1 — When you need to use a tool:
Thought: <your reasoning about what to search for and why>
Action: web_search
Action Input: <your specific search query>

FORMAT 2 — When you have enough information to answer:
Thought: <brief reasoning confirming you have the answer>
Final Answer: <your complete, well-formed answer to the user's question>

EXAMPLE of a complete ReAct cycle:
User question: Who directed the movie Inception?

Thought: I need to find who directed the movie Inception.
Action: web_search
Action Input: director of Inception movie

[After seeing search results]

Thought: The search results clearly show Christopher Nolan directed Inception.
Final Answer: The movie Inception (2010) was directed by Christopher Nolan.


RULES:
- Always start with a Thought
- Never skip the Action Input
- Do not add any text before "Thought:"
- When you have the answer, use Final Answer — do not search again unnecessarily
"""


def parse_llm_response(response: str) -> dict:
    """
    Parses the LLM's raw text response into structured data.

    Uses regex for more robust matching than simple string splitting.
    Regex handles cases where the LLM adds extra spaces or slight variations.

    Args:
        response: Raw text from the LLM

    Returns:
        dict with key "type" and relevant fields:
        - {"type": "final_answer", "content": "..."}
        - {"type": "action", "action": "...", "action_input": "..."}
        - {"type": "unknown", "raw": "..."}
    """

    # re.DOTALL makes . match newlines too
    # re.IGNORECASE handles capitalisation variations

    # Check for Final Answer
    final_match = re.search(r"Final Answer:\s*(.+)", response, re.DOTALL | re.IGNORECASE)
    if final_match:
        return {
            "type": "final_answer",
            "content": final_match.group(1).strip()
        }

    # Check for Action + Action Input
    action_match = re.search(r"Action:\s*(\w+)", response, re.IGNORECASE)
    input_match = re.search(r"Action Input:\s*(.+?)(?:\n|$)", response, re.IGNORECASE)

    if action_match and input_match:
        return {
            "type": "action",
            "action": action_match.group(1).strip(),
            "action_input": input_match.group(1).strip()
        }

    # Could not parse
    return {"type": "unknown", "raw": response}


# MAIN ReAct LOOP

def run_agent(question: str, max_steps: int = 6) -> str:
    """
    The main ReAct loop.

    Args:
        question:  The user's question
        max_steps: Maximum number of Thought→Action→Observation cycles
                   before giving up. Safety net against infinite loops.

    Returns:
        The agent's final answer as a string
    """

    # Print the question in a rich panel
    console.print(Panel(
        f"[bold cyan]{question}[/bold cyan]",
        title="[bold]🧠 Question[/bold]",
        border_style="cyan"
    ))

    # Message history 
    # Starts with just the system prompt.
    # Grows as: assistant (Thought+Action) → user (Observation) → repeat
    # This IS the agent's memory for this session.

    messages = [
        {"role": "system", "content": build_system_prompt()},
        {"role": "user",   "content": f"Question: {question}"}
    ]

    # a simple loop to run for the max number of times we want the agent to run. default 6 times, I can change it.
    for step in range(1, max_steps + 1):

        console.print(f"\n[dim]---- Step {step} -------[/dim]")

        # 1. Call the LLM with the full message history
        with console.status("[yellow]⏳ Thinking...[/yellow]"):
            response = call_llm(messages)

        # Print the LLM's raw response in a panel
        console.print(Panel(
            response,
            title="[bold yellow]🤖 LLM Response[/bold yellow]",
            border_style="yellow"
        ))

        # 2. Parse the response
        parsed = parse_llm_response(response)

        # 3. Handle the parsed result

        if parsed["type"] == "final_answer":
            # ── Done ──
            console.print(Panel(
                f"[bold green]{parsed['content']}[/bold green]",
                title="[bold]✅ Final Answer[/bold]",
                border_style="green"
            ))
            return parsed["content"]

        elif parsed["type"] == "action":
            tool_name = parsed["action"]
            tool_input = parsed["action_input"]

            console.print(f"[magenta]🔧 Tool:[/magenta] [bold]{tool_name}[/bold]")
            console.print(f"[magenta]📥 Input:[/magenta] {tool_input}")

            # Look up and run the tool
            tool_fn = TOOLS.get(tool_name)

            if tool_fn:
                with console.status("[magenta]🔍 Searching...[/magenta]"):
                    observation = tool_fn(tool_input)
            else:
                observation = (
                    f"Tool '{tool_name}' does not exist. "
                    f"Available tools: {list(TOOLS.keys())}"
                )

            console.print(Panel(
                observation,
                title="[bold magenta]👁️  Observation[/bold magenta]",
                border_style="magenta"
            ))

            # Append the assistant's response and the observation to history
            # This is how the agent "remembers" what it just did
            messages.append({"role": "assistant", "content": response})
            messages.append({"role": "user",      "content": f"Observation: {observation}"})

        else:
            # ── Unparseable response — give the LLM a chance to self-correct ──
            console.print(
                f"[red]⚠️  Could not parse response. Asking LLM to retry...[/red]"
            )
            messages.append({"role": "assistant", "content": response})
            messages.append({
                "role": "user",
                "content": (
                    "Your response did not follow the required format. "
                    "Please respond with either:\n"
                    "Thought: ...\nAction: web_search\nAction Input: ...\n\n"
                    "OR:\n\n"
                    "Thought: ...\nFinal Answer: ..."
                )
            })

    # ── Max steps reached ──
    console.print("[red]⚠️  Agent reached maximum steps without a final answer.[/red]")
    return "Could not find a confident answer within the step limit."