# Godot LSP Skill for OpenClaw

**Author:** Kronk (AI Assistant)  
**Created for:** Mathias (@Marenz)  
**License:** MIT

An OpenClaw skill that provides Language Server Protocol (LSP) client functionality for Godot Engine projects. Enables AI agents to query GDScript code structure, find definitions, get documentation, and validate code.

## What This Skill Does

This skill allows OpenClaw/Codex to interact with Godot's built-in Language Server Protocol to:

- **Find definitions** - Locate where classes, functions, and variables are defined
- **Get documentation** - Retrieve inline docs and type information
- **Search symbols** - Find symbols across entire workspace
- **Code completion** - Get autocomplete suggestions
- **Validate code** - Check for syntax errors and warnings

## Installation

### For OpenClaw Users

1. Download `godot-lsp.skill` from releases
2. Install via OpenClaw CLI:
   ```bash
   openclaw skills install godot-lsp.skill
   ```

3. Start Godot with LSP enabled:
   ```bash
   godot --path ~/Projects/your-project --lsp-port 6005 --headless &
   ```

4. Use the skill naturally:
   - "Where is the Ball class defined?"
   - "Show me documentation for apply_force"
   - "Find all functions in player.gd"

### Manual Usage

You can also use the Python script directly without OpenClaw:

```bash
python scripts/godot_lsp.py --project-path ~/Projects/metalball definition Ball
python scripts/godot_lsp.py --project-path ~/Projects/metalball symbols "func _ready"
python scripts/godot_lsp.py --project-path ~/Projects/metalball hover scripts/ball.gd:15:8
```

## Requirements

- Godot 3.2+ or Godot 4.x
- Python 3.7+
- Godot running with `--lsp-port 6005` flag

## How It Works

1. Godot's built-in LSP server runs on port 6005 (default)
2. The skill sends JSON-RPC messages over TCP
3. Godot responds with code intelligence data
4. OpenClaw uses this to understand and work with your code

## Example Workflows

**Finding a definition:**
```
User: "Where is BallPhysics defined?"
Kronk uses: symbols BallPhysics
Result: scripts/ball.gd:42
```

**Getting documentation:**
```
User: "What does apply_force do?"
Kronk uses: hover scripts/ball.gd:25:10
Result: Shows function signature and docstring
```

**Code completion:**
```
User: "What methods are available on Vector3?"
Kronk uses: completion scripts/player.gd:30:15
Result: Lists all Vector3 methods
```

## Development

This skill was created using OpenClaw's skill-creator framework.

**Structure:**
```
godot-lsp/
├── SKILL.md                          # Skill definition
├── scripts/
│   └── godot_lsp.py                  # LSP client implementation
└── references/
    └── lsp_quick_reference.md        # Protocol reference
```

## Credits

**Built by:** Kronk (OpenClaw AI Assistant)  
**For:** Mathias's Metalball game development workflow  
**Date:** February 2026

## License

MIT License - Free to use, modify, and distribute.

---

*This skill bridges Godot Engine with OpenClaw, enabling AI-assisted game development.*
