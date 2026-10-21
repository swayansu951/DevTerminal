import tomllib
import threading
import time
from datetime import datetime
from langgraph.types import Command
from uuid import uuid4
from pathlib import Path
from textual import work, on
from rich.panel import Panel
from rich.markdown import Markdown
from textual.binding import Binding
from src.memory.database import get_db
from rich.markup import escape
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
        border-left: solid #6b3f32;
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
        self.id = f"cli_{uuid4()}"
        self.config = {"configurable" : {"thread_id" : self.id}, "recursion_limit" : 75}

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

        # the CLI is divided into 2 parts horizontal and vertical.
        # so we will divide the horizontal line with 3 separate part, left, middle and right part.
        # in the 1st left part we will add the welcome and logo and in the middle some basic info and key start with commands and in the right most part we have the help commands or can add any other info too. 
        with Horizontal(id="welcome-panel"):

            with Vertical(id="welcome-left"):

                yield Static(
                    "[bold #ff6b35]Welcome back![/]\n\n"
                    """ [#ff6b35]
                    █▀▄  █▀▀ █ █   ▄▀▀ █   █
                    █▄▀  ██▄ ▀▄▀   ▀▄▄ ██▄ █

                """
                    "[dim]-by Metamorph[/]",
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

    def progress_no_thread(self, message, style="yellow"):
        self.set_status(message, style)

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

        self.progress("🚀 Starting agent...", "yellow")

        wa_config = {
            "recursion_limit" : 95,
        }

        try:
            start = datetime.now()
            # lets see what happens....
            async for event in agent.astream_events({"messages": [{"role": "user", "content": prompt}]}, config = wa_config):

                if event["event"] == "on_chain_start":
                    self.progress(f"[+] Processing... ", "yellow")

                elif event['event'] == "on_chat_model_start":
                    self.progress(f"[+] Getting things up...", "yellow")        

                elif event["event"] == "on_tool_start":
                    tool_name = event["name"]
                    self.progress(f"[+] Calling tool: {tool_name}", "magenta")

                elif event["event"] == "on_tool_end":
                    self.progress(f"[+] Finished tool use..", "green")

                elif event["event"] == "on_chain_end":
                    self.progress("[+] Preparing notes...", "green")
                    output = event.get("data", {}).get("output")
                    if isinstance(output, dict) and "messages" in output:
                        response = output

            end = datetime.now()

            if response:
                result = response['messages'][-1]
                text = result.content[-1]['text']
            self.temp_memory.append({"ai_message" : f"Took total time: {end-start}\n{text}", 'user_message' : prompt})
            # MemoryDB.memory_checkpoint(self, self.temp_memory)

            self.call_from_thread(self.set_status, "Completed", "green")
            self.call_from_thread(self.append_output, f"\n\nTook total time: {end-start}\n{text}", "white")

        except Exception as e:
            self.call_from_thread(self.set_status, "Failed", "red")
            self.call_from_thread(self.append_output, f"\n[red]Agent Error:[/] {e}", "red")

    @work(thread=True)
    async def ppt_agent_run(self, agent, prompt):

        self.progress("🚀 Starting agent...", "yellow")

        pa_config = {
            "recursion_limit" : 95,
        }

        try:
            start = datetime.now()
            # lets see what happens....
            async for event in agent.astream_events({"messages": [{"role": "user", "content": prompt}]}, config=pa_config):
  
                if event["event"] == "on_chain_start":
                    self.progress(f"[+] Processing... ", "yellow")

                elif event['event'] == "on_chat_model_start":
                    self.progress(f"[+] Getting things up...", "cyan")        

                elif event["event"] == "on_tool_start":
                    tool_name = event["name"]
                    self.progress(f"[+] Calling tool: {tool_name}", "magenta")

                elif event["event"] == "on_tool_end":
                    self.progress(f"[+] Finished tool use..", "green")

                elif event["event"] == "on_chain_end":
                    self.progress("[+] Preparing notes...", "green")
                    output = event.get("data", {}).get("output")
                    if isinstance(output, dict) and "messages" in output:
                        response = output

            end = datetime.now()
            if response:
                result = response['messages'][-1]
                text = result.content[-1]['text']
                
            self.temp_memory.append({"ai_message" : text, 'user_message' : prompt})
            # MemoryDB.memory_checkpoint(self, self.temp_memory)

            self.call_from_thread(self.set_status, "Completed", "green")
            self.call_from_thread(self.append_output, f"\n\nTook total time: {end-start}\n{text}", "white")

        except Exception as e:
            self.call_from_thread(self.set_status, "Failed", "red")
            self.call_from_thread(self.append_output, f"\n[red]Agent Error:[/] {e}", "red")
    
    @work(thread=True)
    async def codefixer_agent(self, agent, prompt):

        self.user_decision = threading.Event()
        self.approval_result = None
        self.user_feedback = ""
        response = None

        self.progress_no_thread("[+] Starting agent...", "cyan")
        time.sleep(1.4)
        
        try:
            self.progress_no_thread("[+] Processing...", "yellow")
            
            start = datetime.now()
            results = await agent.ainvoke({"messages": [{"role": "user", "content": prompt}]}, config=self.config)

            while True:

                interrupts = getattr(results, "interrupts", None)
                if not interrupts:
                    if isinstance(results, dict):
                        interrupts = results.get("__interrupt__")

                if not interrupts:
                    self.call_from_thread(self.progress_no_thread, "Error on interrupts", "red")
                    break

                # HUman in the loop here..
                # get the interrupt payload
                interrupt = interrupts[0]

                if hasattr(interrupt, "value"):
                    interrupt_value = interrupt.value

                else:
                    interrupt_value = interrupt

                # action required
                action_request = interrupt_value.get("action_requests", [])

                if not action_request:
                    self.call_from_thread(self.progress_no_thread, "[-] Error on action request", "red")

                action = action_request[0]

                tool_name = action.get("name", action.get("action", "unknown"))
                tool_args = action.get("args", {})

                self.progress_no_thread(f"[+] Tool call.. {tool_name}", "green")
                # ui friendly text...str()
                ui_text = str(tool_args)
                self.call_from_thread(self.show_proposed_changes_in_ui, ui_text)
                self.call_from_thread(self.set_status, "[?] Awaited for Human Approval..", "yellow")

                self.user_decision.clear()
                self.user_decision.wait()

                if self.approval_result == "accept":
                    self.progress_no_thread("[+] Accepted by the user..", "green")
                    decision = {
                        "type" : "approve",
                    }

                elif self.approval_result == "reject":
                    self.progress_no_thread("[-] Rejected by the user..", "green")
                    decision = {
                        "type" : "reject",
                        "message" : self.user_feedback or "Rejected by the user"
                    }

                # Reume the human in the loop here..
                results = await agent.ainvoke(Command(resume={
                                            "decisions" : [decision]
                                        }), 
                                        config = self.config
                                        ) 

                self.progress_no_thread("[+] Text gathering...", 'yellow')

            message = None
            if hasattr(results, "value"):
                results = results.value
            if isinstance(results, dict) and "messages" in results:
                message = results["messages"]

            elif hasattr(results, "messages"):
                message = results.messages

            elif not message:
                self.call_from_thread(self.set_status, "Error during compiling message from HIIL", "red")

            final_message = message[-1]
            if isinstance(final_message, dict):
                content = final_message.get("content", "")
            else:
                content = final_message.content

            # [+] Testing..
            if not content:
                self.set_status("[-] Failed to get content", 'red')
                return 

            if isinstance(content, list):
                text = "\n".join(
                    block.get("text", "")
                    for block in content
                    if isinstance(block, dict) and block.get("text")
                )
            else:
                text = str(content)

            self.progress_no_thread("[+] Preparing food now...", 'white')
            end = datetime.now()

            self.temp_memory.append({"ai_message" : text , "user_message" : prompt})

            # MemoryDB.memory_checkpoint(self, self.temp_memory)

            self.call_from_thread(self.set_status, "Completed", "green")
            self.call_from_thread(self.append_output, f"\n\nTook total time: {end-start}\n{text}", "white")

        except Exception as e:
            self.call_from_thread(self.set_status, "Failed", "red")
            self.call_from_thread(self.append_output, f"\n[-] Agent Error: {e}", "red")

    def show_proposed_changes_in_ui(self, code_text: str) -> None:

        preview = self.query_one(
            "#code_preview_area",
            TextArea
        )

        preview.load_text(code_text)

        approval_row = self.query_one("#approval_box")

        approval_row.styles.display = "block"

    # code fixer buttons...
    @on(Button.Pressed, "#btn_accept")
    def handle_accept(self) -> None:

        if hasattr(self, "user_decision"):

            self.approval_result = "accept"

            self.query_one("#approval_box").styles.display = "none"

            self.user_decision.set()
    
    @on(Button.Pressed, "#btn_reject")
    def handle_reject(self) -> None:

        if hasattr(self, "user_decision"):

            self.approval_result = "reject"

            self.query_one("#approval_box").styles.display = "none"

            self.user_decision.set()

    @work(thread=True)
    async def easy_agent_run(self, agent, prompt):

        self.progress("[+] Starting agent...", "yellow")

        try:
            start = datetime.now()

            # lets see what happens....
            async for event in agent.astream_events({"messages": [{"role": "user", "content": prompt}]}):

                if event["event"] == "on_chain_start":
                    self.progress(f"[+] Processing... ", "yellow")

                elif event['event'] == "on_chat_model_start":
                    self.progress(f"[+] Getting things up...", "cyan")        

                elif event["event"] == "on_tool_start":
                    tool_name = event["name"]
                    self.progress(f"[+] Calling tool: {tool_name}", "magenta")

                elif event["event"] == "on_tool_end":
                    self.progress(f"[+] Finished tool use..", "green")

                elif event["event"] == "on_chain_end":
                    self.progress("[+] Preparing notes...", "green")
                    output = event.get("data", {}).get("output")
                    if isinstance(output, dict) and "messages" in output:
                        response = output

            end = datetime.now()
            if response:
                result = response['messages'][-1]
                text = result.content[-1]['text']
                
            self.temp_memory.append({"ai_message" : text, 'user_message' : prompt})
            # MemoryDB.memory_checkpoint(self, self.temp_memory)

            self.call_from_thread(self.set_status, "Completed", "green")
            self.call_from_thread(self.append_output, f"\n\nTook total time: {end-start}\n{text}", "cyan")

        except Exception as e:
            self.call_from_thread(self.set_status, "Failed", "red")
            self.call_from_thread(self.append_output, f"\n\n[red]Agent Error:[/] {e}", "red")


    async def handle_request(self, message:str):

        if not message:
            return "Error: no command provided"
        
        parts = message.split(maxsplit=1)

        token = parts[0]
        prompt = parts[1] if len(parts) > 1 else ""

        # handles if there is any use of specific agents or not if not then show error (in future add command line pormpts to run)
        # if used '?' then use the easy agent to perform the basic task like websearch (later add read functions only no write)
        if token.startswith("?"):
            easy_agent = self.AGENT_REGISTERY.get("easy_agent")
            if token != "?":
                # If there's extra text attached to ?, e.g. "? query" or "?query"
                extra = token[1:].strip()
                if extra:
                    prompt = f"{extra} {prompt}".strip()
            self.easy_agent_run(easy_agent, prompt)
            self.notify("[yellow]🤖 /easy_agent is working...[/]")
            return

        # catch if any unknown prefix is used..
        if not token.startswith("/"):
            self.notify(f"[red]Malformed input:[/] {message}. Commands must start with / or ?")
            return

        command = token[1:]

        # command to the specific thing according to the prefix used 
        # all the agents are must start with '/' and after initializing the agent we must add input/prompt else catches error..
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

        agent = self.AGENT_REGISTERY.get(command)

        if agent is None:
            self.notify(f"[red]Unknown agent/command:[/] /{command}")
            return
        
        if not prompt and command in ["websearch", "codefixer", "ppt"]:
            self.notify(f"Usage: /{command} <request>")
            return
        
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

        # elif parts[0].startswith("?"):
        #     self.easy_agent_run(self.AGENT_REGISTERY.get("easy_agent"), prompt)
        #     self.notify(
        #             f"[yellow]🤖 /easy_agent is working...[/]"
        #         )
            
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