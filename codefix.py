
"""
╔══════════════════════════════════════╗
║       AI CODE CORRECTOR              ║
║     Powered by Groq (FREE)           ║
╚══════════════════════════════════════╝

Requirements:
    pip install groq rich

Usage:
    python ai_code_corrector_groq.py

Get your FREE API key at: https://console.groq.com
"""

import os
import sys
import re
from groq import Groq
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich import box
from rich.markdown import Markdown

console = Console()

# Branding 

BANNER = """
[bold cyan]   ██████╗ ██████╗ ██████╗ ███████╗███████╗██╗██╗  ██╗[/bold cyan]
[bold cyan]  ██╔════╝██╔═══██╗██╔══██╗██╔════╝██╔════╝██║╚██╗██╔╝[/bold cyan]
[bold cyan]  ██║     ██║   ██║██║  ██║█████╗  █████╗  ██║ ╚███╔╝ [/bold cyan]
[bold cyan]  ██║     ██║   ██║██║  ██║██╔══╝  ██╔══╝  ██║ ██╔██╗ [/bold cyan]
[bold cyan]  ╚██████╗╚██████╔╝██████╔╝███████╗██║     ██║██╔╝ ██╗[/bold cyan]
[bold cyan]   ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝     ╚═╝╚═╝  ╚═╝[/bold cyan]
[dim]          AI-Powered Code Correction  •  Powered by Groq (FREE)[/dim]
"""

SYSTEM_PROMPT = """\
You are an expert code reviewer and debugger. When given broken, buggy, or problematic code, you:

1. Identify ALL bugs, syntax errors, logic errors, runtime errors, and bad practices.
2. Return the FULLY corrected code.
3. Explain each fix clearly and concisely.

Always respond in this EXACT format:

LANGUAGE: <detected language>

ISSUES FOUND:
- <issue 1>
- <issue 2>
... (list every problem)

CORRECTED CODE:
```<language>
<full corrected code here>


EXPLANATION:
<brief summary of what was wrong and what you fixed>

Be thorough. Fix everything. If the code is already correct, say so clearly.
"""

# API Setup 

def get_client() -> Groq:
    api_key = "your api key"
    return Groq(api_key=api_key)

# Code Input 

def get_code_input() -> str:
    console.print(Panel(
        "[bold]Choose input method:[/bold]\n\n"
        "  [cyan]1[/cyan]  Paste code directly\n"
        "  [cyan]2[/cyan]  Load from a file",
        title="[bold magenta]📥 Code Input[/bold magenta]",
        border_style="magenta",
        padding=(1, 2),
    ))

    choice = Prompt.ask("[bold]Select[/bold]", choices=["1", "2"], default="1")

    if choice == "2":
        path = Prompt.ask("[bold]File path[/bold]").strip().strip('"').strip("'")
        if not os.path.exists(path):
            console.print(f"[red]❌ File not found: {path}[/red]")
            return get_code_input()
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            code = f.read()
        console.print(f"[green]✓ Loaded {len(code)} characters from [bold]{path}[/bold][/green]\n")
        return code

    console.print(
        "\n[dim]Paste your code below. When done, type [bold]END[/bold] on a new line and press Enter.[/dim]\n"
    )
    lines = []
    try:
        while True:
            line = input()
            if line.strip() == "END":
                break
            lines.append(line)
    except EOFError:
        pass

    code = "\n".join(lines)
    if not code.strip():
        console.print("[yellow]No code entered. Try again.[/yellow]\n")
        return get_code_input()
    return code

# Parse Response

def parse_response(response_text: str) -> dict:
    result = {
        "language": "text",
        "issues": [],
        "corrected_code": "",
        "explanation": "",
        "raw": response_text,
    }

    lang_match = re.search(r"LANGUAGE:\s*(.+)", response_text, re.IGNORECASE)
    if lang_match:
        result["language"] = lang_match.group(1).strip().lower()

    issues_match = re.search(
        r"ISSUES FOUND:\s*(.*?)(?=CORRECTED CODE:|EXPLANATION:|$)",
        response_text, re.DOTALL | re.IGNORECASE
    )
    if issues_match:
        raw_issues = issues_match.group(1).strip()
        issues = [
            line.lstrip("-• ").strip()
            for line in raw_issues.splitlines()
            if line.strip()
        ]
        result["issues"] = [i for i in issues if i]

    code_match = re.search(r"```[\w]*\n(.*?)```", response_text, re.DOTALL)
    if code_match:
        result["corrected_code"] = code_match.group(1).strip()

    expl_match = re.search(r"EXPLANATION:\s*(.*?)$", response_text, re.DOTALL | re.IGNORECASE)
    if expl_match:
        result["explanation"] = expl_match.group(1).strip()

    return result

#Display Results 

def display_results(original_code: str, parsed: dict):
    console.print()
    console.rule("[bold cyan]🔍 Analysis Complete[/bold cyan]", style="cyan")
    console.print()

    lang     = parsed["language"]
    issues   = parsed["issues"]
    corrected = parsed["corrected_code"]
    explanation = parsed["explanation"]

    # Issues table
    if issues:
        table = Table(
            show_header=True, header_style="bold red",
            box=box.ROUNDED, border_style="red",
            padding=(0, 1), expand=True,
        )
        table.add_column("#", style="dim", width=3, justify="right")
        table.add_column("Issue Detected", style="white")
        for i, issue in enumerate(issues, 1):
            table.add_row(str(i), issue)

        console.print(Panel(
            table,
            title=f"[bold red]⚠  {len(issues)} Issue{'s' if len(issues) != 1 else ''} Found[/bold red]",
            border_style="red", padding=(0, 1),
        ))
    else:
        console.print(Panel("[green]✅ No issues found — code looks correct![/green]", border_style="green"))

    console.print()

    # Original code
    if corrected:
        console.print(Panel(
            Syntax(original_code, lang, theme="monokai", line_numbers=True, word_wrap=True),
            title="[bold yellow]📄 Original Code (Buggy)[/bold yellow]",
            border_style="yellow",
        ))
        console.print()

        # Corrected code
        console.print(Panel(
            Syntax(corrected, lang, theme="monokai", line_numbers=True, word_wrap=True),
            title="[bold green]✅ Corrected Code[/bold green]",
            border_style="green",
        ))
    else:
        console.print(Panel(parsed["raw"], title="Response", border_style="cyan"))

    console.print()

    # Explanation
    if explanation:
        console.print(Panel(
            Markdown(explanation),
            title="[bold cyan]💡 Explanation[/bold cyan]",
            border_style="cyan", padding=(1, 2),
        ))
    console.print()

# ─── Save Option ─────────────────────────────────────────────────────────────

def offer_save(corrected_code: str, language: str):
    if not corrected_code:
        return
    ext_map = {
        "python": "py", "javascript": "js", "typescript": "ts",
        "java": "java", "c": "c", "c++": "cpp", "cpp": "cpp",
        "go": "go", "rust": "rs", "ruby": "rb", "php": "php",
        "swift": "swift", "kotlin": "kt", "bash": "sh",
        "shell": "sh", "sql": "sql", "html": "html", "css": "css",
    }
    ext = ext_map.get(language.lower(), "txt")
    if Confirm.ask("[bold]💾 Save corrected code to a file?[/bold]", default=True):
        filename = Prompt.ask("[bold]Filename[/bold]", default=f"corrected_code.{ext}")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(corrected_code)
        console.print(f"[green]✓ Saved to [bold]{filename}[/bold][/green]\n")

# ─── Core Fix Function ────────────────────────────────────────────────────────

def fix_code(client: Groq, code: str) -> dict:
    console.print()
    full_response = ""

    with console.status("[bold cyan]🤖 Groq AI is reviewing your code...[/bold cyan]", spinner="dots"):
        stream = client.chat.completions.create(
            model="llama-3.3-70b-versatile",   # best free model on Groq
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": f"Please correct this code:\n\n```\n{code}\n```"}
            ],
            max_tokens=4096,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                full_response += delta

    return parse_response(full_response)

# Main Loop

def main():
    console.clear()
    console.print(BANNER)
    console.print(Panel(
        "[dim]Paste any broken code and I'll identify every bug,\n"
        "fix it completely, and explain what went wrong.[/dim]\n"
        "[green bold]✓ 100% FREE — Powered by Groq + Llama 3[/green bold]",
        border_style="cyan", padding=(0, 4),
    ))
    console.print()

    client = get_client()
    console.print("[green]✓ Connected to Groq API[/green]\n")

    while True:
        console.rule("[bold magenta]New Session[/bold magenta]", style="magenta")
        console.print()

        code = get_code_input()

        console.print()
        console.print(Panel(
            Syntax(code[:2000] + ("..." if len(code) > 2000 else ""), "text", theme="monokai"),
            title=f"[dim]Preview ({len(code)} chars)[/dim]",
            border_style="dim",
        ))
        console.print()

        if not Confirm.ask("[bold]Send to AI for correction?[/bold]", default=True):
            console.print("[yellow]Skipped.[/yellow]\n")
        else:
            try:
                parsed = fix_code(client, code)
                display_results(code, parsed)
                offer_save(parsed.get("corrected_code", ""), parsed.get("language", "txt"))
            except Exception as e:
                console.print(f"[red]❌ Error: {e}[/red]")

        console.print()
        if not Confirm.ask("[bold]Fix another snippet?[/bold]", default=True):
            console.print(Panel(
                "[bold cyan]Thanks for using CodeFix AI! 👋[/bold cyan]",
                border_style="cyan", padding=(1, 4),
            ))
            break

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Interrupted. Goodbye![/yellow]\n")
        sys.exit(0)