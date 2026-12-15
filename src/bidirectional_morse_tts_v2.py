import serial
import time
import pyttsx3
import speech_recognition as sr

# ------------------ Morse Code Dictionaries ------------------
MORSE_ENCODE_DICT = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.', 'G': '--.', 'H': '....',
    'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---', 'P': '.--.',
    'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
    'Y': '-.--', 'Z': '--..', '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.'
}

MORSE_DECODE_DICT = {v: k for k, v in MORSE_ENCODE_DICT.items()}

# ------------------ Initialize Arduino ------------------
try:
    arduino = serial.Serial(port='COM11', baudrate=9600, timeout=1)
    time.sleep(2)
    print("✅ Connected to Arduino!")
except serial.SerialException as e:
    print(f"❌ Could not open serial port: {e}")
    exit()

# ------------------ TTS Function ------------------
def speak_text(text):
    """Re-initialize TTS engine each time for Windows reliability"""
    if text.strip():
        print(f"🔊 Speaking: {text}")
        engine = pyttsx3.init()
        engine.setProperty('volume', 1.0)
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[0].id)
        engine.setProperty('rate', 150)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        time.sleep(0.1)  # tiny pause to avoid SAPI lock

# ------------------ Morse Conversion ------------------
def text_to_morse(text):
    text = text.upper()
    morse_code = ""
    for char in text:
        if char == " ":
            morse_code += "//"
        elif char in MORSE_ENCODE_DICT:
            morse_code += MORSE_ENCODE_DICT[char] + "/"
    return morse_code.strip("/")

def decode_morse(morse_message):
    words = morse_message.split("//")
    decoded_message = ""
    for word in words:
        letters = word.split("/")
        decoded_word = "".join([MORSE_DECODE_DICT.get(letter, '') for letter in letters])
        decoded_message += decoded_word + " "
    return decoded_message.strip()

# ------------------ Send Morse to Arduino ------------------
def send_morse_to_arduino(morse_code):
    print(f"📡 Sending Morse: {morse_code}")
    for symbol in morse_code:
        if symbol == ".":
            arduino.write(b".")
            time.sleep(0.3)
        elif symbol == "-":
            arduino.write(b"-")
            time.sleep(0.6)
        elif symbol == "/":
            arduino.write(b"/")
            time.sleep(0.3)
    arduino.write(b"\n")  # ✅ Signal end of message
    time.sleep(0.2)       # Allow Arduino to process

# ------------------ Speech Recognition ------------------
def listen_and_send():
    recognizer = sr.Recognizer()
    while True:
        try:
            with sr.Microphone() as source:
                print("\n🎤 Listening... Speak now!")
                recognizer.adjust_for_ambient_noise(source)
                audio = recognizer.listen(source, timeout=5)
            
            text = recognizer.recognize_google(audio)
            print(f"📝 You said: {text}")
            if text.lower() == "exit":
                break
            morse = text_to_morse(text)
            print(f"🔊 Morse Code: {morse}")
            send_morse_to_arduino(morse)
            
        except sr.WaitTimeoutError:
            continue
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
        except sr.RequestError:
            print("❌ Speech recognition service error")
        except KeyboardInterrupt:
            break

# ------------------ Receive Morse from Arduino ------------------
def receive_morse_and_speak():
    buffer = ""
    while True:
        if arduino.in_waiting > 0:
            data = arduino.read().decode()
            if data == "\n":  # End of message
                if buffer:
                    print(f"📡 Received Morse: {buffer}")
                    decoded_text = decode_morse(buffer)
                    print(f"📝 Decoded Text: {decoded_text}")
                    speak_text(decoded_text)
                    buffer = ""
            else:
                buffer += data
        time.sleep(0.05)

# ------------------ Main Program ------------------
import threading

def main():
    print("🚀 Bidirectional Morse Communication Active")
    print("Press Ctrl+C to exit")
    print("="*50)

    # Threads for sending and receiving simultaneously
    send_thread = threading.Thread(target=listen_and_send, daemon=True)
    receive_thread = threading.Thread(target=receive_morse_and_speak, daemon=True)

    send_thread.start()
    receive_thread.start()

    try:
        while True:
            time.sleep(1)  # Keep main alive
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    finally:
        arduino.close()

if __name__ == "__main__":
    main()
