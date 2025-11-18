"""
YouTube Video Summarizer MCP Server
Provides tools to fetch YouTube video transcripts, metadata, search videos,
get comments, channel stats, and summarize videos using Gemini Flash Lite.
"""

from mcp.server.fastmcp import FastMCP
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
import yt_dlp
import google.generativeai as genai
import os
import re
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv

# Load environment variables from .env file in the script's directory
import os as os_module
script_dir = os_module.path.dirname(os_module.path.abspath(__file__))
env_path = os_module.path.join(script_dir, '.env')
load_dotenv(dotenv_path=env_path)

# Initialize FastMCP server
mcp = FastMCP("YouTube Summarizer")

# Initialize Gemini API if key is available
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def extract_video_id(url_or_id: str) -> str:
    """
    Extract video ID from YouTube URL or return the ID if already provided.
    Supports:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/embed/VIDEO_ID
    - Direct video ID
    """
    # If it's already a video ID (11 characters, alphanumeric)
    if re.match(r'^[a-zA-Z0-9_-]{11}$', url_or_id):
        return url_or_id
    
    # Try to parse as URL
    try:
        parsed = urlparse(url_or_id)
        
        # Handle youtu.be short URLs
        if parsed.hostname in ['youtu.be', 'www.youtu.be']:
            return parsed.path.lstrip('/')
        
        # Handle standard YouTube URLs
        if 'youtube.com' in parsed.hostname or 'youtu.be' in parsed.hostname:
            if parsed.path == '/watch':
                query_params = parse_qs(parsed.query)
                if 'v' in query_params:
                    return query_params['v'][0]
            elif parsed.path.startswith('/embed/'):
                return parsed.path.split('/embed/')[1].split('?')[0]
            elif parsed.path.startswith('/v/'):
                return parsed.path.split('/v/')[1].split('?')[0]
    except Exception:
        pass
    
    # If we can't parse it, assume it's already a video ID
    return url_or_id


@mcp.tool()
def get_transcript(video_url_or_id: str, include_timestamps: bool = False) -> str:
    """
    Fetch video transcript by URL or video ID.
    
    Args:
        video_url_or_id: YouTube video URL or video ID
        include_timestamps: Whether to include timestamps in the transcript
    
    Returns:
        Formatted transcript text
    """
    try:
        video_id = extract_video_id(video_url_or_id)
        
        # Create API instance and get transcript (prefer English, fallback to any available)
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)
        
        # Try to get English transcript first
        try:
            transcript = transcript_list.find_transcript(['en'])
        except:
            # Fallback to any available transcript
            transcript = transcript_list.fetch()
        
        # Get transcript data
        transcript_data = transcript.fetch()
        
        if include_timestamps:
            # Format with timestamps
            formatted = []
            for entry in transcript_data:
                # Handle both dict and object formats
                start_time = int(entry.start if hasattr(entry, 'start') else entry['start'])
                text = entry.text if hasattr(entry, 'text') else entry['text']
                minutes = start_time // 60
                seconds = start_time % 60
                formatted.append(f"[{minutes:02d}:{seconds:02d}] {text}")
            return "\n".join(formatted)
        else:
            # Just return the text
            texts = [entry.text if hasattr(entry, 'text') else entry['text'] for entry in transcript_data]
            return " ".join(texts)
    
    except TranscriptsDisabled:
        return f"Error: Transcripts are disabled for video {video_id}"
    except NoTranscriptFound:
        return f"Error: No transcript found for video {video_id}"
    except Exception as e:
        return f"Error fetching transcript: {str(e)}"


@mcp.tool()
def get_video_info(video_url_or_id: str) -> str:
    """
    Get basic video metadata including title, channel, duration, view count, and description.
    
    Args:
        video_url_or_id: YouTube video URL or video ID
    
    Returns:
        Formatted video metadata
    """
    try:
        video_id = extract_video_id(video_url_or_id)
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            
            # Format duration
            duration_seconds = info.get('duration', 0)
            hours = duration_seconds // 3600
            minutes = (duration_seconds % 3600) // 60
            seconds = duration_seconds % 60
            
            if hours > 0:
                duration_str = f"{hours}:{minutes:02d}:{seconds:02d}"
            else:
                duration_str = f"{minutes}:{seconds:02d}"
            
            # Format view count
            view_count = info.get('view_count', 0)
            view_count_str = f"{view_count:,}" if view_count else "N/A"
            
            result = f"""Video Information:
Title: {info.get('title', 'N/A')}
Channel: {info.get('uploader', 'N/A')}
Channel ID: {info.get('channel_id', 'N/A')}
Duration: {duration_str}
Views: {view_count_str}
Upload Date: {info.get('upload_date', 'N/A')}
Video ID: {video_id}
URL: {video_url}
Description: {info.get('description', 'N/A')[:500]}..."""
            
            return result
    
    except Exception as e:
        return f"Error fetching video info: {str(e)}"


@mcp.tool()
def summarize_video(video_url_or_id: str, summary_length: str = "medium") -> str:
    """
    Summarize video using Gemini Flash Lite after fetching the transcript.
    
    Args:
        video_url_or_id: YouTube video URL or video ID
        summary_length: Desired summary length - "short" (2-3 sentences), "medium" (paragraph), or "long" (detailed)
    
    Returns:
        Video summary
    """
    if not GEMINI_API_KEY:
        return "Error: GEMINI_API_KEY not set. Please set it in your environment variables or .env file to use summarization."
    
    try:
        # Get transcript
        transcript = get_transcript(video_url_or_id, include_timestamps=False)
        
        if transcript.startswith("Error"):
            return transcript
        
        # Get video info for context
        video_info = get_video_info(video_url_or_id)
        video_title = ""
        if "Title: " in video_info:
            video_title = video_info.split("Title: ")[1].split("\n")[0]
        
        # Create prompt based on summary length
        length_instructions = {
            "short": "Provide a brief 2-3 sentence summary",
            "medium": "Provide a concise paragraph summary",
            "long": "Provide a detailed summary with key points"
        }
        length_instruction = length_instructions.get(summary_length, length_instructions["medium"])
        
        prompt = f"""Please summarize the following YouTube video transcript.

Video Title: {video_title}

Transcript:
{transcript}

{length_instruction}. Focus on the main topics, key points, and important information discussed in the video."""

        # Use Gemini Flash Lite (try latest experimental, fallback to stable Flash Lite)
        try:
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            response = model.generate_content(prompt)
        except Exception as e:
            # Fallback to stable Flash Lite model if experimental model has quota issues
            if 'quota' in str(e).lower() or '429' in str(e):
                try:
                    # Try stable Flash Lite model
                    model = genai.GenerativeModel('gemini-2.0-flash-lite')
                    response = model.generate_content(prompt)
                except Exception as e2:
                    # Last resort: try regular Flash
                    try:
                        model = genai.GenerativeModel('gemini-2.0-flash')
                        response = model.generate_content(prompt)
                    except Exception as e3:
                        return f"Error generating summary (tried multiple models): {str(e3)}"
            else:
                raise
        
        return response.text
    
    except Exception as e:
        return f"Error generating summary: {str(e)}"


@mcp.tool()
def search_videos(query: str, max_results: int = 10) -> str:
    """
    Search YouTube by keyword and return list of videos with metadata.
    
    Args:
        query: Search query/keyword
        max_results: Maximum number of results to return (default: 10)
    
    Returns:
        List of videos with metadata
    """
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
            'default_search': 'ytsearch',
        }
        
        search_query = f"ytsearch{max_results}:{query}"
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(search_query, download=False)
            
            if 'entries' not in info or not info['entries']:
                return f"No videos found for query: {query}"
            
            results = []
            for i, entry in enumerate(info['entries'], 1):
                if entry:
                    video_id = entry.get('id', 'N/A')
                    title = entry.get('title', 'N/A')
                    channel = entry.get('channel', 'N/A')
                    duration = entry.get('duration', 0)
                    
                    # Format duration
                    if duration:
                        minutes = duration // 60
                        seconds = duration % 60
                        duration_str = f"{minutes}:{seconds:02d}"
                    else:
                        duration_str = "N/A"
                    
                    url = f"https://www.youtube.com/watch?v={video_id}"
                    results.append(f"{i}. {title}\n   Channel: {channel} | Duration: {duration_str}\n   URL: {url}\n")
            
            return f"Search results for '{query}':\n\n" + "\n".join(results)
    
    except Exception as e:
        return f"Error searching videos: {str(e)}"


@mcp.tool()
def get_comments(video_url_or_id: str, max_comments: int = 10) -> str:
    """
    Fetch top comments from a YouTube video.
    
    Args:
        video_url_or_id: YouTube video URL or video ID
        max_comments: Maximum number of comments to return (default: 10)
    
    Returns:
        List of top comments with author and like count
    """
    try:
        video_id = extract_video_id(video_url_or_id)
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'getcomments': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            
            comments = info.get('comments', [])
            
            if not comments:
                return f"No comments found for video {video_id}"
            
            # Sort by like count if available, otherwise take first N
            try:
                comments_sorted = sorted(
                    comments[:max_comments * 2],  # Get more to filter
                    key=lambda x: x.get('like_count', 0),
                    reverse=True
                )[:max_comments]
            except:
                comments_sorted = comments[:max_comments]
            
            results = []
            for i, comment in enumerate(comments_sorted, 1):
                author = comment.get('author', 'Unknown')
                text = comment.get('text', 'N/A')
                like_count = comment.get('like_count', 0)
                results.append(f"{i}. {author} ({like_count} likes)\n   {text}\n")
            
            return f"Top {len(results)} comments for video {video_id}:\n\n" + "\n".join(results)
    
    except Exception as e:
        return f"Error fetching comments: {str(e)}"


@mcp.tool()
def get_channel_stats(channel_url_or_id: str) -> str:
    """
    Get channel statistics including subscriber count, video count, view count, and description.
    
    Args:
        channel_url_or_id: YouTube channel URL or channel ID
    
    Returns:
        Channel statistics
    """
    try:
        # Handle different channel URL formats
        channel_url = channel_url_or_id
        if not channel_url.startswith('http'):
            # Assume it's a channel ID or handle
            if channel_url.startswith('@'):
                channel_url = f"https://www.youtube.com/{channel_url}"
            elif channel_url.startswith('UC'):
                channel_url = f"https://www.youtube.com/channel/{channel_url}"
            else:
                channel_url = f"https://www.youtube.com/@{channel_url}"
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(channel_url, download=False)
            
            # Format subscriber count
            subscriber_count = info.get('channel_follower_count', 0)
            if subscriber_count >= 1_000_000:
                sub_str = f"{subscriber_count / 1_000_000:.2f}M"
            elif subscriber_count >= 1_000:
                sub_str = f"{subscriber_count / 1_000:.2f}K"
            else:
                sub_str = str(subscriber_count) if subscriber_count > 0 else "N/A"
            
            # Get channel URL
            channel_url = info.get('channel_url', channel_url)
            
            result = f"""Channel Statistics:
Channel Name: {info.get('uploader', 'N/A')}
Channel ID: {info.get('channel_id', 'N/A')}
Subscribers: {sub_str}
Channel URL: {channel_url}
Description: {info.get('channel_description', info.get('description', 'N/A'))[:500]}..."""
            
            return result
    
    except Exception as e:
        return f"Error fetching channel stats: {str(e)}"


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()

