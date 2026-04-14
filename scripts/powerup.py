#!/usr/bin/env python3
"""
/powerup — Interactive Claude Code learning experience.

Run directly: python3 scripts/powerup.py
Or via Claude Code: /powerup
"""

import curses
import json
import os
import sys
import textwrap

SAVE_FILE = os.path.expanduser("~/.claude/powerup_progress.json")

POWERUPS = [
    {
        "id": "talk_to_codebase",
        "title": "Talk to your codebase",
        "tags": "Files, line nums",
        "lines": [
            ("header", "Talk to your codebase"),
            ("tags", "Files, line nums"),
            ("", ""),
            ("text", "Claude Code reads your actual files — not a snapshot, not an index."),
            ("", ""),
            ("bold", "Try it:"),
            ("bullet", 'Ask: "What does the authentication flow look like?"'),
            ("bullet", 'Ask: "Find all places we call the payments API"'),
            ("bullet", "Reference files by name: src/auth.ts, README.md"),
            ("bullet", 'Use line numbers: "look at line 42 of server.py"'),
            ("", ""),
            ("tip", "Claude follows imports and traces the code graph automatically."),
            ("tip", "Just ask naturally."),
        ],
    },
    {
        "id": "steer_with_modes",
        "title": "Steer with modes",
        "tags": "shift+tab, plan, auto",
        "lines": [
            ("header", "Steer with modes"),
            ("tags", "shift+tab, plan, auto"),
            ("", ""),
            ("text", "Claude Code has operating modes that control how autonomously it acts."),
            ("", ""),
            ("bold", "Modes:"),
            ("bullet", "Auto (default)  Claude decides when to ask vs. act"),
            ("bullet", "Plan            Claude explains what it will do before doing it"),
            ("bullet", "Manual          You approve every file write and command"),
            ("", ""),
            ("bold", "How to switch:"),
            ("text", "Press Shift+Tab to cycle, or type /mode plan"),
            ("", ""),
            ("tip", "Use Plan mode before big refactors so you can course-correct early."),
        ],
    },
    {
        "id": "undo_anything",
        "title": "Undo anything",
        "tags": "/rewind, Esc-Esc",
        "lines": [
            ("header", "Undo anything"),
            ("tags", "/rewind, Esc-Esc"),
            ("", ""),
            ("bullet", "Esc-Esc    Interrupt Claude mid-task immediately"),
            ("bullet", "/rewind    Go back to a previous conversation checkpoint"),
            ("bullet", "Git        git reset or git revert for natural undo points"),
            ("", ""),
            ("tip", 'Say "commit what we have so far" before a big change'),
            ("tip", "to create a clean rollback point."),
        ],
    },
    {
        "id": "run_in_background",
        "title": "Run in the background",
        "tags": "tasks, /tasks",
        "lines": [
            ("header", "Run in the background"),
            ("tags", "tasks, /tasks"),
            ("", ""),
            ("text", "Start a long task and walk away. Claude works autonomously"),
            ("text", "and notifies you when done (or if it's blocked)."),
            ("", ""),
            ("bullet", "/tasks   See all running and completed tasks and their status"),
            ("", ""),
            ("bold", "Good background tasks:"),
            ("bullet", "Test suites, large refactors, dep installs, doc generation"),
            ("", ""),
            ("tip", 'Give tasks a clear success condition: "Done when all tests pass."'),
        ],
    },
    {
        "id": "teach_claude_rules",
        "title": "Teach Claude your rules",
        "tags": "CLAUDE.md, /memory",
        "lines": [
            ("header", "Teach Claude your rules"),
            ("tags", "CLAUDE.md, /memory"),
            ("", ""),
            ("bold", "CLAUDE.md"),
            ("text", "A file at your repo root that Claude always reads first."),
            ("text", "Put coding standards, architecture decisions, and rules here."),
            ("", ""),
            ("bold", "Example entries:"),
            ("code", "- Always use TypeScript strict mode"),
            ("code", "- Never use `any` type"),
            ("code", "- Tests go in __tests__ alongside source files"),
            ("code", "- Use Conventional Commits format"),
            ("", ""),
            ("bold", "/memory"),
            ("text", "Your personal Claude preferences, stored across all projects."),
        ],
    },
    {
        "id": "extend_with_tools",
        "title": "Extend with tools",
        "tags": "MCP, /mcp",
        "lines": [
            ("header", "Extend with tools"),
            ("tags", "MCP, /mcp"),
            ("", ""),
            ("text", "MCP (Model Context Protocol) connects Claude to external tools:"),
            ("text", "databases, GitHub, Jira, Slack, browser automation, and more."),
            ("", ""),
            ("bullet", "/mcp   Lists connected MCP servers and their available tools"),
            ("", ""),
            ("bold", "Setup in .claude/settings.json:"),
            ("code", '{ "mcpServers": { "github": {'),
            ("code", '    "command": "npx",'),
            ("code", '    "args": ["-y", "@modelcontextprotocol/server-github"]'),
            ("code", "} } }"),
            ("", ""),
            ("tip", "Popular: GitHub, Postgres, Puppeteer, Filesystem"),
        ],
    },
    {
        "id": "automate_workflow",
        "title": "Automate your workflow",
        "tags": "utils, hooks",
        "lines": [
            ("header", "Automate your workflow"),
            ("tags", "utils, hooks"),
            ("", ""),
            ("text", "Hooks run shell commands automatically at key moments."),
            ("", ""),
            ("bold", "Hook events:"),
            ("bullet", "PreToolUse   PostToolUse   Stop   SessionStart"),
            ("", ""),
            ("bold", "Example: auto-run tests after every file write:"),
            ("code", '{ "hooks": { "PostToolUse": [{'),
            ("code", '    "matcher": "Write",'),
            ("code", '    "hooks": [{"type": "command", "command": "npm test"}]'),
            ("code", "} ] } }"),
            ("", ""),
            ("tip", "Use /update-config to set up hooks interactively."),
        ],
    },
    {
        "id": "multiply_yourself",
        "title": "Multiply yourself",
        "tags": "subagents, /agents",
        "lines": [
            ("header", "Multiply yourself"),
            ("tags", "subagents, /agents"),
            ("", ""),
            ("text", "Claude can spawn multiple agents that work in parallel,"),
            ("text", "each handling a piece of the task and reporting back."),
            ("", ""),
            ("bold", "When it shines:"),
            ("bullet", '"Write tests for all 12 functions" -> 12 agents in parallel'),
            ("bullet", '"Update all API clients to the new interface" -> batch edits'),
            ("", ""),
            ("bold", "How:"),
            ("text", 'Just ask: "Do these tasks in parallel using subagents..."'),
            ("", ""),
            ("tip", "Agents work best when tasks are independent — no shared state."),
        ],
    },
    {
        "id": "code_from_anywhere",
        "title": "Code from anywhere",
        "tags": "remote control, SSH",
        "lines": [
            ("header", "Code from anywhere"),
            ("tags", "remote control, SSH"),
            ("", ""),
            ("text", "Claude Code runs anywhere: local, SSH, CI, Codespaces."),
            ("", ""),
            ("bullet", "SSH          npm install -g @anthropic-ai/claude-code on any server"),
            ("bullet", "Codespaces   Full Claude Code in the browser"),
            ("bullet", "Headless     claude --print 'Fix TS errors' --no-interactive"),
            ("", ""),
            ("tip", "Claude Code in CI can auto-fix lint errors and update changelogs."),
        ],
    },
    {
        "id": "dial_the_model",
        "title": "Dial the model",
        "tags": "/model, /fast",
        "lines": [
            ("header", "Dial the model"),
            ("tags", "/model, /fast"),
            ("", ""),
            ("bullet", "claude-opus-4-6    Most capable; best for complex reasoning"),
            ("bullet", "claude-sonnet-4-6  Best balance of speed + capability (default)"),
            ("bullet", "claude-haiku-4-5   Fastest and cheapest; great for simple tasks"),
            ("", ""),
            ("bold", "How to switch:"),
            ("text", "/model opens model selection"),
            ("text", "/fast toggles fast output mode (same model, optimized for speed)"),
            ("", ""),
            ("tip", "Use Haiku for exploration, Opus for the final implementation pass."),
        ],
    },
]


def load_progress():
    try:
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE) as f:
                return json.load(f)
    except Exception:
        pass
    return {"completed": []}


def save_progress(progress):
    os.makedirs(os.path.dirname(SAVE_FILE), exist_ok=True)
    with open(SAVE_FILE, "w") as f:
        json.dump(progress, f, indent=2)


def progress_bar(completed, total, width=20):
    filled = int(width * completed / total) if total > 0 else 0
    return "\u2588" * filled + "\u2591" * (width - filled)


def draw_menu(stdscr, selected, progress):
    stdscr.erase()
    h, w = stdscr.getmaxyx()
    completed_set = set(progress.get("completed", []))
    n_done = len(completed_set)

    C_HEADER  = curses.color_pair(1)
    C_DONE    = curses.color_pair(2)
    C_NORMAL  = curses.color_pair(3)
    C_SEL_FG  = curses.color_pair(4)
    C_SEL_BG  = curses.color_pair(5)
    C_TAG     = curses.color_pair(6)
    C_BAR     = curses.color_pair(7)

    def put(row, col, text, attr=0):
        if row < 0 or row >= h:
            return
        available = max(0, w - col)
        if available > 0:
            try:
                stdscr.addstr(row, col, text[:available], attr)
            except curses.error:
                pass

    divider = "\u2501" * (w - 1)

    # Title bar
    put(0, 0, divider, C_HEADER)
    title = " /powerup "
    put(0, max(0, (w - len(title)) // 2), title, C_HEADER | curses.A_BOLD)

    # Progress
    bar = progress_bar(n_done, len(POWERUPS))
    prog_label = f" Power-ups {n_done}/{len(POWERUPS)} unlocked  "
    put(1, 1, prog_label, C_HEADER | curses.A_BOLD)
    put(1, 1 + len(prog_label), bar, C_BAR | curses.A_BOLD)

    put(2, 1, "Each power-up teaches one thing Claude Code can do that most people miss.", C_NORMAL)
    put(3, 1, "Open one, read it, try it, mark it done.", C_NORMAL)
    put(4, 0, divider, C_HEADER)

    # List items
    for i, pu in enumerate(POWERUPS):
        row = 5 + i
        if row >= h - 2:
            break
        is_done = pu["id"] in completed_set
        is_sel  = i == selected
        icon    = "\u2713" if is_done else "\u25cb"
        num     = f"{i + 1:>2}."

        if is_sel:
            put(row, 0, " " * (w - 1), C_SEL_BG)
            put(row, 1, f"{num} {icon} ", C_SEL_BG | curses.A_BOLD)
            put(row, 7, f"{pu['title']:<32}", C_SEL_BG | curses.A_BOLD)
            put(row, 39, pu["tags"][:w - 40], C_SEL_BG)
        else:
            base = C_DONE if is_done else C_NORMAL
            put(row, 1, f"{num} {icon} ", base)
            put(row, 7, f"{pu['title']:<32}", base)
            put(row, 39, pu["tags"][:w - 40], C_TAG)

    # Footer
    put(h - 2, 0, divider, C_HEADER)
    footer = " \u2191\u2193 select  Enter open  Space toggle done  q quit "
    put(h - 2, max(0, (w - len(footer)) // 2), footer, C_HEADER)

    stdscr.refresh()


def draw_detail(stdscr, pu, progress):
    stdscr.erase()
    h, w = stdscr.getmaxyx()
    completed_set = set(progress.get("completed", []))
    is_done = pu["id"] in completed_set

    C_HEADER = curses.color_pair(1)
    C_DONE   = curses.color_pair(2)
    C_NORMAL = curses.color_pair(3)
    C_BOLD   = curses.color_pair(4)
    C_CODE   = curses.color_pair(6)
    C_TIP    = curses.color_pair(7)

    def put(row, col, text, attr=0):
        if row < 0 or row >= h:
            return
        available = max(0, w - col)
        if available > 0:
            try:
                stdscr.addstr(row, col, text[:available], attr)
            except curses.error:
                pass

    divider = "\u2501" * (w - 1)
    status = "  \u2713 DONE" if is_done else "  \u25cb not done"
    put(0, 0, divider, C_HEADER)
    title_str = f" {pu['title']} {status} "
    put(0, max(0, (w - len(title_str)) // 2), title_str,
        (C_DONE if is_done else C_BOLD) | curses.A_BOLD)

    row = 2
    content_w = w - 4

    for kind, text in pu["lines"]:
        if row >= h - 2:
            break
        if kind == "":
            row += 1
            continue
        if kind == "header":
            for chunk in textwrap.wrap(text, content_w) or [text]:
                put(row, 2, chunk, C_HEADER | curses.A_BOLD)
                row += 1
        elif kind == "tags":
            put(row, 2, text, C_CODE)
            row += 1
        elif kind == "bold":
            put(row, 2, text, C_BOLD | curses.A_BOLD)
            row += 1
        elif kind == "bullet":
            for j, chunk in enumerate(textwrap.wrap(text, content_w - 2) or [text]):
                prefix = "  \u2022 " if j == 0 else "    "
                put(row, 2, prefix + chunk, C_NORMAL)
                row += 1
        elif kind == "code":
            put(row, 4, text[:content_w - 2], C_CODE)
            row += 1
        elif kind == "tip":
            for j, chunk in enumerate(textwrap.wrap(text, content_w - 6) or [text]):
                prefix = "Tip: " if j == 0 else "     "
                put(row, 2, prefix + chunk, C_TIP | curses.A_ITALIC)
                row += 1
        else:
            for chunk in textwrap.wrap(text, content_w) or [""]:
                put(row, 2, chunk, C_NORMAL)
                row += 1

    put(h - 2, 0, divider, C_HEADER)
    action = "m: mark undone" if is_done else "m: mark done"
    footer = f" {action}  Esc/q: back "
    put(h - 2, max(0, (w - len(footer)) // 2), footer, C_HEADER)

    stdscr.refresh()


def init_colors():
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_CYAN,    -1)   # header / dividers
    curses.init_pair(2, curses.COLOR_GREEN,   -1)   # done items
    curses.init_pair(3, curses.COLOR_WHITE,   -1)   # normal text
    curses.init_pair(4, curses.COLOR_YELLOW,  -1)   # bold / selected fg
    curses.init_pair(5, curses.COLOR_BLACK,   curses.COLOR_CYAN)  # selected bg
    curses.init_pair(6, curses.COLOR_MAGENTA, -1)   # code / tags
    curses.init_pair(7, curses.COLOR_GREEN,   -1)   # tips / bar


def main(stdscr):
    curses.curs_set(0)
    init_colors()

    progress = load_progress()
    selected = 0
    view = "menu"

    while True:
        if view == "menu":
            draw_menu(stdscr, selected, progress)
            key = stdscr.getch()

            if key in (ord("q"), ord("Q")):
                break
            elif key == 27:  # Esc
                break
            elif key == curses.KEY_UP:
                selected = max(0, selected - 1)
            elif key == curses.KEY_DOWN:
                selected = min(len(POWERUPS) - 1, selected + 1)
            elif key in (curses.KEY_ENTER, 10, 13):
                view = "detail"
            elif key == ord(" "):
                pu_id = POWERUPS[selected]["id"]
                completed = progress.setdefault("completed", [])
                if pu_id in completed:
                    completed.remove(pu_id)
                else:
                    completed.append(pu_id)
                save_progress(progress)

        elif view == "detail":
            draw_detail(stdscr, POWERUPS[selected], progress)
            key = stdscr.getch()

            if key in (ord("q"), ord("Q"), 27, curses.KEY_LEFT):
                view = "menu"
            elif key == ord("m"):
                pu_id = POWERUPS[selected]["id"]
                completed = progress.setdefault("completed", [])
                if pu_id in completed:
                    completed.remove(pu_id)
                else:
                    completed.append(pu_id)
                save_progress(progress)


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
    except curses.error as e:
        print(f"Terminal error: {e}", file=sys.stderr)
        print("Try resizing your terminal window.", file=sys.stderr)
        sys.exit(1)
