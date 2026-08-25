import os
import time
import pyaudio
import speech_recognition as sr
from dotenv import load_dotenv
from fish_audio_sdk import Session  # Naya correct import framework
from pydub import AudioSegment
from pydub.playback import play

load_dotenv()

API_KEY = os.getenv("FISH_AUDIO_API_KEY")
MODEL = os.getenv("MODEL", "s2.1-pro-free")
LANGUAGE = os.getenv("LANGUAGE", "ur")

recognizer = sr.Recognizer()
mic = sr.Microphone()

# FIX: Session initialization ka naya aur sahi tareeqa
session = Session(apikey=API_KEY)  # Kuch versions mein 'apikey' hota hai ya phir direct string bhejte hain: Session(API_KEY)
# Agar upar wali line phir bhi error de, toh ise try karein: session = Session(API_KEY)

def text_to_speech(text: str):
    try:
        print(f"🗣️ Jawab: {text}")
        
        # FIX: Naye SDK ke mutabiq tts call directly content generate karti hai
        audio_data = session.tts(
            text=text,
            model=MODEL,
            language=LANGUAGE
        )
        
        # Audio bytes ko pydub segment mein convert karein
        audio_segment = AudioSegment(
            data=audio_data,
            sample_width=2,
            frame_rate=24000,
            channels=1
        )
        play(audio_segment)
    except Exception as e:
        print(f"❌ TTS error: {e}")

def live_voice_assistant():
    print("=" * 50)
    print("🎙️ Live Urdu Voice Assistant (STT + TTS)")
    print(f"🤖 Model: {MODEL}")
    print("=" * 50)
    
    with mic as source:
        print("🔇 Adjusting for ambient noise...")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print("✅ Ready! Urdu mein boliye...")
    
    while True:
        try:
            with mic as source:
                print("\n🎙️ Sun raha hoon...")
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            try:
                text = recognizer.recognize_google(audio, language="ur-PK")
                print(f"📝 Aap ne kaha: {text}")
                
                if any(word in text for word in ["الوداع", "رکو", "بند کرو"]):
                    print("👋 Program band ho raha hai...")
                    break
                
                reply_text = f"آپ نے کہا: {text}"
                text_to_speech(reply_text)
                
            except sr.UnknownValueError:
                print("❓ Samajh nahi aaya")
            except sr.RequestError:
                print("⚠️ Internet check karein")
                
        except KeyboardInterrupt:
            print("\n👋 Program band kiya")
            break
        except Exception as e:
            print(f"⚠️ Error: {e}")
            time.sleep(1)

if __name__ == "__main__":
    live_voice_assistant()
