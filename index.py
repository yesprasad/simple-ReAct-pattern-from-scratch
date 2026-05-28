from rich.console import Console
from rich.rule import Rule
from rich.prompt import Prompt
from agents.react_agent import run_agent

console = Console()


def main():
    console.print(Rule("[bold blue]🧠 ReAct Web Search Agent[/bold blue]"))
    console.print("[dim]Type your question and press Enter. Type 'exit' or 'quit' to stop.[/dim]\n")

    while True:
        question = Prompt.ask("[bold cyan]Your question[/bold cyan]").strip()

        if not question:
            console.print("[yellow]Please enter a question.[/yellow]\n")
            continue

        if question.lower() in ("exit", "quit"):
            console.print("[dim]Goodbye![/dim]")
            break

        console.print(Rule())
        run_agent(question)
        console.print(Rule())
        console.print()

if __name__ == "__main__":
    main()