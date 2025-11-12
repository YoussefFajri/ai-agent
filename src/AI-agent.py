# src/deepseek_agent.py
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
import threading
import json
from config import DEEPSEEK_API_URL, DEFAULT_MODEL, APP_NAME, WINDOW_SIZE

class DeepSeekAgent:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry(WINDOW_SIZE)
        self.root.configure(bg="#f0f0f0")
        
        # API configuration
        self.api_key = ""
        self.api_url = DEEPSEEK_API_URL
        self.model = DEFAULT_MODEL
        
        # Conversation history
        self.conversation_history = []
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # API Key section
        ttk.Label(main_frame, text="DeepSeek API Key:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.api_key_entry = ttk.Entry(main_frame, width=50, show="*")
        self.api_key_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Model selection
        ttk.Label(main_frame, text="Model:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.model_var = tk.StringVar(value=self.model)
        model_combo = ttk.Combobox(main_frame, textvariable=self.model_var, width=15)
        model_combo['values'] = ('deepseek-chat', 'deepseek-coder')
        model_combo.grid(row=0, column=3, padx=5)
        
        # Chat history display
        ttk.Label(main_frame, text="Conversation:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.chat_display = scrolledtext.ScrolledText(
            main_frame, 
            width=80, 
            height=20, 
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=("Arial", 10)
        )
        self.chat_display.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # User input section
        ttk.Label(main_frame, text="Your message:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.user_input = scrolledtext.ScrolledText(
            main_frame, 
            width=80, 
            height=4, 
            wrap=tk.WORD,
            font=("Arial", 10)
        )
        self.user_input.grid(row=4, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=4, pady=10)
        
        self.send_button = ttk.Button(
            button_frame, 
            text="Send Message", 
            command=self.send_message
        )
        self.send_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = ttk.Button(
            button_frame, 
            text="Clear Chat", 
            command=self.clear_chat
        )
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        # Status indicator
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(main_frame, textvariable=self.status_var)
        status_label.grid(row=6, column=0, columnspan=4, pady=5)
        
        # Bind Enter key to send message
        self.user_input.bind("<Control-Return>", lambda event: self.send_message())
        
        # Add some helpful text
        self.add_to_chat("System", "Welcome! Enter your DeepSeek API key and start chatting.")
    
    def send_message(self):
        user_message = self.user_input.get("1.0", tk.END).strip()
        api_key = self.api_key_entry.get().strip()
        model = self.model_var.get().strip()
        
        if not user_message:
            messagebox.showwarning("Warning", "Please enter a message.")
            return
        
        if not api_key:
            messagebox.showwarning("Warning", "Please enter your DeepSeek API key.")
            return
        
        # Update settings
        self.api_key = api_key
        self.model = model
        
        # Add user message to chat
        self.add_to_chat("You", user_message)
        
        # Clear input
        self.user_input.delete("1.0", tk.END)
        
        # Disable send button during request
        self.send_button.config(state=tk.DISABLED)
        self.status_var.set("Thinking...")
        
        # Send request in a separate thread to avoid freezing the UI
        thread = threading.Thread(target=self.call_deepseek_api, args=(user_message,))
        thread.daemon = True
        thread.start()
    
    def call_deepseek_api(self, user_message):
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            data = {
                "model": self.model,
                "messages": [
                    {"role": "user", "content": user_message}
                ],
                "stream": False,
                "max_tokens": 2048
            }
            
            response = requests.post(self.api_url, headers=headers, json=data, timeout=30)
            
            # Update UI in main thread
            self.root.after(0, self.handle_api_response, response)
            
        except Exception as e:
            self.root.after(0, self.handle_api_error, str(e))
    
    def handle_api_response(self, response):
        try:
            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content']
                self.add_to_chat("AI", ai_response)
                self.status_var.set("Ready")
            else:
                error_msg = f"API Error: {response.status_code}"
                try:
                    error_detail = response.json().get('error', {}).get('message', response.text)
                    error_msg += f" - {error_detail}"
                except:
                    error_msg += f" - {response.text}"
                
                self.add_to_chat("System", error_msg)
                self.status_var.set("Error occurred")
                
        except Exception as e:
            self.handle_api_error(str(e))
        finally:
            self.send_button.config(state=tk.NORMAL)
    
    def handle_api_error(self, error_msg):
        self.add_to_chat("System", f"Error: {error_msg}")
        self.status_var.set("Error occurred")
        self.send_button.config(state=tk.NORMAL)
    
    def add_to_chat(self, sender, message):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"\n{sender}: {message}\n")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def clear_chat(self):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete("1.0", tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self.status_var.set("Chat cleared")
        self.add_to_chat("System", "Chat cleared. Ready for new conversation.")

def main():
    root = tk.Tk()
    app = DeepSeekAgent(root)
    root.mainloop()

if __name__ == "__main__":
    main()