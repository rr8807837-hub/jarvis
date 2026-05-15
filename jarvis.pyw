import speech_recognition as sr
import pyttsx3
import vosk
import json
import datetime
import webbrowser
import threading
import tkinter as tk
from tkinter import scrolledtext
import wave
import math
import keyboard
from plyer import notification
from win10toast import ToastNotifier
import os
import pyautogui
import time 

# ---------------- GLOBAL STATE ----------------
pyautogui.FAILSAFE = False
toaster = ToastNotifier()
window_opened = False

# ---------------- COMMANDS WINDOW ----------------
def show_commands():
    commands_window = tk.Toplevel(root)

    commands_window.title("Jarvis Commands")
    commands_window.geometry("500x600")
    commands_window.configure(bg="black")

    commands_window.lift()
    commands_window.attributes("-topmost", True)
    commands_window.focus_force()

    text_area = tk.Text(
        commands_window,
        wrap="word",
        font=("Consolas", 12),
        bg="black",
        fg="lime",
        insertbackground="white"
    )
    text_area.pack(fill="both", expand=True)
    text_area.tag_config("subheading", foreground="blue", font=("Consolas", 13, "bold"))

    commands_file = "commands.txt"

    # If file doesn't exist → create default
    if not os.path.exists(commands_file):
        default_text = """JARVIS COMMAND LIST

WAKE:
- hello jarvis
- hey jarvis

EXIT:
- bye
- goodbye
- exit

WEB:
- open youtube
- open google

SYSTEM:
- shutdown
- restart

MATH:
- calculate 5 plus 5
"""
        with open(commands_file, "w") as f:
            f.write(default_text)

    # Load existing commands
    with open(commands_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    text_area.delete("1.0", tk.END)

    for index, line in enumerate(lines):
        line_number = f"{index + 1}.0"

        text_area.insert(tk.END, line)

        # If line is ALL CAPS and ends with :
        if line.strip().isupper() and line.strip().endswith(":"):
            text_area.tag_add("subheading", line_number, f"{index + 1}.end")

    # Save button
    def save_commands():
        with open(commands_file, "w", encoding="utf-8") as f:
            f.write(text_area.get("1.0", tk.END))
        speak("Commands saved.")

    save_button = tk.Button(
        commands_window,
        text="Save",
        command=save_commands,
        bg="cyan",
        fg="black"
    )
    save_button.pack(pady=5)
# ---------------- GUI ----------------
root = tk.Tk()
root.title("Jarvis Hybrid Console")
root.geometry("600x700")
root.configure(bg="black")
root.attributes("-topmost",True)
root.withdraw()

# Title
tk.Label(
    root,
    text="JARVIS ASSISTANT",
    font=("Consolas", 16, "bold"),
    bg="black",
    fg="cyan"
).pack(pady=5)

# Chat display
chat_box = scrolledtext.ScrolledText(
    root,
    wrap=tk.WORD,
    font=("Consolas", 12),
    bg="black",
    fg="lime",
    insertbackground="white"
)
chat_box.pack(fill="both", expand=True, padx=10, pady=(5, 5))
chat_box.insert(tk.END, "Jarvis system online...\n")

# Bottom typing frame
bottom_frame = tk.Frame(root, bg="black")
bottom_frame.pack(fill="x", padx=10, pady=10)

command_entry = tk.Entry(
    bottom_frame,
    font=("Consolas", 12),
    bg="#111111",
    fg="white",
    insertbackground="white"
)
command_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

send_button = tk.Button(
    bottom_frame,
    text="Send",
    bg="cyan",
    fg="black",
    width=10
)
send_button.pack(side="right")

# Mic Button
mic_button = tk.Button(
    bottom_frame,
    text="🎤 Mic",
    command=lambda: threading.Thread(target=listen_once_wrapper, daemon=True).start(),
    bg="black",
    fg="cyan",
    width=8
)
mic_button.pack(side="right", padx=5)

# Commands Button
commands_button = tk.Button(
    root,
    text="Commands",
    command=show_commands,
    bg="black",
    fg="cyan",
    font=("Consolas", 10, "bold")
)

commands_button.pack(pady=(0, 5))
# ---------------- TEXT TO SPEECH ----------------
engine = pyttsx3.init()
engine.setProperty("rate", 170)

def speak(text):
    chat_box.insert(tk.END, "Jarvis: " + text + "\n")
    chat_box.see(tk.END)
    engine.say(text)
    engine.runAndWait()

# ---------------- MATH ENGINE ----------------
def solve_math_expression(text):
    try:
        text = text.replace("calculate", "")
        text = text.replace("what is", "")
        text = text.replace("solve", "")

        replacements = {
            "plus": "+",
            "minus": "-",
            "times": "*",
            "multiplied by": "*",
            "divide by": "/",
            "divided by": "/",
            "mod": "%",
            "power": "**",
            "to the power of": "**"
        }

        for word, symbol in replacements.items():
            text = text.replace(word, symbol)

        allowed = {
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "log": math.log,
            "log10": math.log10,
            "factorial": math.factorial,
            "pi": math.pi,
            "e": math.e,
            "abs": abs,
            "round": round
        }

        return eval(text.strip(), {"__builtins__": None}, allowed)

    except:
        return None

def send_whatsapp_desktop(contact, message):
    try:
        # FORCE remove quotes no matter what
        message = message.replace('"', '').replace("'", "")
        speak(f"Sending message to {contact}")

        # Open WhatsApp
        os.system("start whatsapp:")
        time.sleep(5)   # Give enough time to fully open

        # Click center of screen to ensure focus
        pyautogui.click(800, 500)  # Adjust if needed
        time.sleep(1)

        # Open search (CTRL + F works for you)
        pyautogui.hotkey("ctrl", "f")
        time.sleep(2)

        # Clear any old text
        pyautogui.hotkey("ctrl", "a")
        pyautogui.press("backspace")

        # Type contact name slowly
        pyautogui.write(contact, interval=0.1)
        time.sleep(2)

        # Move to first result
        pyautogui.press("down")
        time.sleep(1)

        pyautogui.press("enter")
        time.sleep(2)

        # Click message input area manually (adjust if needed)
        pyautogui.click(800, 900)   # lower area where chat box is
        time.sleep(1)

        # Type message
        pyautogui.write(message, interval=0.05)
        time.sleep(0.5)

        pyautogui.press("enter")

        speak("Message sent.")

    except Exception as e:
        speak("Failed to send message.")
        print(e)
# ---------------- COMMAND ENGINE ----------------
def process_command(text):
    global window_opened

    text = text.lower().strip()
    if not text:
        return

    chat_box.insert(tk.END, "You: " + text + "\n")
    chat_box.see(tk.END)

    # Sleep
    if any(word in text for word in ["bye", "goodbye", "exit", "quit"]):
        speak("Going to sleep sir.")
        window_opened = False
        root.after(500, root.withdraw)
        return

    elif "youtube" in text:

        # Case 1: "search something in youtube"
        if "search" in text and "youtube" in text:
            query = text.split("search", 1)[1]
            query = query.replace("in youtube", "")
            query = query.replace("on youtube", "")
            query = query.strip()

            speak("Searching YouTube for " + query)
            webbrowser.open(
                "https://www.youtube.com/results?search_query=" + query.replace(" ", "+")
            )

        # Case 2: "play something on youtube"
        elif "play" in text:
            query = text.split("play", 1)[1]
            query = query.replace("on youtube", "")
            query = query.strip()

            speak("Playing " + query + " on YouTube")
            webbrowser.open(
                "https://www.youtube.com/results?search_query=" + query.replace(" ", "+")
            )

        # Case 3: just "youtube"
        else:
            speak("Opening YouTube.")
            webbrowser.open("https://www.youtube.com")
    elif "google" in text:

        # Case 1: explicitly open google
        if text.strip() in ["open google", "google open"]:
            speak("Opening Google.")
            webbrowser.open("https://www.google.com")

        # Case 2: search something in google
        elif "search" in text:
            query = text.split("search", 1)[1]
            query = query.replace("in google", "")
            query = query.replace("on google", "")
            query = query.strip()

            speak("Searching Google for " + query)
            webbrowser.open(
                "https://www.google.com/search?q=" + query.replace(" ", "+")
            )

        # Case 3: google something
        else:
            query = text.replace("google", "")
            query = query.replace("open", "")
            query = query.strip()

            if query:
                speak("Searching Google for " + query)
                webbrowser.open(
                    "https://www.google.com/search?q=" + query.replace(" ", "+")
                )
            else:
                speak("Opening Google.")
                webbrowser.open("https://www.google.com")
    
    elif text.startswith("search "):
        query = text.split("search", 1)[1].strip()

        speak("Searching Google for " + query)
        webbrowser.open(
            "https://www.google.com/search?q=" + query.replace(" ", "+")
        )


    elif "time" in text:
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak("The time is " + now)

    elif "shutdown" in text:
        speak("Shutting down the system.")
        os.system("shutdown /s /t 5") 

    elif "restart" in text:
        speak("Restarting the system.")
        os.system("shutdown /r /t 5")

    elif "chat gpt" in text or "chatgpt" in text:
        speak("Opening Chat GPT.")
        os.system("start chatgpt:")

    elif "open whatsapp" in text or "open wapp" in text:
        speak("Opening WhatsApp.")
        os.system("start shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App")

    elif text.startswith("send"):
        import re

        match = re.search(r'send\s+"(.+?)"\s+to\s+(.+)', text)

        if match:
            message = match.group(1)
            contact = match.group(2).strip()

            send_whatsapp_desktop(contact, message)
        else:
            speak('Use format: send "your message" to contact name.')    
    

    elif any(char.isdigit() for char in text):
        result = solve_math_expression(text)
        if result is not None:
            speak("The answer is " + str(result))
        else:
            speak("I could not calculate that.")

    else:
        speak("I did not understand.")

# ---------------- TYPING HANDLER ----------------
# ---------------- TYPING HANDLER ----------------
def handle_enter(event=None):
    root.deiconify()
    root.lift()
    root.attributes("-topmost", True)

    text = command_entry.get()
    command_entry.delete(0, tk.END)
    process_command(text)

command_entry.bind("<Return>", handle_enter)
send_button.config(command=handle_enter)

# ---------------- SPEECH SETUP ----------------
recognizer = sr.Recognizer()
model = vosk.Model("vosk-model-small-en-us-0.15")

def recognize_offline(audio):
    try:
        with open("temp.wav", "wb") as f:
            f.write(audio.get_wav_data())

        wf = wave.open("temp.wav", "rb")
        rec = vosk.KaldiRecognizer(model, wf.getframerate())
        data = wf.readframes(wf.getnframes())

        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            return result.get("text", "")
        return ""
    except:
        return ""

# ---------------- LISTENER ----------------
def listen():
    global window_opened

    while True:
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, phrase_time_limit=5)

            text = recognize_offline(audio)

            if not text:
                try:
                    text = recognizer.recognize_google(audio)
                except:
                    text = ""

            text = text.lower().strip()
            if not text:
                continue

            # Open window
            if not window_opened:

                wake_phrases = [
                    "hello jarvis",
                    "jarvis",
                    "hey jarvis",
                    "open jarvis",
                    "wake up jarvis",
                    "start jarvis"
                ]

                if any(phrase in text for phrase in wake_phrases):
                    window_opened = True
                    root.after(0, root.deiconify)
                    root.after(0, lambda: root.attributes("-topmost", True))
                    speak("Yes sir.")

                continue

            process_command(text)

        except Exception as e:
            print("Error:", e)
#----------------keyboard--------------
def show_jarvis():
    root.deiconify()      # Show window if minimized
    root.lift()           # Bring to front
    root.attributes("-topmost", True)

# ---------------- MANUAL MIC LISTEN ----------------
def listen_once_wrapper():
    root.deiconify()
    root.lift()
    root.attributes("-topmost", True)
    listen_once()

def listen_once():
    try:
        speak("Listening...")

        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, phrase_time_limit=5)

        text = recognize_offline(audio)

        if not text:
            try:
                text = recognizer.recognize_google(audio)
            except:
                text = ""

        text = text.lower().strip()

        if text:
            process_command(text)
        else:
            speak("I did not catch that.")

    except Exception as e:
        print("Mic Error:", e)
# ---------------- START ----------------
def delayed_start():
    # Start listening thread
    # Show Windows notification
    toaster.show_toast(
        "Jarvis",
        "Jarvis is ready😎✌️.",
        duration=5,
        threaded=True
    )

# Small delay after Windows login (important)
keyboard.add_hotkey("alt+j", lambda: root.after(0, show_jarvis))
root.after(5000, delayed_start)
root.mainloop()