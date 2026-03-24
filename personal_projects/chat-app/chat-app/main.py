import pyaudio
import wave
import speech_recognition as sr
from pydub import AudioSegment

# Recording settings
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
CHUNK = 1024
RECORD_SECONDS = 5
OUTPUT_FILENAME = "recorded_audio.wav"

def record_audio():
    audio = pyaudio.PyAudio()

    # Open the audio stream
    stream = audio.open(format=FORMAT, channels=CHANNELS,
                        rate=RATE, input=True,
                        frames_per_buffer=CHUNK)

    print("🎤 Recording... Speak now!")
    frames = []
    for _ in range(int(RATE / CHUNK * RECORD_SECONDS)):
        data = stream.read(CHUNK)
        frames.append(data)

    print("✅ Recording finished.")

    # Stop and close the stream
    stream.stop_stream()
    stream.close()
    audio.terminate()

    # Save as WAV file
    with wave.open(OUTPUT_FILENAME, 'wb') as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(audio.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(frames))

    print(f"📁 Audio saved as {OUTPUT_FILENAME}")

def transcribe_audio():
    recognizer = sr.Recognizer()

    # Convert to compatible format (optional, useful for other formats)
    audio = AudioSegment.from_wav(OUTPUT_FILENAME)
    audio.export("converted_audio.wav", format="wav")

    with sr.AudioFile("converted_audio.wav") as source:
        print("🎧 Transcribing...")
        audio_data = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio_data)  # Uses Google Speech-to-Text
            print("📝 Transcribed Text:", text)
            return text
        except sr.UnknownValueError:
            print("❌ Could not understand the audio")
        except sr.RequestError:
            print("❌ Error connecting to Google Speech Recognition service")

# Run recording and transcription
record_audio()
transcribe_audio()

