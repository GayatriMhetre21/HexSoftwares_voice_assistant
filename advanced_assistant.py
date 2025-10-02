import speech_recognition as sr
import pyttsx3
import datetime
import time
import webbrowser
import os
import platform
import pywhatkit
import wikipedia
import pyjokes
import requests
import threading

# ---------------------- INITIAL SETUP ----------------------
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1)

wake_word = "hey assistant"
session_memory = {'reminders': []}
current_os = platform.system()  # Detect OS

# ---------------------- SPEAK FUNCTION ----------------------
def speak(text):
    print(f"Assistant: {text}")  # Print to console
    engine.say(text)
    engine.runAndWait()

# ---------------------- NON-BLOCKING LISTEN ----------------------
def listen_non_blocking(timeout=2, phrase_time_limit=5):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            query = r.recognize_google(audio, language='en-in')
            print(f"You said: {query}")
            return query.lower()
        except:
            return ""

# ---------------------- WEATHER ----------------------
def get_weather(city):
    api_key = "4256b5aa2f75491d3e13afe16ed611ac"  # Replace with your API key
    base_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    try:
        response = requests.get(base_url)
        if response.status_code == 200:
            data = response.json()
            temp = data['main']['temp']
            desc = data['weather'][0]['description']
            speak(f"The temperature in {city} is {temp}°C with {desc}")
        else:
            speak("Sorry, I couldn't fetch the weather.")
    except:
        speak("Error fetching weather. Check your internet connection.")

# ---------------------- REMINDERS ----------------------
def add_reminder(task, reminder_time):
    session_memory['reminders'].append({'task': task, 'time': reminder_time})
    speak(f"Reminder set: {task} at {reminder_time}")

def check_reminders():
    while True:
        now = datetime.datetime.now().strftime("%H:%M")
        for reminder in session_memory['reminders']:
            if reminder['time'] == now:
                speak(f"Reminder: {reminder['task']}")
                session_memory['reminders'].remove(reminder)
        time.sleep(30)

# ---------------------- OPEN APP ----------------------
def open_app(app_name):
    try:
        if current_os == "Windows":
            os.system(f"{app_name}.exe")
        elif current_os == "Darwin":  # Mac
            os.system(f"open -a {app_name}")
        speak(f"Opening {app_name}")
    except:
        speak(f"Cannot open {app_name} on this OS")

# ---------------------- PROCESS COMMAND ----------------------
def process_command(query):
    if 'open youtube' in query:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")
    elif 'open google' in query:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")
    elif 'open apps' in query:
        apps = ['notepad', 'calculator'] if current_os=="Windows" else ['TextEdit', 'Calculator']
        for app in apps:
            open_app(app)
    elif 'play' in query:
        song = query.replace('play', '')
        speak(f"Playing {song} on YouTube")
        pywhatkit.playonyt(song)
    elif 'wikipedia' in query:
        topic = query.replace('wikipedia', '')
        speak(f"Searching Wikipedia for {topic}")
        try:
            results = wikipedia.summary(topic, sentences=2)
            speak(results)
        except:
            speak("Could not find that topic.")
    elif 'time' in query:
        str_time = datetime.datetime.now().strftime("%H:%M:%S")
        speak(f"The current time is {str_time}")
    elif 'date' in query:
        str_date = datetime.datetime.now().strftime("%d-%m-%Y")
        speak(f"Today's date is {str_date}")
    elif 'joke' in query:
        joke = pyjokes.get_joke()
        speak(joke)
    elif 'weather' in query:
        speak("Please tell me the city name")
        city = listen_non_blocking()
        if city:
            get_weather(city)
    elif 'remember' in query or 'reminder' in query:
        speak("What should I remind you?")
        task = listen_non_blocking()
        speak("At what time? Please say in HH:MM format")
        reminder_time = listen_non_blocking()
        if task and reminder_time:
            add_reminder(task, reminder_time)
    elif 'what do you remember' in query:
        reminders = session_memory['reminders']
        if reminders:
            for r in reminders:
                speak(f"Reminder: {r['task']} at {r['time']}")
        else:
            speak("No reminders set.")
    elif 'search google' in query:
        search = query.replace('search google', '')
        speak(f"Searching Google for {search}")
        pywhatkit.search(search)
    elif 'quit' in query or 'exit' in query:
        speak("Goodbye!")
        os._exit(0)
    else:
        speak("Sorry, I cannot do that yet.")

# ---------------------- WAKE WORD LISTENER ----------------------
def wake_word_listener():
    speak("Voice assistant activated. Say 'Hey Assistant' to start.")
    while True:
        query = listen_non_blocking()
        if wake_word in query:
            speak("Yes, how can I help you?")
            command = listen_non_blocking()
            if command:
                process_command(command)

# ---------------------- MAIN ----------------------
if __name__ == "__main__":
    # Start reminder checker in background
    threading.Thread(target=check_reminders, daemon=True).start()
    # Start wake-word listener
    wake_word_listener()
