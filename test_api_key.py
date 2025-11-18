#!/usr/bin/env python3
"""Quick test to check API key and test summarization"""
import os
import sys
from dotenv import load_dotenv

# Load from .env if it exists
load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')
if not api_key:
    print("❌ GEMINI_API_KEY not found!")
    print("\nTo set it up:")
    print("1. Create .env file: cp .env.example .env")
    print("2. Edit .env and add: GEMINI_API_KEY=your_key_here")
    print("3. Or export it: export GEMINI_API_KEY=your_key_here")
    sys.exit(1)

print(f"✓ API Key found ({len(api_key)} chars)")
print(f"Preview: {api_key[:10]}...")

# Test summarization
from main import summarize_video
url = 'https://www.youtube.com/watch?v=B5ORbsM80ck'
print(f"\n📹 Summarizing video: {url}")
print("=" * 70)
summary = summarize_video(url, 'medium')
print(summary)
print("=" * 70)
print("✓ Success!")
