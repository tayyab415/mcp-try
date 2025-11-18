# YouTube Video Summarizer MCP Server

An MCP (Model Context Protocol) server that provides tools to interact with YouTube videos. Fetch transcripts, metadata, search videos, get comments, channel stats, and summarize videos using Google's Gemini Flash Lite model.

## Features

### Phase 1 (Core Tools)
- **get_transcript** - Fetch video transcript by URL/ID
- **get_video_info** - Get basic video metadata (title, channel, duration, views, description)
- **summarize_video** - Summarize video using Gemini Flash Lite

### Phase 2 (Extended Tools)
- **search_videos** - Search YouTube by keyword
- **get_comments** - Fetch top comments from videos
- **get_channel_stats** - Get channel statistics (subscribers, video count, etc.)

## Key Benefits

- **No YouTube API Key Required** - Uses public scraping methods (`youtube-transcript-api` and `yt-dlp`)
- **Only Gemini API Key Needed** - Only required for the summarization feature
- **Fast and Reliable** - Uses efficient scraping libraries

## Prerequisites

- Python 3.8 or higher
- `uv` package manager (recommended) or `pip`
- Gemini API key (only if you want to use summarization)

## Installation

1. **Install dependencies using `uv` (recommended):**
   ```bash
   uv add "mcp[cli]"
   uv add youtube-transcript-api
   uv add yt-dlp
   uv add google-generativeai
   uv add python-dotenv
   ```

   Or using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

2. **Get Gemini API Key (optional, only for summarization):**
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Copy the key

3. **Set up environment variables:**
   - Copy `.env.example` to `.env`
   - Add your Gemini API key:
     ```
     GEMINI_API_KEY=your_actual_api_key_here
     ```

## Configuration for Claude Desktop

1. **Open Claude Desktop configuration:**
   - Go to `File -> Settings -> Developer -> Edit Config`
   - This opens `claude_desktop_config.json`

2. **Add the MCP server configuration:**
   - Copy the configuration from `claude_desktop_config.json.example`
   - Update the paths to match your system:
     - Replace `YOUR_USERNAME` with your actual username
     - Replace `/path/to/mcp-try` with the actual path to this project
     - Update the `uv` command path if needed (usually `~/.local/bin/uv` on macOS/Linux)

3. **Example configuration:**
   ```json
   {
     "mcpServers": {
       "YouTube Summarizer": {
         "command": "/Users/YOUR_USERNAME/.local/bin/uv",
         "args": [
           "run",
           "--with",
           "mcp[cli]",
           "mcp",
           "run",
           "/path/to/mcp-try/main.py"
         ]
       }
     }
   }
   ```

4. **Restart Claude Desktop** for changes to take effect

## Usage Examples

Once configured, you can ask Claude Desktop to:

- "Get the transcript for https://www.youtube.com/watch?v=VIDEO_ID"
- "Summarize this video: https://www.youtube.com/watch?v=VIDEO_ID"
- "Search for videos about Python programming"
- "Get comments for this video: https://www.youtube.com/watch?v=VIDEO_ID"
- "Get channel stats for @channelname"

## Tool Details

### get_transcript
Fetches video transcript with optional timestamps. Works with any YouTube video URL format or direct video ID.

### get_video_info
Returns comprehensive video metadata including title, channel, duration, view count, upload date, and description.

### summarize_video
Fetches transcript and uses Gemini Flash Lite to generate a summary. Supports "short", "medium", or "long" summary lengths.

### search_videos
Searches YouTube and returns a list of videos with metadata. Default returns top 10 results.

### get_comments
Fetches top comments from a video, sorted by like count. Default returns top 10 comments.

### get_channel_stats
Returns channel statistics including subscriber count, video count, and channel description.

## Troubleshooting

### "GEMINI_API_KEY not set" error
- Only affects the `summarize_video` tool
- Other tools work without the API key
- Set the key in `.env` file or environment variables

### "No transcript found" error
- Some videos don't have transcripts available
- Try a different video or check if captions are enabled

### "Error fetching video info" error
- YouTube may be rate-limiting requests
- Wait a few minutes and try again
- Some videos may be unavailable in your region

## Notes

- This tool uses web scraping methods, so it doesn't require YouTube API keys
- Rate limiting may apply if making many requests quickly
- Some videos may not have transcripts available
- Channel stats may vary in accuracy depending on privacy settings

## License

This project is provided as-is for educational and personal use.


