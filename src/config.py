# src/config.py
"""
Configuration file for DeepSeek AI Agent
"""

# DeepSeek API Configuration
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEFAULT_MODEL = "deepseek-chat"

# Application Settings
APP_NAME = "DeepSeek AI Agent"
APP_VERSION = "1.0.0"
WINDOW_SIZE = "800x600"

# Default settings (user can change these in the UI)
DEFAULT_SETTINGS = {
    "max_tokens": 2048,
    "temperature": 0.7,
}