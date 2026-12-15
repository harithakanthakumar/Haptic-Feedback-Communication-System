# Haptic Feedback Based Communication System for Disabled

A low-cost, bi-directional Morse code haptic and speech communication prototype built with **Arduino Uno**, **capacitive touch sensors**, a **vibration motor**, and **Python** (`pyserial`, `SpeechRecognition`, `pyttsx3`), developed for **23ELC202 Sensors, Circuits and Actuators** at Amrita Vishwa Vidyapeetham, Coimbatore.

---

## Overview

The system enables two-way communication for individuals with speech, hearing, or visual impairments by bridging tactile Morse code and audible speech:
* **Speech-to-Vibration Pathway:** Captures spoken input via microphone in Python, transcribes it to text, encodes it into Morse code (`.` and `-` separated by `/` for letters and `//` for words), and sends serial commands (`COM11`, `9600` baud) to actuate the vibration motor on the Arduino Uno.
* **Touch-to-Speech Pathway:** Reads Morse code inputs from touch sensors via Arduino over serial (`COM11`, `9600` baud), decodes the Morse sequence into text in Python, and speaks the message aloud using `pyttsx3` text-to-speech.

---

## Repository Structure

```text
Haptic-Feedback-Communication-System/
├── src/
│   ├── bidirectional_morse_comm.py    # Multi-threaded bidirectional speech-to-vibration & Morse-to-speech script
│   ├── bidirectional_morse_tts_v2.py  # Bidirectional Morse script with re-initialized Windows TTS & newline terminator
│   └── morse_to_speech.py             # Morse-to-speech receiver & decoder script
├── docs/
│   ├── PPT-51_54_56.pdf               # Project presentation slides
│   └── REPORT-51_54_56.pdf            # Full project report (23ELC202 Sensors, Circuits and Actuators)
├── requirements.txt                   # Python package dependencies
├── LICENSE                            # MIT License
├── .gitignore                         # Git ignore rules for Python and IDE files
└── README.md                          # Project documentation
```

---

## Hardware & Software Stack

* **Microcontroller & Actuation/Sensing:** Arduino Uno, capacitive touch sensor(s), and vibration motor connected over serial port `COM11` at `9600` baud.
* **Python Libraries:** `pyserial`, `SpeechRecognition`, `pyttsx3`, `PyAudio` (microphone access), plus standard library `time` and `threading`.

---

## Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Serial Port & Run
Verify your Arduino serial port (configured as `COM11` in the scripts) and run one of the Python scripts inside `src/`:
```bash
python src/bidirectional_morse_comm.py
```
or
```bash
python src/bidirectional_morse_tts_v2.py
```
or
```bash
python src/morse_to_speech.py
```

---

## Team & Supervision

* **Team Members:** Haritha S K (`CB.EN.U4ELC24151`), Shreya S (`CB.EN.U4ELC24154`), Bhirugu Dev V R (`CB.EN.U4ELC24156`)
* **Course & Supervisor:** 23ELC202 Sensors, Circuits and Actuators, Amrita School of Engineering, Coimbatore — supervised by Dr. R. Resmi (Assistant Professor, Sr. Gr.)

---

## License

This project is licensed under the [MIT License](LICENSE).
