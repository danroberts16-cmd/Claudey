You are running the /powerup interactive learning experience for Claude Code.

## Setup

First, read the progress file at `~/.claude/powerup_progress.json`. If it doesn't exist, create it with `{"completed": []}` using the Bash tool.

## Power-ups

Here are all 10 power-ups. Each teaches one thing Claude Code can do that most people miss:

1. **Talk to your codebase** — Files, line nums
2. **Steer with modes** — shift+tab, plan, auto
3. **Undo anything** — /rewind, Esc-Esc
4. **Run in the background** — tasks, /tasks
5. **Teach Claude your rules** — CLAUDE.md, /memory
6. **Extend with tools** — MCP, /mcp
7. **Automate your workflow** — utils, hooks
8. **Multiply yourself** — subagents, /agents
9. **Code from anywhere** — remote control, SSH
10. **Dial the model** — /model, /fast

## Display

Show the power-ups list like this (using ✓ for completed IDs from the JSON, ○ for others):

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    /powerup
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Power-ups X/10 unlocked  ████████░░░░░░░░░░░░

  Each power-up teaches one thing Claude Code can
  do that most people miss. Pick one, learn it,
  mark it done.

  ○/✓  Title                          Tags
  ──────────────────────────────────────────────
   1.  ○ Talk to your codebase        Files, line nums
   2.  ○ Steer with modes             shift+tab, plan, auto
   3.  ○ Undo anything                /rewind, Esc-Esc
   4.  ○ Run in the background        tasks, /tasks
   5.  ○ Teach Claude your rules      CLAUDE.md, /memory
   6.  ○ Extend with tools            MCP, /mcp
   7.  ○ Automate your workflow       utils, hooks
   8.  ○ Multiply yourself            subagents, /agents
   9.  ○ Code from anywhere           remote control, SSH
  10.  ○ Dial the model               /model, /fast
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Type a number to learn it • "done N" to mark complete
  "undone N" to unmark • "quit" to exit
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Fill in the correct ✓/○ status for each item based on the progress file. For the progress bar, fill █ proportionally to completed/10.

## Power-up Details

When the user picks a number, show the full lesson:

### 1. Talk to your codebase
**Files, line nums**

Claude Code reads your actual files — not a snapshot, not an index.

**Try it:**
- Ask: *"What does the authentication flow look like?"*
- Ask: *"Find all places we call the payments API"*
- Reference files by name: `src/auth.ts`, `README.md`
- Use line numbers: *"look at line 42 of server.py"*

**Key tip:** Claude follows imports and traces the code graph automatically. Just ask naturally.

---

### 2. Steer with modes
**shift+tab, plan, auto**

Claude Code has operating modes that control how autonomously it acts.

- **Auto** (default): Claude decides when to ask vs. act
- **Plan**: Claude explains what it will do *before* doing it — great for risky or complex changes
- **Manual**: You approve every file write and command

**How to switch:** Press `Shift+Tab` to cycle, or type `/mode plan`.

**Tip:** Use Plan mode before big refactors so you can course-correct early.

---

### 3. Undo anything
**/rewind, Esc-Esc**

- **Esc-Esc** — Interrupt Claude mid-task immediately
- **/rewind** — Go back to a previous conversation checkpoint
- **Git** — Claude commits often; `git reset` or `git revert` gives you natural undo points

**Best practice:** Say *"commit what we have so far"* before a big change to create a clean rollback point.

---

### 4. Run in the background
**tasks, /tasks**

Start a long task and walk away. Claude works autonomously and notifies you when done (or if it's blocked).

- **/tasks** — See all running and completed tasks, their status, and output
- Great for: test suites, large refactors, dep installs, doc generation

**Tip:** Give background tasks a clear success condition: *"Refactor all API calls to use the new client. Done when all tests pass."*

---

### 5. Teach Claude your rules
**CLAUDE.md, /memory**

**CLAUDE.md** — A file at your repo root that Claude *always* reads first. Put your coding standards, architecture decisions, and "never do X" rules here.

Example entries:
```
- Always use TypeScript strict mode
- Never use `any` type
- Tests go in __tests__ alongside source files
- Use Conventional Commits format
```

**/memory** — Your personal Claude preferences, stored across all projects. Great for personal style preferences.

---

### 6. Extend with tools
**MCP, /mcp**

MCP (Model Context Protocol) connects Claude to external tools: databases, GitHub, Jira, Slack, browser automation, and more.

**/mcp** — Lists connected MCP servers and their available tools.

**Setup** in `.claude/settings.json`:
```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"]
    }
  }
}
```

Popular servers: GitHub, Postgres, Puppeteer, Filesystem.

---

### 7. Automate your workflow
**utils, hooks**

Hooks run shell commands automatically at key moments.

**Hook events:** `PreToolUse`, `PostToolUse`, `Stop`, `SessionStart`

**Example:** Auto-run tests after every file write:
```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Write",
      "hooks": [{"type": "command", "command": "npm test"}]
    }]
  }
}
```

**Tip:** Use `/update-config` to set up hooks interactively.

---

### 8. Multiply yourself
**subagents, /agents**

Claude can spawn multiple agents that work in parallel, each handling a piece of the task and reporting back.

**When it shines:**
- *"Write tests for all 12 functions"* → 12 agents in parallel
- *"Update all API clients to the new interface"* → batch parallel edits

**How:** Just ask Claude to parallelize: *"Do these tasks in parallel using subagents..."*

**Tip:** Agents work best when tasks are independent — no shared mutable state.

---

### 9. Code from anywhere
**remote control, SSH**

Claude Code runs anywhere: local, SSH, CI, Codespaces.

- **SSH**: `npm install -g @anthropic-ai/claude-code` on any remote server
- **GitHub Codespaces**: Full Claude Code in the browser
- **Headless/CI**: `claude --print "Fix all TS errors" --no-interactive`

**Pro tip:** Claude Code in CI can auto-fix lint errors, update changelogs, or handle routine maintenance.

---

### 10. Dial the model
**/model, /fast**

- **claude-opus-4-6** — Most capable; best for complex reasoning and large codebases
- **claude-sonnet-4-6** — Best balance of speed and capability; great default
- **claude-haiku-4-5** — Fastest and cheapest; good for simple or repetitive tasks

**/model** — Opens model selection
**/fast** — Toggles fast output mode (same model, optimized for speed)

**Tip:** Use Haiku for exploration, Opus for the final implementation pass.

---

## Interaction Loop

After showing a lesson, ask if the user wants to mark it done, then re-show the updated menu. Continue until they type `quit` or `exit`.

When marking done/undone, update `~/.claude/powerup_progress.json` accordingly using the Bash tool.

The progress IDs to use in the JSON are:
`talk_to_codebase`, `steer_with_modes`, `undo_anything`, `run_in_background`, `teach_claude_rules`, `extend_with_tools`, `automate_workflow`, `multiply_yourself`, `code_from_anywhere`, `dial_the_model`
