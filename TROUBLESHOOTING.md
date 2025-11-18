# Troubleshooting Guide

## Fixed Configuration

The MCP server should be run directly with Python, not through `mcp run` command.

**Correct Configuration:**
```json
{
  "mcpServers": {
    "YouTube Summarizer": {
      "command": "/Users/tayyabkhan/anaconda3/bin/python3",
      "args": [
        "/Users/tayyabkhan/Documents/mcp-try/main.py"
      ]
    }
  }
}
```

## Verification Steps

1. **Test server startup:**
   ```bash
   /Users/tayyabkhan/anaconda3/bin/python3 main.py
   ```
   The server should start and wait for stdio input (this is normal).

2. **Test MCP protocol:**
   ```bash
   echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}}' | /Users/tayyabkhan/anaconda3/bin/python3 main.py
   ```
   Should return a JSON response with server info.

## Common Issues

1. **"Server disconnected" error:**
   - Make sure you're using the correct Python path (`/Users/tayyabkhan/anaconda3/bin/python3`)
   - Verify all dependencies are installed: `pip install -r requirements.txt`
   - Check that `main.py` is executable and has correct permissions

2. **Import errors:**
   - Ensure you're using the Python environment where packages are installed
   - Run: `/Users/tayyabkhan/anaconda3/bin/python3 -c "from main import mcp; print('OK')"`

3. **Environment variables:**
   - Make sure `.env` file exists with `GEMINI_API_KEY` (if using summarization)
   - Or set it as an environment variable

## Next Steps

1. Copy the configuration from `claude_desktop_config.json.example` to your Claude Desktop config
2. Restart Claude Desktop
3. The server should now show as "running" instead of "failed"
