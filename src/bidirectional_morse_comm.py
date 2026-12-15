import serial
import time
import speech_recognition as sr
import pyttsx3
import threading

# Morse code dictionaries
MORSE_ENCODE_DICT = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.', 'G': '--.', 'H': '....',
    'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---', 'P': '.--.',
    'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
    'Y': '-.--', 'Z': '--..', '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.'
}

MORSE_DECODE_DICT = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F', '--.': 'G', '....': 'H',
    '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P',
    '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
    '-.--': 'Y', '--..': 'Z', '-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4',
    '.....': '5', '-....': '6', '--...': '7', '---..': '8', '----.': '9'
}

# Initialize serial connection
try:
    arduino = serial.Serial(port='COM11', baudrate=9600, timeout=1)
    time.sleep(2)
    print("Connected to Arduino on COM11")
except Exception as e:
    print(f"Error: Could not open serial port - {e}")
    exit()

# Initialize TTS engine
engine = pyttsx3.init()

# Function to encode text to Morse
def text_to_morse(text):
    text = text.upper()
    morse_code = ""
    for char in text:
        if char == " ":
            morse_code += "//"
        elif char in MORSE_ENCODE_DICT:
            morse_code += MORSE_ENCODE_DICT[char] + "/"
    return morse_code.strip("/")

# Function to decode Morse to text
def decode_morse(morse_message):
    words = morse_message.split('//')
    decoded_message = ""
    for word in words:
        letters = word.split('/')
        decoded_word = "".join([MORSE_DECODE_DICT.get(letter, '') for letter in letters])
        decoded_message += decoded_word + " "
    return decoded_message.strip()

# Function to send Morse vibrations
def send_morse_to_arduino(morse_code):
    print(f"Sending Morse: {morse_code}")
    for symbol in morse_code:
        if symbol == ".":
            arduino.write(b".")
            time.sleep(0.3)
        elif symbol == "-":
            arduino.write(b"-")
            time.sleep(0.6)
        elif symbol == "/":
            arduino.write(b"/")
            time.sleep(0.5)

# Function to listen for speech input
def listen_and_send_vibrations():
    recognizer = sr.Recognizer()
    while True:
        try:
            with sr.Microphone() as source:
                print("\n🎤 Listening for speech...")
                recognizer.adjust_for_ambient_noise(source)
                audio = recognizer.listen(source, timeout=5)
            
            text = recognizer.recognize_google(audio)
            print(f"📝 Recognized: {text}")
            morse = text_to_morse(text)
            send_morse_to_arduino(morse)
            
        except sr.WaitTimeoutError:
            continue
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
        except sr.RequestError:
            print("❌ Speech service error")
        except KeyboardInterrupt:
            break

# Function to receive Morse and speak
def receive_morse_and_speak():
    buffer = ""
    while True:
        if arduino.in_waiting > 0:
            data = arduino.read().decode()
            if data == "\n":  # End of message
                if buffer:
                    print(f"📡 Received Morse: {buffer}")
                    text = decode_morse(buffer)
                    print(f"🔊 Speaking: {text}")
                    speak_text(text)
                    buffer = ""
            else:
                buffer += data
        time.sleep(0.1)

def speak_text(text):
    if text.strip():
        engine.say(text)
        engine.runAndWait()

# Main program
def main():
    print("🚀 Starting Bidirectional Morse Communication System")
    print("=" * 50)
    print("SPEECH → VIBRATION: Speak into microphone to feel Morse code")
    print("TOUCH → SPEECH: Use touch sensors to generate speech")
    print("Press Ctrl+C to exit")
    print("=" * 50)
    
    # Run both functions in separate threads
    send_thread = threading.Thread(target=listen_and_send_vibrations, daemon=True)
    receive_thread = threading.Thread(target=receive_morse_and_speak, daemon=True)
    
    send_thread.start()
    receive_thread.start()
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    finally:
        arduino.close()
        engine.stop()

if __name__ == "__main__":
    main()