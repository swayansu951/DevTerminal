# MetamorphCLI

### How to use it?

- For normal day to day task, queries use '? ' with a space for more convinient manner.
- For more specefic task use the respective agent the basis are : /websearch, /ppt, /self-heal, /code(this will be changed to 'watcher')
- All the outputs will be saved in the output folder, cross check whether you have created the folder else no such issue.
- If you want you can create your own agent with your own set of rules and task to performe.

### Architecture

```text
MetamorphCLI/
    |------- images/
    |------- input/
    |------- output/
    |------- src/
                |------ agent_tools/
                |           |-------- skills/ 
                |           |            | ...all_the_skills_here...
                |           |-------- carryout.md
                |           |-------- easy_tools.py
                |           |-------- ppt_tools.py
                |           |-------- websearch_tools.py
                |------ CLI/
                |         |--------
                |         |
                |         | 
                |         |
                |------ memory/
                |------ sandbox/
                |------ ModelNPrompt.py
                |------ StateSchema.py
    |------- .env
    |------- api.py
    |------- README.md
```