import serial
import time
import pyttsx3

# Morse code dictionary for decoding
MORSE_CODE_DICT = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F', '--.': 'G', '....': 'H',
    '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P',
    '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
    '-.--': 'Y', '--..': 'Z', '-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4',
    '.....': '5', '-....': '6', '--...': '7', '---..': '8', '----.': '9'
}

# Initialize serial connection (change COM6 to your port)
try:
    arduino = serial.Serial(port='COM11', baudrate=9600, timeout=1)
    time.sleep(2)
    print("✅ Connected to Arduino!")
except serial.SerialException as e:
    print(f"❌ Error: Could not open serial port - {e}")
    exit()

def decode_morse(morse_message):
    """Convert Morse code to text"""
    words = morse_message.split('//')  # Split into words
    decoded_message = ""
    
    for word in words:
        letters = word.split('/')  # Split word into letters
        decoded_word = ""
        for letter in letters:
            if letter in MORSE_CODE_DICT:
                decoded_word += MORSE_CODE_DICT[letter]
        decoded_message += decoded_word + " "
    
    return decoded_message.strip()

def speak_text(text):
    """Re-initialize TTS engine each time to avoid Windows SAPI lock"""
    if text.strip():
        print(f"🔊 Speaking: '{text}'")
        engine = pyttsx3.init()
        engine.setProperty('volume', 1.0)
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[0].id)
        engine.setProperty('rate', 150)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        time.sleep(0.1)  # small pause to ensure TTS resets

# Main function to read from Arduino
def read_morse_and_speak():
    morse_buffer = ""  # Store incoming Morse code
    
    print("\n🎯 Morse-to-Speech System Active!")
    print("=====================================")
    print("How to use:")
    print("• Quick press Sensor 1 = DOT (.)")
    print("• Long press Sensor 1 = DASH (-)") 
    print("• Press Sensor 2 = Letter separator (/)")
    print("• Press BOTH sensors = Send message")
    print("=====================================")
    print("Waiting for Morse code input...\n")
    
    while True:
        if arduino.in_waiting > 0:
            data = arduino.read().decode()  # Read one character
            
            if data == "\n":  # End of message (both sensors pressed)
                if morse_buffer:
                    print(f"📡 Morse Received: {morse_buffer}")
                    decoded_text = decode_morse(morse_buffer)
                    print(f"📝 Decoded Text: {decoded_text}")
                    speak_text(decoded_text)  # Each message re-inits TTS
                    morse_buffer = ""  # Reset buffer
            else:
                morse_buffer += data  # Add to buffer
                print(f"Input: {data}")  # Show real-time input

        time.sleep(0.1)  # Small delay to prevent CPU overload

# Run the system
try:
    read_morse_and_speak()
except KeyboardInterrupt:
    print("\n👋 Shutting down...")
finally:
    arduino.close()
