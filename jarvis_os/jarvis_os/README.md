# J.A.R.V.I.S. OS (UI Prototype)

A pygame front end for an agentic AI operating shell, inspired by Hermes and OpenClaw style agent systems.
This is UI only. There is no backend: replies and agent progress are simulated locally.

## Run

    pip install -r requirements.txt
    python main.py

## Controls

- Type into the log prompt at the bottom, press Enter to send.
- Up / Down arrows recall previous commands.
- Esc or closing the window exits.

## Commands

- `help`, `status`, `agents`, `time`, `clear`, `exit`
- `task <hermes|openclaw|sentinel|forge> <goal>` assigns a simulated goal to an agent
- `scan` runs a simulated security sweep through Sentinel
- Anything else gets a canned reply

## Hooking up a real backend later

`JarvisOS.canned_reply()` and `Agent.update()` are the two seams. Replace them with calls to your
LLM, tool runner, or agent bus, and the UI will not need to change.
