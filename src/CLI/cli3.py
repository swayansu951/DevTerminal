from pathlib import Path
import platform
import tomllib
from agents.websearch_agent.websearch import WebSearch_agent
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Static, Input, RichLog
from textual.binding import Binding
from textual import work

# ============================================================
# CONFIGURATION
# ============================================================

CONFIG_PATH = Path(__file__).parent / "config3.toml"


with open(CONFIG_PATH, "rb") as f:
    CONFIG = tomllib.load(f)


APP = CONFIG["app"]
WELCOME = CONFIG["welcome"]
UI = CONFIG["ui"]
COMMANDS = CONFIG["commands"]
STATUS = CONFIG["status"]
AGENTS = CONFIG["agents"]


# ============================================================
# TEXTUAL CSS
# ============================================================

CSS = f"""
Screen {{
    background: {UI["background"]};
    color: white;
}}

#main {{
    height: 100%;
    padding: 1 2;
}}

#top {{
    height: 12;
}}

#logo {{
    width: 65%;
    border: round {UI["primary"]};
    padding: 1 2;
    content-align: center middle;
}}

#session {{
    width: 35%;
    border: round #303b46;
    padding: 1 2;
}}

#welcome {{
    height: 9;
    margin-top: 1;
    border: round {UI["secondary"]};
    padding: 1 2;
}}

#commands {{
    height: 12;
    margin-top: 1;
    border: round {UI["primary"]};
    padding: 1 2;
}}

#input-area {{
    height: 3;
    margin-top: 1;
    border: round {UI["primary"]};
}}

#prompt {{
    width: 100%;
    background: transparent;
}}
#console {{    
    height: 1fr;
    margin-top: 1;
    border: round #00ffff;
    padding: 1;
    background: #151515;
}}

#output {{
    height: 30;
    margin-top: 1;
    border: round #00ffff;
    padding: 1;
}}

#activity {{
    height: 0;
    margin-top: 1;
    border: round #303b46;
    padding: 1;
}}

Input {{
    border: none;
    background: transparent;
}}

Input:focus {{
    border: none;
}}

.title {{
    color: {UI["primary"]};
    text-style: bold;
}}

.logo {{
    color: {UI["primary"]};
    text-style: bold;
}}

.tagline {{
    color: {UI["secondary"]};
}}

.muted {{
    color: {UI["muted"]};
}}

.command {{
    color: {UI["secondary"]};
}}

.agent {{
    color: {UI["accent"]};
}}

.warning {{
    color: {UI["warning"]};
}}

.danger {{
    color: {UI["danger"]};
}}

#status {{
    dock: bottom;
}}
"""


# ============================================================
# LOGO
# ============================================================

LOGO = r"""
███╗   ███╗███████╗████████╗ █████╗ ███╗   ███╗ ██████╗ ██████╗ ██████╗ ██╗  ██╗
████╗ ████║██╔════╝╚══██╔══╝██╔══██╗████╗ ████║██╔═══██╗██╔══██╗██╔══██╗██║  ██║
██╔████╔██║█████╗     ██║   ███████║██╔████╔██║██║   ██║██████╔╝██████╔╝███████║
██║╚██╔╝██║██╔══╝     ██║   ██╔══██║██║╚██╔╝██║██║   ██║██╔══██╗██╔═══╝ ██╔══██║
██║ ╚═╝ ██║███████╗   ██║   ██║  ██║██║ ╚═╝ ██║╚██████╔╝██║  ██║██║     ██║  ██║
╚═╝     ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝     ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═╝     ╚═╝  ╚═╝
"""


# ============================================================
# CLI APPLICATION
# ============================================================

class MetamorphCLI(App):

    TITLE = APP["name"]

    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit"),
    ]

    AGENT_REGISTERY = {
        "websearch": WebSearch_agent(),
    }
    CSS = CSS

    def compose(self) -> ComposeResult:

        # ----------------------------------------------------
        # TOP SECTION
        # ----------------------------------------------------

        with Horizontal(id="top"):

            yield Static(
                f"[bold cyan]{LOGO}[/bold cyan]\n\n"
                f"[{UI['primary']}]"
                f"{APP['tagline']}"
                f"[/]",
                id="logo"
            )

            workspace = Path.cwd()

            yield Static(
                f"[bold cyan]ⓘ SESSION INFO[/]\n\n"
                f"📁 Workspace   {workspace}\n"
                f"🏷 Version     {APP['version']}\n"
                f"🐍 Python      {platform.python_version()}\n"
                f"💻 Platform    {platform.system()}\n",
                id="session"
            )

        # ----------------------------------------------------
        # WELCOME
        # ----------------------------------------------------

        yield Static(
            f"[bold green]{WELCOME['title']}[/]\n\n"
            f"{WELCOME['description']}\n\n"
            f"💡 [{UI['secondary']}]{WELCOME['agents_hint']}[/]\n"
            f"🚪 [{UI['danger']}]{WELCOME['exit_hint']}[/]",
            id="welcome"
        )

        # ----------------------------------------------------
        # COMMANDS
        # ----------------------------------------------------

        yield Static(
            self.command_panel(),
            id="commands"
        )

        # Permanent agent response
        yield RichLog(
            id="output",
            markup=True,
            highlight=True
        )

        # Agent activity / working status
        yield RichLog(
            id="activity",
            markup=True,
            highlight=True
        )

        # ----------------------------------------------------
        # INPUT
        # ----------------------------------------------------

        with Horizontal(id="input-area"):

            yield Input(
                placeholder="Ask your agent something...",
                id="prompt"
            )

    # ========================================================
    # COMMAND PANEL
    # ========================================================

    def command_panel(self):

        return (
            f"[bold cyan]▣ AVAILABLE COMMANDS[/]\n\n"

            f"[bold green]/agents[/]   "
            f"[dim]│[/]   {COMMANDS['agents']}\n"

            f"[bold cyan]/help[/]     "
            f"[dim]│[/]   {COMMANDS['help']}\n"

            f"[bold yellow]/clear[/]    "
            f"[dim]│[/]   {COMMANDS['clear']}\n"

            f"[bold red]/exit[/]     "
            f"[dim]│[/]   {COMMANDS['exit']}"
        )

    # ========================================================
    # INPUT HANDLER
    # ========================================================

    def on_input_submitted(self, event: Input.Submitted):

        command = event.value.strip()

        event.input.value = ""

        if not command:
            return

        if command == "/exit":
            self.exit()

        elif command == "/clear":
            self.clear_screen()

        elif command == "/help":
            self.notify(
                "Available commands:\n /agents\n /help\n /clear\n /exit"
            )

        elif command == "/agents":
            self.show_agents()

        else:
            self.handle_agent_request(command)

    # ========================================================
    # COMMANDS
    # ========================================================

    def activity(self, message: str):
        log = self.query_one("#activity", RichLog)
        log.write(message)

    def show_status(self, message):
        console = self.query_one("#console", RichLog)
        console.clear()
        console.write(message)

    def clear_activity(self):
        log = self.query_one("#activity", RichLog)
        log.clear()

    def clear_screen(self):
        self.notify("Terminal cleared.")

    def show_agents(self):

        agents = "\n".join(
            f"🤖 /{name:<12} {description}"
            for name, description in AGENTS.items()
        )

        self.notify(agents)

    @work
    async def agent_run(self, agent, prompt):
        
        try:
            activity = self.query_one("#activity", RichLog)
            output = self.query_one("#output", RichLog)

            activity.clear()

            activity.write("[cyan]🤖 /websearch is working...[/]")
            activity.write("[yellow]🔎 Searching the web...[/]")

            result = await agent.ainvoke({"messages" : [{'role' : 'user', 'content' : prompt}]})

            activity.write("[green]✓ Search completed[/]")
            activity.write("[cyan]✨ Preparing response...[/]")

            response = result["messages"][-1]
            if isinstance(response.content, str):
                text = response.content
            else:
                text = response.content[-1]["text"]
            # THIS is what puts the answer in the response box
            output.write(text)

            activity.write("[green]✓ Done[/]")

        except Exception as e:
            output = self.query_one("#output", RichLog)
            output.write(f"[red]Agent Error:[/] {e}")

    def handle_agent_request(self, message):

        parts = message.split(maxsplit=1)

        command = parts[0][1:]
        prompt = parts[1] if len(parts) > 1 else ""

        agent = self.AGENT_REGISTERY.get(command)

        if agent is None:
            self.notify(
                f"[red]Unknown agent:[/] /{command}"
            )
            return

        if not prompt:
            self.notify(
                f"Usage: /{command} <request>"
            )
            return

        self.notify(
            f"[cyan]🤖 /{command} is working...[/]"
        )

        self.agent_run(agent, prompt)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    MetamorphCLI().run()