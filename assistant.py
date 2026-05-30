import speech_recognition as sr
from gtts import gTTS
import pygame
import webbrowser
import datetime
import os
import uuid
import time
import threading
import wikipedia
import pyjokes
import requests
import subprocess

# Initialize global components
listener = sr.Recognizer()
pygame.mixer.init()

def listen():
    """Listens to microphone input and returns it as a lowercase string."""
    try:
        with sr.Microphone() as source:
            print("\nListening 😌.......")
            # Reduce background noise
            listener.adjust_for_ambient_noise(source, duration=1)
            
            # Record user speech
            voice = listener.listen(source, timeout=5, phrase_time_limit=5)
            command = listener.recognize_google(voice).lower()
            return command
            
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        return ""
    except Exception as e:
        print(f"Error ❌: {e}")
        return ""     

def speak(text):
    """Converts text to speech and plays it using pygame."""
    print(f"Assistant: {text}")
    filename = f"{uuid.uuid4()}.mp3"
    
    try:
        tts = gTTS(text=text, lang="en")
        tts.save(filename)
        
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            time.sleep(0.1) 
            
    finally:
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()
        if os.path.exists(filename):
            os.remove(filename)

def run_assistant():
    """Processes the voice command and executes the corresponding action."""
    command = listen()
    
    if not command:
        return True

    print(f"You: {command}")

    # GREETING
    if "hello" in command:
        speak("Hello👋 Reshma, how can I help you today?")
        
    # WEB BROWSING
    elif "youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")
        
    elif "google" in command:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")
        
    elif "spotify" in command and "play" not in command:
        speak("Opening Spotify")
        webbrowser.open("https://open.spotify.com") 
        
    # MUSIC PLAYBACK
    elif "play" in command:
        song = command.replace("play", "").strip()
        speak(f"Playing {song} on YouTube")
        url = f"https://www.youtube.com/results?search_query={song.replace(' ', '+')}"
        webbrowser.open(url)
        
    # TIME & DATE
    elif "time" in command:
        current_time = datetime.datetime.now().strftime("%I:%M %p") 
        speak(f"The current time is {current_time}")

    elif "date" in command or "what day" in command:
        today = datetime.datetime.now()
        date_string = today.strftime("%A, %B %d")
        speak(f"Today is {date_string}")

    # WIKIPEDIA
    elif "who is" in command or "what is" in command or "wikipedia" in command:
        speak("Searching Wikipedia...")
        query = command.replace("who is", "").replace("what is", "").replace("wikipedia", "").strip()
        try:
            results = wikipedia.summary(query, sentences=2)
            speak(f"According to Wikipedia: {results}")
        except wikipedia.exceptions.DisambiguationError:
            speak("There are too many results for that. Could you be more specific?")
        except Exception:
            speak("I couldn't find any information on that.")

    # WEATHER
    elif "weather" in command:
        speak("Checking the weather for Kochi...")
        try:
            response = requests.get("https://wttr.in/Kochi?format=3")
            if response.status_code == 200:
                weather_info = response.text.strip()
                speak(f"The current weather is: {weather_info}")
            else:
                speak("I couldn't fetch the weather right now.")
        except Exception:
            speak("I am having trouble connecting to the weather service.")

    # JOKES
    elif "joke" in command:
        joke = pyjokes.get_joke()
        speak(joke)

    # NOTE TAKING
    elif "take a note" in command or "write this down" in command:
        speak("What would you like me to write down?")
        note_content = listen()
        if note_content:
            with open("my_notes.txt", "a") as file:
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %I:%M %p")
                file.write(f"[{timestamp}] {note_content}\n")
            speak("I've saved that to your notes file.")

    # REMINDERS
    elif "remind me" in command or "set a reminder" in command:
        speak("What should I remind you about?")
        task = listen()
        if task:
            speak("In how many minutes?")
            minutes_str = listen()
            try:
                minutes = int(''.join(filter(str.isdigit, minutes_str)))
                speak(f"Got it. I will remind you to {task} in {minutes} minutes.")
                
                def run_reminder():
                    time.sleep(minutes * 60)
                    speak(f"Reminder alert! You asked me to remind you to {task}.")
                
                threading.Thread(target=run_reminder, daemon=True).start()
            except ValueError:
                speak("Sorry, I didn't catch a valid number of minutes. Reminder cancelled.")

    # CALLING
    elif "call" in command:
        contacts = {
            "mom": "+919876543210", # UPDATE THESE NUMBERS
            "dad": "+919876543211",
            "brother": "+919876543212"
        }
        name_to_call = command.replace("call", "").strip()
        
        if name_to_call in contacts:
            speak(f"Starting a call to {name_to_call}...")
            # Note: Requires Windows Phone Link to be connected to your mobile
            webbrowser.open(f"tel:{contacts[name_to_call]}") 
        else:
            speak(f"I couldn't find {name_to_call} in your contacts.")

    # EXIT
    elif "exit" in command or "bye" in command or "goodbye" in command:
        speak("Goodbye! Have a nice day! ❤️")
        return False
    
    else:
        speak("Sorry, I didn't quite catch that. Could you repeat?")

    return True    

if __name__ == "__main__":
    print("Initializing Voice Assistant...")
    speak("Assistant started and ready.")
    
    running = True
    while running:
        running = run_assistant()