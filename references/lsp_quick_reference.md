# Godot LSP Quick Reference

## Starting Godot LSP Server

```bash
# Start Godot with LSP enabled (headless mode recommended)
godot --path ~/Projects/your-project --lsp-port 6005 --headless &

# Or with editor visible
godot --path ~/Projects/your-project --lsp-port 6005 &
```

**Important:** The Godot editor must remain running for LSP to work.

## Common LSP Requests

### 1. Go to Definition
Find where a symbol is defined:
```bash
python godot_lsp.py --project-path ~/Projects/metalball definition scripts/ball.gd:25:10
```

### 2. Hover Documentation
Get inline documentation for symbol at cursor:
```bash
python godot_lsp.py --project-path ~/Projects/metalball hover scripts/ball.gd:15:8
```

### 3. Symbol Search
Find all symbols matching a query:
```bash
python godot_lsp.py --project-path ~/Projects/metalball symbols BallPhysics
python godot_lsp.py --project-path ~/Projects/metalball symbols "func _ready"
```

### 4. Code Completion
Get autocomplete suggestions:
```bash
python godot_lsp.py --project-path ~/Projects/metalball completion scripts/ball.gd:30:12
```

## Position Format

LSP uses `file:line:character` format where:
- `file` - relative to project root (e.g., `scripts/player.gd`)
- `line` - 1-indexed line number
- `character` - 0-indexed character offset

Example: `scripts/ball.gd:25:10` = line 25, column 10

## Response Formats

### Definition Response
```json
{
  "result": [
    {
      "uri": "file:///path/to/project/scripts/ball.gd",
      "range": {
        "start": {"line": 10, "character": 5},
        "end": {"line": 10, "character": 15}
      }
    }
  ]
}
```

### Hover Response
```json
{
  "result": {
    "contents": {
      "kind": "markdown",
      "value": "```gdscript\nfunc apply_force(force: Vector3)\n```\nApplies a physics force to the ball."
    }
  }
}
```

### Symbol Search Response
```json
{
  "result": [
    {
      "name": "BallPhysics",
      "kind": 5,
      "location": {
        "uri": "file:///path/to/ball.gd",
        "range": {...}
      }
    }
  ]
}
```

## Troubleshooting

**"Connection refused":**
- Ensure Godot is running
- Verify `--lsp-port 6005` flag is set
- Check port isn't already in use: `lsof -i :6005`

**"No project.godot found":**
- Use `--project-path` with absolute or correct relative path
- Ensure `project.godot` file exists in directory

**Empty/null responses:**
- Symbol might not exist
- File path might be incorrect
- LSP server might not have indexed the file yet (wait a few seconds after starting)

## Symbol Kinds (LSP Standard)

- 1 = File
- 2 = Module
- 3 = Namespace
- 4 = Package
- 5 = Class
- 6 = Method
- 7 = Property
- 8 = Field
- 9 = Constructor
- 10 = Enum
- 11 = Interface
- 12 = Function
- 13 = Variable
- 14 = Constant
- 15 = String
- 16 = Number
- 17 = Boolean
- 18 = Array
