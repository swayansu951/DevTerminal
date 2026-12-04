# DevTerminal

![Go](https://shields.io)
![Python](https://shields.io)

![CLI](https://shields.io)
![Terminal](https://shields.io)

![SQL](https://shields.io)
![PostgreSQL](https://shields.io)
![SQLite](https://shields.io)

![GitHub Stars](https://shields.io)
![Last Commit](https://shields.io)

### How to use it?

- For normal day to day task, queries use '? ' with a space for more convinient manner.
- For more specefic task use the respective agent the basis are : /websearch, /ppt, /self-heal, /code(this will be changed to 'watcher')
- All the outputs will be saved in the output folder, cross check whether you have created the folder else no such issue.
- If you want you can create your own agent with your own set of rules and task to performe.

### Architecture

```md
devCLI/
    |------- images/
    |------- input/
    |------- output/
    |------- src/
                |------ agent_tools/
                |           |-------- skills/ 
                |           |            | ...all_the_skills_here...
                |           |-------- carryout.md
                |           |-------- CodeFixer_tools.py
                |           |-------- easy_tools.py
                |           |-------- ppt_tools.py
                |           |-------- websearch_tools.py
                |------- agents/
                |           |-------- CodeFixerAgent/
                |           |               |------ code_fixer.py
                |           |-------- EasyAgent/
                |           |           |------- easy_agent.py
                |           |-------- pptAgent/
                |           |           |------- ppt_agent.py
                |           |-------- websearch_agent/
                |                       |------- websearch.py
                |------ CLI/
                |         |-------- cli3.py (whole cli interface)
                |         |-------- config3.toml   
                |         
                |------ memory/
                |           |------ config.py
                |           |------ database.py
                |           |------ memory_db.py
                |           |------ sqldb.py
                |
                |------ sandbox/... (testing)
                |
                |------ ModelNPrompt.py
                |------ StateSchema.py
                |------ ModelsNPrompt.py
                |------ StateSchema.py
                |------ terminal_tools/
                |               |------ copy_file.go (more command will be here..)
    |------- .env
    |------- api.py
    |------- CLI_GO.go (binary of this file will directlly be called from any terminal)
    |------- requirements.txt
    |------- README.md
```

### Installation
- make a binary of the CLI_GO.go file, so it will be easier to lauch the devCLI from anywhere
(*download the required go libraries 1st see from the go.mod)
- to download the libraries do accordingly

```bash
go mod init 
## download and manage the libraries
go mod tidy
## do this afterwords if you want to do manual downloading (to learn)..
go get github.com/<example-librarie>/<and_so_on>
## else just do this
go mod download

## check for updates or be updated (libraries of Golang)
go list -m -u all
## or to check for specific library update then 
go get -u github.com/<example-librarie>/<and_so_on>
``` 
```bash
 ##redirect to the specified path to "CLI_GO.go"
 go build ./terminal_tools

```

### LICENSE
- see the license above [![License](https://shields.io)](./LICENSE)
