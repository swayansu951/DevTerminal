from pathlib import Path
import platform
import tomllib
import asyncio
from ..memory.database import get_db
from ..memory.memory_db import MemoryDB
from .agents.EasyAgent.easy_agent import easy_worker
from .agents.pptAgent.ppt_agent import PPT_AGENT
from .agents.websearch_agent.websearch import WebSearch_agent
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Static, Input, RichLog
from rich.markdown import Markdown
from rich.panel import Panel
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

#status {{
    height: 3;
    margin-top: 1;
    border: round {UI["secondary"]};
    padding: 0 1;
    color: {UI["secondary"]};
    content-align: center middle;
}}

#output {{
    height: 30;
    margin-top: 1;
    border: round #00ffff;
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
    def __init__(self, driver_class = None, css_path = None, watch_css = False, ansi_color = None):
        super().__init__(driver_class, css_path, watch_css, ansi_color)
        self.temp_memory = []

    TITLE = APP["name"]

    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit"),
    ]

    AGENT_REGISTERY = {
        "websearch": WebSearch_agent(),
        "ppt" : PPT_AGENT(),
        "easy_agent" : easy_worker(),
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

        yield Static(
            "[yellow]Waiting for a task...[/]",
            id="status"
        )

        # Permanent agent response
        yield RichLog(
            id="output",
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
                "Available commands:\n /agents\n /help\n /clear\n /exit\n /saveP : permanent save\n /saveT : temporary save\n /deleteP : delete permanent saves\n /showDB : show the content in db",
                timeout=20
            )

        elif command == "/agents":
            self.show_agents()

        else:
            self.run_worker(self.handle_request(command))

    # ========================================================
    # COMMANDS
    # ========================================================

    
    def progress(self, message, style="yellow"):
        self.call_from_thread(self.set_status, message, style)

    def set_status(self, message: str, style: str = "yellow"):
        status = self.query_one("#status", Static)
        status.update(f"[{style}]{message}[/]")

    def append_output(self, message: str, style: str = "white"):
        output = self.query_one("#output", RichLog)
        md = Markdown(message)
        panel = Panel(md, style=style)
        output.write(panel)

    def show_status(self, message):
        self.set_status(message, "cyan")

    def clear_screen(self):
        output = self.query_one("#output", RichLog)
        output.clear()
        self.set_status("Waiting for a task...", "yellow")
        self.notify("Terminal cleared.")

    def show_agents(self):

        agents = "\n".join(
            f"🤖 /{name:<12} {description}"
            for name, description in AGENTS.items()
        )

        self.notify("\n" + agents, timeout=10)

    @work(thread=True)
    async def agent_run(self, agent, prompt):

        try:
            # lets see what happens....
            async for event in agent.astream_events({"messages": [{"role": "user", "content": prompt}]}):
                if event["event"] == "on_chain_start":
                    self.progress("Processing...", "yellow")

                elif event['event'] == "on_llm_start":
                    self.progress("Getting things up...", "cyan")        

                elif event["event"] == "on_tool_start":
                    tool_name = event["name"]
                    self.progress(f"Calling tool: {tool_name}", "magenta")

                elif event["event"] == "on_chain_end":
                    self.progress("Preparing notes...", "green")
                    response = event["data"]["output"]

            if response:
                result = response['messages'][-1]
                text = result.content[-1]['text']

            self.temp_memory.append({"ai_message" : text, 'user_message' : prompt})
            # MemoryDB.memory_checkpoint(self, self.temp_memory)

            self.call_from_thread(self.set_status, "Completed", "green")
            self.call_from_thread(self.append_output, f"\n\n{text}", "cyan")

        except Exception as e:
            self.call_from_thread(self.set_status, "Failed", "red")
            self.call_from_thread(self.append_output, f"\n[red]Agent Error:[/] {e}", "red")

    @work(thread=True)
    async def ppt_agent_run(self, agent, prompt):

        try:
            # lets see what happens....
            async for event in agent.astream_events({"messages": [{"role": "user", "content": prompt}]}):
                if event["event"] == "on_chain_start":
                    self.progress("Processing...", "yellow")

                elif event['event'] == "on_llm_start":
                    self.progress("Getting things up...", "cyan")        

                elif event["event"] == "on_tool_start":
                    tool_name = event["name"]
                    self.progress(f"Calling tool: {tool_name}", "magenta")

                elif event["event"] == "on_chain_end":
                    self.progress("Preparing notes...", "green")
                    response = event["data"]["output"]

            if response:
                result = response['messages'][-1]
                text = result.content[-1]['text']
                
            self.temp_memory.append({"ai_message" : text, 'user_message' : prompt})
            # MemoryDB.memory_checkpoint(self, self.temp_memory)

            self.call_from_thread(self.set_status, "Completed", "green")
            self.call_from_thread(self.append_output, f"\n\n{text}", "cyan")

        except Exception as e:
            self.call_from_thread(self.set_status, "Failed", "red")
            self.call_from_thread(self.append_output, f"\n[red]Agent Error:[/] {e}", "red")
    
    @work(thread=True)
    async def easy_agent_run(self, agent, prompt):

        try:
            # lets see what happens....
            async for event in agent.astream_events({"messages": [{"role": "user", "content": prompt}]}):
                if event["event"] == "on_chain_start":
                    self.progress("Processing...", "yellow")

                elif event['event'] == "on_llm_start":
                    self.progress("Getting things up...", "cyan")        

                elif event["event"] == "on_tool_start":
                    tool_name = event["name"]
                    self.progress(f"Calling tool: {tool_name}", "magenta")

                elif event["event"] == "on_chain_end":
                    self.progress("Preparing notes...", "green")
                    response = event["data"]["output"]

            if response:
                result = response['messages'][-1]
                text = result.content[-1]['text']
                
            self.temp_memory.append({"ai_message" : text, 'user_message' : prompt})
            # MemoryDB.memory_checkpoint(self, self.temp_memory)

            self.call_from_thread(self.set_status, "Completed", "green")
            self.call_from_thread(self.append_output, f"\n\n{text}", "cyan")

        except Exception as e:
            self.call_from_thread(self.set_status, "Failed", "red")
            self.call_from_thread(self.append_output, f"\n\n[red]Agent Error:[/] {e}", "red")


    async def handle_request(self, message:str):

        parts = message.split(maxsplit=1)

        command = parts[0][1:]
        prompt = parts[1] if len(parts) > 1 else ""

        agent = self.AGENT_REGISTERY.get(command)

        if command == "saveP": # list of dict in return..
            if self.temp_memory:
                try:
                    async for session in get_db():
                        db = MemoryDB(session)
                        last_message = self.temp_memory[-1]
                        await db.Save_Memory(last_message)
                        self.notify("saved to database!")
                        break
                except Exception as e:
                    self.notify(f"Error : {str(e)}")
            else:
                self.notify("No prompt yet..")
            return
        
        elif command == "deleteP":
            if self.temp_memory:
                async for session in get_db():
                    db = MemoryDB(session)
                    await db.Delete_Memory()
                    self.notify("database content deleted!")
                    break
            else:
                self.notify("NO history to delete")
            return 

        elif command == "showDB":
            pass

        if command == "websearch":
            self.agent_run(agent, prompt)
            self.notify(
                f"[cyan]🤖 /{command} is working...[/]"
            )

        if command == "ppt":
            self.ppt_agent_run(agent, prompt)
            self.notify(
                        f"[cyan]🤖 /{command} is working...[/]"
                    )

        elif parts[0].startswith("?"):
            self.easy_agent_run(self.AGENT_REGISTERY.get("easy_agent"), prompt)
            self.notify(
                    f"[cyan]🤖 /easy_agent is working...[/]"
                )
            
        elif agent is None:
            self.notify(
                f"[red]Unknown agent:[/] /{command}"
            )
            return
        
        if not prompt:
            self.notify(
                f"Usage: /{command} <request>"
            )
            return
        


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    MetamorphCLI().run()