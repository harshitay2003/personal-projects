import os
import platform
import sys
import shutil
import subprocess


def grant_admin_permission():
    """Ensure the script is running with admin permissions."""
    if platform.system() in ["Linux", "Darwin"]:  # Linux and macOS
        if os.geteuid() != 0:  # Check if the script is not running as root
            print("Requesting admin permissions...")
            try:
                script_path = os.path.abspath(sys.argv[0])  # Get the absolute path of the script
                os.execvp("pkexec", ["pkexec", "python3", script_path] + sys.argv[1:])
            except Exception as e:
                print(f"Error requesting admin permissions: {e}")
                sys.exit(1)
    else:
        print("This script is designed for Linux/macOS. For Windows, use ctypes.windll.")

def check_and_install_dependencies():
    """Check and install ffmpeg and tkinter."""
    if shutil.which("ffmpeg") is None:
        print("FFmpeg is not installed. Installing...")
        try:
            grant_admin_permission()
            if sys.platform.startswith("linux"):
                subprocess.check_call(["sudo", "apt", "install", "-y", "ffmpeg"])
            elif sys.platform.startswith("darwin"):
                subprocess.check_call(["brew", "install", "ffmpeg"])
            elif sys.platform.startswith("win32"):
                subprocess.check_call(["choco", "install", "-y", "ffmpeg"])
            else:
                print("Unsupported platform.")
            print("FFmpeg installed successfully.")
        except subprocess.CalledProcessError as e:
            print(f"Error installing FFmpeg: {e}")
            sys.exit(1)
    else:
        print("FFmpeg is already installed.")

    try:
        import tkinter
        from tkinter import Tk
        print("Tkinter is already installed.")
    except ImportError:
        print("Tkinter is not installed. Installing...")
        try:
            grant_admin_permission()
            if sys.platform.startswith("linux"):
                subprocess.check_call(["sudo", "apt", "install", "-y", "python3.10-tk"])
            elif sys.platform == "darwin" or sys.platform == "win32":
                raise Exception("Install tkinter manually for this platform.")
            print("Tkinter installed successfully.")
        except subprocess.CalledProcessError as e:
            print(f"Error installing tkinter: {e}")
            sys.exit(1)



check_and_install_dependencies()


import os
import threading
import subprocess
from tkinter import Tk, Button, Label, Text, messagebox,Frame,LabelFrame,Entry, filedialog
import speech_recognition as sr
from pydub import AudioSegment
import google.generativeai as genai
import time
import sqlite3

conn = sqlite3.connect("user_data.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT NOT NULL,
    file_path TEXT DEFAULT NULL
)
""")
conn.commit()

logged_in_user = None

OUTPUT_FOLDER = "recordings"
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

for file in os.listdir(OUTPUT_FOLDER):
    file_path = os.path.join(OUTPUT_FOLDER, file)
    try:
        if os.path.isfile(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Error deleting file {file_path}: {e}")

recording = False
file_count = 1
recording_thread = None
recording_process = None  

transcribed_text=''
suggestion=''


genai.configure(api_key="AIzaSyB5T6niFQ6ycHhZmrHvFVVl7sgr_9KcsKI")

def extract_text(database_file_path):
    try:
        with open(database_file_path, 'r') as file:
            database_text = file.read().strip()
        return database_text
    except Exception as e:
        print(f"Error reading the file: {e}")
        return None

# def get_active_audio_source():
#     try:
#         output = subprocess.check_output(["pactl", "list", "sources", "short"]).decode("utf-8")
#         for line in output.splitlines():
#             if "IDLE" in line:
#                 return line.split("\t")[1]  
#         return "default"  
#     except Exception as e:
#         print(f"Error detecting active audio source: {e}")
#         return "default"


def get_active_audio_sources():
    """
    Detect active audio sources for speaker and microphone.
    """
    try:
        output = subprocess.check_output(["pactl", "list", "sources", "short"]).decode("utf-8")
        lines = output.splitlines()
        mic_source = None
        speaker_source = None

        for line in lines:
            if "RUNNING" in line and "input" in line:  # Microphone source
                mic_source = line.split("\t")[1]
            if "RUNNING" in line and "monitor" in line:  # Speaker output source
                speaker_source = line.split("\t")[1]

        return mic_source, speaker_source
    except Exception as e:
        print(f"Error detecting active audio sources: {e}")
        return None, None

def start_screen_recording(output_folder, interval=3, total_duration=360):
    """
    Record the screen in intervals (e.g., 5 seconds) and process each interval separately.
    """
    start_time = time.time()
    file_count = 1

    while time.time() - start_time < total_duration:
        filename = os.path.join(output_folder, f"recording_{file_count}.mp4")
        
        record_screen_for_interval(filename, interval)
        
        process_recording(filename, file_count)
        
        file_count += 1
        time.sleep(interval)


# def record_screen_for_interval(output_file, interval=5):
#     """
#     Start screen recording for a given interval using ffmpeg.
    
#     :param output_file: Output file path to save the recording.
#     :param interval: Duration of the recording in seconds.
#     """
#     audio_source = get_active_audio_source()
#     print(f"audio source - {audio_source}")
    
#     command = [
#         "ffmpeg",
#         "-video_size", "1600x900",
#         "-framerate", "30",
#         "-f", "x11grab",
#         "-i", ":0.0", 
#         "-f", "pulse",
#         "-i", audio_source,
#         "-c:v", "libx264",
#         "-preset", "ultrafast",
#         "-crf", "18",
#         "-c:a", "aac",
#         "-b:a", "192k",
#         "-t", str(interval),  
#         output_file
#     ]
    
#     subprocess.run(command, check=True)


def record_screen_for_interval(output_file, interval=3):
    """
    Record the screen and audio for a given interval using ffmpeg.
    Records both microphone and speaker output.

    :param output_file: Output file path to save the recording.
    :param interval: Duration of the recording in seconds.
    """
    # Hardcoded sources
    mic_source = "alsa_input.usb-Generic_USB_PnP_Sound_Device_20210726905926-00.analog-stereo"
    speaker_source = "alsa_output.usb-Generic_USB_PnP_Sound_Device_20210726905926-00.analog-stereo.monitor"

    if not mic_source or not speaker_source:
        print("Error: Unable to detect both microphone and speaker sources.")
        return

    print(f"Using microphone source: {mic_source}")
    print(f"Using speaker source: {speaker_source}")

    command = [
        "ffmpeg",
        "-video_size", "1600x900",  # Screen resolution
        "-framerate", "30",
        "-f", "x11grab",
        "-i", ":0.0",  # Screen capture for display 0
        "-f", "pulse",  # Audio input for speaker
        "-i", speaker_source,
        "-f", "pulse",  # Audio input for microphone
        "-i", mic_source,
        "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=longest:dropout_transition=2[a]",
        "-map", "0:v",  # Video
        "-map", "[a]",  # Mixed audio
        "-c:v", "libx264",  # Video codec
        "-preset", "ultrafast",  # Speed up encoding
        "-crf", "18",  # Constant rate factor for quality
        "-c:a", "aac",  # Audio codec
        "-b:a", "192k",  # Audio bitrate
        "-t", str(interval),  # Duration
        output_file
    ]

    try:
        subprocess.run(command, check=True)
        print(f"Recording saved to {output_file}")
    except Exception as e:
        print(f"Error during recording: {e}")


def process_recording(filename, file_count):
    """
    Process the recorded video file by extracting audio and performing further tasks.
    
    :param filename: Path to the recorded video file.
    :param file_count: The file count used to name the recording.
    """
    audio_file = os.path.join(OUTPUT_FOLDER, f"audio_{file_count}.mp3")

    if extract_audio_from_video(filename, audio_file):
        transcription = transcribe_audio(audio_file)
        if transcription:
            suggestions = generate_suggestions(transcription)
            print(f"Suggestions for recording {file_count}: {suggestions}")
        else:
            print(f"No audio detected in recording {file_count}")
    else:
        print(f"Failed to extract audio from recording {file_count}")

def stop_screen_recording(process):
    try:
        if process is not None:
            print("Terminating the screen recording process...")
            process.terminate()  
            process.wait()       
        else:
            print("No process to terminate.")
    except Exception as e:
        print(f"Error stopping screen recording: {e}")
        raise Exception("Failed to stop screen recording")

def extract_audio_from_video(video_file, audio_file):
    try:
        command = [
            "ffmpeg",
            "-i", video_file,  
            "-q:a", "0",       
            "-map", "a",       
            audio_file          
        ]
        subprocess.run(command, check=True)
        return True
    except Exception as e:
        print(f"Error extracting audio: {e}")
        return False

def transcribe_audio(audio_file):
    recognizer = sr.Recognizer()
    try:
        audio = AudioSegment.from_file(audio_file)
        audio.export("temp.wav", format="wav")
        with sr.AudioFile("temp.wav") as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data)
        return text
    except Exception as e:
        print(f"Error transcribing audio: {e}")
        return None

def generate_suggestions(transcription):
    transcribed_text=transcription
    if logged_in_user:
        cursor.execute("select file_path from users where username = ?",(logged_in_user,))
        file_path = cursor.fetchone()
    database_file_path = file_path[0]
    database = extract_text(database_file_path)
    input_prompt = (
        f"Here's the database content with common answers and support information:\n\n{database}\n\n"
        f"Based on the following customer query from the call transcript:\n\n{transcription}\n\n"
        "Provide a direct, concise response to the customer. The response should address their query or concern fully, "
        "based on the database, and maintain a professional tone using 'we' and 'our'. Do not include a summary or explanation of the call."
    )

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(input_prompt)
        print(response.text)
        suggestion=response.text
        app.after(0, update_gui_with_transcription_and_suggestion, transcribed_text, suggestion)


        return response.text
    except Exception as e:
        print(f"Error generating AI response: {e}")
        return "Sorry, there was an error processing the request. Please try again later."
    
def update_gui_with_transcription_and_suggestion(transcription, suggestion):
    transcription_output.config(state="normal")
    transcription_output.delete("1.0", "end")
    transcription_output.insert("1.0", transcription)
    transcription_output.config(state="disabled")

    suggestion_output.config(state="normal")
    suggestion_output.delete("1.0", "end")
    suggestion_output.insert("1.0", suggestion)
    suggestion_output.config(state="disabled")

def start_recording_thread():
    print("start recording thread")
    global recording, file_count, recording_thread, recording_process
    if recording:
        messagebox.showwarning("Warning", "Recording already in progress!")
        return
    try:
        recording = True
        status_label.config(text="Recording started...")
        def record():
            start_screen_recording(OUTPUT_FOLDER, interval=3, total_duration=360)
            stop_screen_recording(recording_process)
        recording_thread = threading.Thread(target=record)
        recording_thread.start()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to start recording: {e}")


def stop_recording_thread():
    print("stop_recording_thread")
    """
    Stop the recording process by terminating the recording thread and subprocess.
    """
    os._exit(0) 

# Helper Functions
def login():
    global logged_in_user
    username = username_login_entry.get()
    password = password_login_entry.get()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()
    if user:
        logged_in_user = username
        messagebox.showinfo("Login Successful", f"Welcome {username}!")
        login_frame.pack_forget()
        file_upload_page()
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")

def signup():
    username = username_signup_entry.get()
    password = password_signup_entry.get()

    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        messagebox.showwarning("Signup Failed", "Username already exists.")
    elif len(username) == 0 or len(password) == 0:
        messagebox.showwarning("Signup Failed", "All fields are required.")
    else:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        messagebox.showinfo("Signup Successful", "Account created successfully. You can now log in.")
        signup_frame.pack_forget()
        login_frame.pack(fill="both", expand=True)

def show_signup():
    login_frame.pack_forget()
    signup_frame.pack(fill="both", expand=True)

def show_login():
    signup_frame.pack_forget()
    login_frame.pack(fill="both", expand=True)

def file_upload_page():
    cursor.execute("SELECT file_path FROM users WHERE username = ?", (logged_in_user,))
    file_path = cursor.fetchone()[0]

    if file_path:
        file_upload_frame.pack_forget()
        recording_page()
    else:
        file_upload_frame.pack(fill="both", expand=True)

def upload_file():
    file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
    if file_path:
        cursor.execute("UPDATE users SET file_path = ? WHERE username = ?", (file_path, logged_in_user))
        conn.commit()
        messagebox.showinfo("File Uploaded", "File uploaded successfully!")
        file_upload_frame.pack_forget()
        recording_page()

def delete_file():
    cursor.execute("UPDATE users SET file_path = NULL WHERE username = ?", (logged_in_user,))
    conn.commit()
    messagebox.showinfo("File Deleted", "File deleted successfully!")
    recording_page()
    file_upload_page()

def recording_page():
    global logged_in_user
    file_upload_frame.pack_forget()
    main_frame.pack(fill="both", expand=True)


app = Tk()
app.title("Screen Recording & Transcription")
app.geometry("700x500")
# app.resizable(False, False)

# Styling Variables
font_style = ("Helvetica", 12)
button_font = ("Helvetica", 11, "bold")
highlight_color = "#4CAF50"
bg_color = "#1E1E1E"
text_bg_color = "#2E2E2E"
button_color = "#4CAF50"
label_font = ("Helvetica", 14, "bold")
text_color = "white"
entry_border_color = "#3E3E3E"

app.config(bg=bg_color)

# Frames
login_frame = Frame(app, bg=bg_color)
signup_frame = Frame(app, bg=bg_color)
file_upload_frame = Frame(app, bg=bg_color)
main_frame = Frame(app, bg=bg_color)

# Login Frame
Label(login_frame, text="Login", font=("Helvetica", 20, "bold"), fg=highlight_color, bg=bg_color).pack(pady=20)
Label(login_frame, text="Username:", font=font_style, fg=text_color, bg=bg_color).pack(pady=5)
username_login_entry = Entry(login_frame, font=font_style, width=25)
username_login_entry.pack(pady=5)

Label(login_frame, text="Password:", font=font_style, fg=text_color, bg=bg_color).pack(pady=5)
password_login_entry = Entry(login_frame, font=font_style, width=25, show="*")
password_login_entry.pack(pady=5)

Button(login_frame, text="Login", font=button_font, bg=button_color, fg="white", command=login).pack(pady=10)
Button(login_frame, text="Don't have an account? Signup", font=font_style, bg=bg_color, fg=highlight_color,
       command=show_signup).pack()

# Signup Frame
Label(signup_frame, text="Signup", font=("Helvetica", 20, "bold"), fg=highlight_color, bg=bg_color).pack(pady=20)
Label(signup_frame, text="Username:", font=font_style, fg=text_color, bg=bg_color).pack(pady=5)
username_signup_entry = Entry(signup_frame, font=font_style, width=25)
username_signup_entry.pack(pady=5)

Label(signup_frame, text="Password:", font=font_style, fg=text_color, bg=bg_color).pack(pady=5)
password_signup_entry = Entry(signup_frame, font=font_style, width=25, show="*")
password_signup_entry.pack(pady=5)

Button(signup_frame, text="Signup", font=button_font, bg=button_color, fg="white", command=signup).pack(pady=10)
Button(signup_frame, text="Already have an account? Login", font=font_style, bg=bg_color, fg=highlight_color,
       command=show_login).pack()

# File Upload Frame
Label(file_upload_frame, text="File Upload", font=("Helvetica", 20, "bold"), fg=highlight_color, bg=bg_color).pack(pady=20)
Button(file_upload_frame, text="Upload .txt File", font=button_font, bg=button_color, fg="white", command=upload_file).pack(pady=10)
Button(file_upload_frame, text="Delete Uploaded File", font=button_font, bg="red", fg="white", command=delete_file).pack(pady=10)

# Main Recording Frame
header_frame = Frame(main_frame, bg=bg_color)
header_frame.pack(pady=20)

status_label = Label(header_frame, text="Click 'Start Recording' to begin.", font=font_style, fg=text_color, bg=bg_color)
status_label.pack()

buttons_frame = Frame(main_frame, bg=bg_color)
buttons_frame.pack(pady=10)

start_button = Button(buttons_frame, text="Start Recording", command=start_recording_thread,
                      font=button_font, bg=button_color, fg="white", relief="groove", width=20)
start_button.grid(row=0, column=0, padx=10, pady=5)

stop_button = Button(buttons_frame, text="Stop Recording", command=stop_recording_thread,
                     font=button_font, bg=button_color, fg="white", relief="groove", width=20)
stop_button.grid(row=0, column=1, padx=10, pady=5)

transcription_frame = LabelFrame(main_frame, text="Transcription", font=label_font, fg=highlight_color, bg=bg_color, bd=2, relief="groove")
transcription_frame.pack(fill="both", expand=True, padx=20, pady=10)

transcription_output = Text(transcription_frame, height=7, wrap="word", font=font_style, state="disabled", fg=text_color,
                            bg=text_bg_color, relief="flat", bd=5, highlightbackground=entry_border_color, highlightthickness=1)
transcription_output.pack(pady=10, padx=10, fill="both")

suggestion_frame = LabelFrame(main_frame, text="Suggestions", font=label_font, fg=highlight_color, bg=bg_color, bd=2, relief="groove")
suggestion_frame.pack(fill="both", expand=True, padx=20, pady=10)

suggestion_output = Text(suggestion_frame, height=7, wrap="word", font=font_style, state="disabled", fg=text_color,
                         bg=text_bg_color, relief="flat", bd=5, highlightbackground=entry_border_color, highlightthickness=1)
suggestion_output.pack(pady=10, padx=10, fill="both")

# Start with login frame
login_frame.pack(fill="both", expand=True)

app.mainloop()