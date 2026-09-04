import tomllib
import asyncio
from pathlib import Path
from textual import work, on
from rich.panel import Panel
from rich.markdown import Markdown
from textual.binding import Binding
from src.memory.database import get_db
from src.memory.memory_db import MemoryDB
from textual.app import App, ComposeResult
from src.agents.pptAgent.ppt_agent import PPT_AGENT
from src.agents.EasyAgent.easy_agent import easy_worker
from src.agents.CodeFixerAgent.code_fixer import codefixer
from textual.containers import Container, Horizontal, Vertical
from src.agents.websearch_agent.websearch import WebSearch_agent
from textual.widgets import Header, Footer, Static, Input, RichLog, TextArea, Button


CONFIG_PATH = Path(__file__).parent / "config.toml"


with open(CONFIG_PATH, "rb") as f:
    CONFIG = tomllib.load(f)

COMMANDS = CONFIG["commands"]
APP = CONFIG["app"]
AGENTS = CONFIG["agents"]

CSS = """
    Screen {
        background: #17191d;
        color: #FFD700;
    }

    /* ============================================================
    MAIN WELCOME PANEL
    ============================================================ */
    #logo {
        text-wrap: wrap;
        overflow: hidden;
    }
    #welcome-panel {
        height: 13;
        border: round #6b3f32;
        padding: 1 2;
    }

    #welcome-left {
        width: 40%;
        border-right: solid #6b3f32;
        padding-right: 2;
    }

    #welcome-right {
        width: 30%;
        padding-left: 2;
    }
    #commands {
        width: 30%;
        padding-left: 2;
    }
    #welcome {
        height: 8;
        content-align: center middle;
        text-align: center;
    }

    #model-info {
        height: 2;
        content-align: center middle;
    }

    .section-title {
        color: #ff6b35;
        text-style: bold;
    }
    #cmds {
        height: 1fr;
        margin-top: 1;
    }
    #tips {
        height: 3;
        margin-top: 1;
    }

    #recent {
        margin-top: 1;
    }

    /* ============================================================
    RESPONSE AREA
    ============================================================ */
    #approval_box {
        display: none;
        height: 15;
        background: $panel;
        border: round $primary;
        layout: horizontal;
        padding: 1 2;
    }

    #lbl_proposal {
        width: auto;
        height: 100%;
        content-align: center middle;
        margin-right: 2;
        text-style: bold;
    }

    #code_preview_area {
        width: 1fr;
        height: 100%;
    }

    #approval_actions {
        width: 18;
        height: 100%;
        layout: vertical;
        align: center middle;
        margin-left: 2;
    }

    #btn_accept,
    #btn_reject {
        width: 100%;
        margin-bottom: 1;
    }

    #output {
        height: 1fr;

        border: none;

        padding: 1 2;

        background: #17191d;

        scrollbar-background: #17191d;
        scrollbar-color: #44484f;
    }

    /* ============================================================
    STATUS MESSAGE
    ============================================================ */

    #status-message {
        height: 2;

        padding-left: 1;

        color: #858990;
    }

    /* ============================================================
    INPUT
    ============================================================ */

    #input-row {
        height: 3;

        border-top: solid #45484e;
        border-bottom: solid #45484e;

        padding: 0 1;
    }

    #prompt-symbol {
        width: 2;

        color: #FFD700;

        content-align: center middle;
    }

    #prompt {
        width: 1fr;

        border: none;

        background: transparent;

        color: #FFD700;
    }

    Input:focus {
        border: none;
    }

    /* ============================================================
    FOOTER
    ============================================================ */

    #footer {
        height: 2;

        padding-left: 1;

        color: #777b82;
    }
    """

class CliTest(App):
    # ============================================================
    # CONFIGURATION
    # ============================================================
    
    def __init__(self, driver_class = None, css_path = None, watch_css = False, ansi_color = None):
        super().__init__(driver_class, css_path, watch_css, ansi_color)
        self.temp_memory = []
        self.config = {"configurable" : {"thread_id" : "always_1"}}

    TITLE = APP["name"]
    BINDINGS = [
            Binding("ctrl+c", "quit", "Quit"),
        ]

    AGENT_REGISTERY = {
            "websearch": WebSearch_agent(),
            "ppt" : PPT_AGENT(),
            "easy_agent" : easy_worker(),
            "codefixer" : codefixer.CodeFixer_agent(),
        }
    CSS = CSS

    # to be implemented (for now its a option to me)...
    BINDINGS = [ 
        Binding("ctrl+c", "quit", "Quit"),
        Binding("ctrl+enter", "accept_changes", "Accept"),
        Binding("escape", "reject_changes", "Reject"),
    ]

    def compose(self) -> ComposeResult:

        # ========================================================
        # HEADER / WELCOME
        # ========================================================

        with Horizontal(id="welcome-panel"):

            with Vertical(id="welcome-left"):

                yield Static(
                    "[bold #ff6b35]Welcome back![/]\n\n"
                    """ [#ff6b35]
               .---.   .----.  .       .   .----.  .        .-----  
               :|||:   :|   :  :|     |:   :|   :  :|       :  |   :  
               :|  :   :|---:  :|     |:   :|      :|       :  |---|  
               :|||:   :|   :   :\   /:    :|   :  :|       :  |   :  
               '---'   '----'    '---'     '----'  '-----'  '-----' 


                """
                    "[dim]MetamorphCLI[/]",
                    id="welcome"
                )

                # yield Static(
                #     f"[dim]{APP['tagline']}[/]",
                #     id="model-info"
                # )

            with Vertical(id="welcome-right"):

                yield Static(
                    "[bold #ff6b35]Tips for getting started[/]",
                    classes="section-title"
                )

                yield Static(
                    "[dim]Run ? <task> for testing "
                    "instruction file.[/]",
                    id="tips"
                )

                yield Static(
                    "[bold #ff6b35]Recent activity[/]\n\n"
                    "[dim]No recent activity[/]",
                    id="recent"
                )
            with Vertical(id="commands"):
                yield Static(
                    self.command_panel(),
                    id="cmds"
                )

        # code fixer layout for accept and reject...
        with Horizontal(id="approval_box"):
            yield Static(
                "Proposed Code Changes:",
                id="lbl_proposal"
            )
            yield TextArea(
                id="code_preview_area",
                read_only=True
            )
            with Vertical(id="approval_actions"):
                yield Button(
                    "Accept Changes",
                    variant="success",
                    id="btn_accept"
                )
                yield Button(
                    "Reject Changes",
                    variant="error",
                    id="btn_reject"
                )
        # ========================================================
        # ACTIVITY / RESPONSE
        # ========================================================    

        yield Static(
            "[yellow]Waiting for a task...[/]",
            id="status"
        )
    
        yield RichLog(
            id="output",
            markup=True,
            wrap=True,
            highlight=True,
        )

        # ========================================================
        # STATUS
        # ========================================================

        # yield Static(
        #     "✦ storage mode is now available · "
        #     "[#ff6b35]/saveP[/] to store",
        #     id="status-message"
        # )

        # ========================================================
        # INPUT
        # ========================================================

        with Horizontal(id="input-row"):

            yield Static(
                ">",
                id="prompt-symbol"
            )

            yield Input(
                placeholder="Ask your agent something...",
                id="prompt"
            )

    # ========================================================
    # COMMAND PANEL
    # ========================================================
    
        # ========================================================
        # FOOTER
        # ========================================================

        yield Static(
            "[dim]? for shortcuts[/]",
            id="footer"
        )

    def command_panel(self):

        return (
            f"[bold yellow][+] Get Started With..[/]\n\n"

            # f"[grey]/agents[/]   "
            # f"[dim]│[/]   {COMMANDS['agents']}\n"

            f"[grey]/help[/]     "
            f"[dim]│[/]   {COMMANDS['help']}\n"

            f"[grey]/clear[/]    "
            f"[dim]│[/]   {COMMANDS['clear']}\n"

            f"[grey]/exit[/]     "
            f"[dim]│[/]   {COMMANDS['exit']}"
        )
        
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
                    "Available commands:\n /agents\n /saveP : permanent save\n /saveT : temporary save\n /deleteP : delete permanent saves\n /showDB : show the content in db",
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
            self.call_from_thread(self.append_output, f"\n\n{text}", "white")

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
            self.call_from_thread(self.append_output, f"\n\n{text}", "white")

        except Exception as e:
            self.call_from_thread(self.set_status, "Failed", "red")
            self.call_from_thread(self.append_output, f"\n[red]Agent Error:[/] {e}", "red")
    
    @work(thread=True)
    async def codefixer_agent(self, agent, prompt):

        self.user_decision = asyncio.Event()
        self.approval_result = None
        self.user_feedback = ""

        try:
            async for event in agent.astream_events({"messages": [{"role": "user", "content": prompt}]}, config=self.config):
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
        # [+] Testing..
            if response:
                result = response['messages'][-1]
                text = result.content[-1]['text']
                # here i added human in the loop [ testing ]
                self.call_from_thread(self.set_status, "Awaited for Human Approval..", "yellow")

                self.progress("Waiting for approval..", "white")
                # as its a worker thread it should be the call from thread to manipulate the ui..
                self.call_from_thread(
                    self.show_proposed_changes_in_ui,
                    text
                )
                await self.user_decision.wait()

                if self.approval_result == "reject":
                    self.call_from_thread(self.set_status, "Rejected", "red")
                    self.call_from_thread(self.append_output, f"\n[red]Changes Rejected by User.[/]\nFeedback: {self.user_feedback}", "red")
                    
                    # recursively fix or exit early. 
                    # to automatically try fixing it with the feedback
                    return await self.codefixer_agent(agent, f"{prompt}\n\nUser rejected previous attempt because: {self.user_feedback}")
                    # return 

            self.call_from_thread(self.append_output, "\n[green]Changes Approved![/]", "green")
  
            self.temp_memory.append({"ai_message" : text, 'user_message' : prompt})
            # MemoryDB.memory_checkpoint(self, self.temp_memory)

            self.call_from_thread(self.set_status, "Completed", "green")
            self.call_from_thread(self.append_output, f"\n\n{text}", "white")

        except Exception as e:
            self.call_from_thread(self.set_status, "Failed", "red")
            self.call_from_thread(self.append_output, f"\n[red]Agent Error:[/] {e}", "red")

    def show_proposed_changes_in_ui(self, code_text: str) -> None:
        """Populates code text and reveals the horizontal bar."""
        # 1. Update the code text inside the box
        preview = self.query_one("#code_preview_area", TextArea)
        preview.load_text(code_text)
        
        # 2. Reveal the entire horizontal container row
        approval_row = self.query_one("#approval_box")
        approval_row.styles.display = "block"

    # code fixer buttons...
    @on(Button.Pressed, "#btn_accept")
    def handle_accept(self) -> None:
        if hasattr(self, "user_decision"):
            self.approval_result = "accept"
            self.user_decision.set()
            
            # Hide the box immediately after selection
            box = self.query_one("#approval_box").styles.display = "none"
  
    @on(Button.Pressed, "#btn_reject")
    def handle_reject(self) -> None:
        if hasattr(self, "user_decision"):
            self.approval_result = "reject"
            self.user_decision.set()
            
            # Hide the box immediately after selection
            self.query_one("#approval_box").styles.display = "none"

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
        
        elif command == "deleteP": # kama dauni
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

        if command == "codefixer":
            self.codefixer_agent(agent, prompt)
            self.notify(
                f"[yellow]🤖 /{command} is working...[/]"
            )
        if command == "ppt":
            self.ppt_agent_run(agent, prompt)
            self.notify(
                        f"[yellow]🤖 /{command} is working...[/]"
                    )

        elif parts[0].startswith("?"):
            self.easy_agent_run(self.AGENT_REGISTERY.get("easy_agent"), prompt)
            self.notify(
                    f"[yellow]🤖 /easy_agent is working...[/]"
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
    CliTest().run()