<div align="center">

# 🐶 Puppy Habit Pet

### A tiny puppy that lives on your Windows desktop, reminds you to stay healthy, chats in Hinglish, and explains your coding errors.

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-Desktop%20Pet-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![No dependencies](https://img.shields.io/badge/Dependencies-Zero-success?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)
![Open Source](https://img.shields.io/badge/Open%20Source-%E2%9D%A4%EF%B8%8F-red?style=for-the-badge)

<img src="docs/screenshots/sunglasses-puppy.jpg" width="420" alt="Puppy Habit Pet wearing sunglasses"/>

**Code compile ho ya na ho, tum hero ho.** ⭐

</div>

---

## 🤔 What is this?

Puppy Habit Pet is a cute desktop pet for Windows, built from a hand-drawn puppy doodle. It sits quietly in the corner of your screen and:

- 💧 Reminds you to drink water, rest your eyes, sit straight, stretch, and breathe
- ⏰ Lets **you** set every reminder timing — the puppy never decides for you
- 💬 Chats with you in Hinglish, WhatsApp-style bubbles
- 🕵️ Explains coding errors when you copy them
- 🧠 Answers tech questions — Java, Python, CPU, RAM, DSA, placement, and more
- 👀 Tells you to rest after 45 minutes of continuous screen time
- 🕶️ Wears sunglasses and other costumes as you level up

No installation, no dependencies. Just Python and one double-click.

---

## 📸 Screenshots

| Reminder bubble | Chat with puppy |
|---|---|
| <img src="docs/screenshots/reminder-bubble.png" width="360"/> | <img src="docs/screenshots/chat.png" width="360"/> |

| Add your own reminder | You set the timing |
|---|---|
| <img src="docs/screenshots/reminder-dialog.png" width="360"/> | <img src="docs/screenshots/timing-settings.png" width="360"/> |

---

## ✨ Features

### ⏰ Habits & Reminders — you are in control
- Built-in reminders: water, eyes (20-20-20), posture, stretch, deep breath
- **Every timing is set by you** — right-click → *Reminder timing set karo*
- Add your own reminder in seconds: name + minutes + OK (minimum 1 minute)
- Snooze timing is also yours to choose
- An open reminder auto-closes in 45 seconds so the next one is never blocked
- Screen-time guard: 45 minutes of continuous screen use → puppy asks you to rest

### 💬 Hinglish Chat — your Dev Dost
- WhatsApp-style chat bubbles, quick buttons for jokes, roasts, motivation, DSA, reel ideas
- Explains concepts with examples: binary search, API, Docker, Git, OOP, ML, LLM…
- Answers hardware questions: CPU, RAM, GPU, SSD, WiFi, battery, binary…
- Paste code — puppy explains what it does
- Maths, time, date, placement and resume guidance
- Polite scolding for abusive or wrong requests: *"Bhai, ye achhi baat nahi hai"* 🐶
- Non-tech questions get an honest reply: *"Ye meri capability ke bahar hai"*

### 🤖 Optional LLM Brain
Want real AI answers? Add your own API key inside the app:

**Right-click → Dev Dost tools → 🔑 LLM API key set karo → paste your Groq key**

- Supports **Groq** (Llama 3.3), **Gemini**, and **OpenAI** keys
- The key stays only on your laptop — never in the code, never in this repo
- No key? No problem. The built-in offline brain still answers tech questions
- Built-in **LLM test** button tells you if your key is working, and why not

### 🕵️ Error Detective
Copy any error and the puppy pops up with a Hinglish explanation and fix:

Python `ModuleNotFoundError` · Java `NullPointerException` · JS `ReferenceError` ·
C/C++ segmentation fault · SQL syntax errors · Docker, npm, pip, Spring, React,
HTTP 401/403/404/500, CORS, merge conflicts, and more. Everything runs locally —
your clipboard never leaves your computer.

### 🎮 Fun Stuff
- Feed, pet, XP, levels, achievements, daily streak, water counter
- Costumes: sunglasses (Level 1, click to wear, click again to remove), party cap,
  Probably Compiling hoodie, graduation cap, raincoat, Santa cap, hero cape
- Evolution: golden collar at Level 5, Hero Puppy at Level 10
- Treat-catching game, ball fetch, hide & seek
- Pomodoro focus mode with a distraction guard (YouTube/Instagram open = puppy stares 👀)
- Todo manager, daily DSA question + reel idea, nightly check-in
- Festival modes: Diwali, Holi, birthday
- The puppy stays in its corner and **never disappears**

---

## 🚀 Quick Start

### Requirements
- Windows
- [Python 3](https://www.python.org/downloads/) — tick **"Add Python to PATH"** while installing
- That's it. Zero libraries to install.

### Run it
```bat
run_puppy.bat
```
Double-click it. The puppy appears in the bottom-right corner. 🐶

### Try demo mode
```bat
run_demo.bat
```
Reminders every 25 seconds and all costumes unlocked — perfect for recording.

### Start with Windows
```bat
install_autostart.bat
```

### Stop the puppy
Right-click the puppy → **Bye puppy**, or double-click `stop_puppy.bat`,
or run in Command Prompt:
```bat
taskkill /IM pythonw.exe /F
```

---

## 🖱️ How to use

| Action | What happens |
|---|---|
| Right-click / double-click puppy | Menu opens above the puppy |
| ⏰ Apna reminder lagao | Add your own reminder, your timing |
| 🕐 Reminder timing set karo | Set every reminder's timing yourself |
| 💬 Puppy se chat karo | Hinglish chat with your Dev Dost |
| Click puppy | Pet it |
| Drag puppy | Move it anywhere |
| Copy an error | Error Detective explains it |

---

## 🛠️ How it works

- **Single file:** `puppy_pet.py` — pure Python standard library (Tkinter)
- **Assets:** transparent PNGs in `assets/`, costumes pre-composited onto the puppy
  so it can never vanish behind a layer
- **Data:** your stats, habits and settings live in a local `data.json`
- **Privacy:** clipboard reading, chat and reminders are 100% local.
  The only optional network call is the LLM API, using **your own** key

```
puppy-habit-pet/
├── puppy_pet.py          # the whole app
├── run_puppy.bat         # start the puppy
├── run_demo.bat          # demo mode
├── stop_puppy.bat        # stop the puppy
├── install_autostart.bat # start with Windows
├── assets/               # puppy + costume images
└── docs/screenshots/     # README screenshots
```

---

## ❤️ Open Source

This project is open source under the [MIT License](LICENSE).
Fork it, remix it, make your own desktop dost. Pull requests and ideas are welcome!

Built with ❤️ by [Navin Karavade](https://github.com/navin-oss) ·
Probably Compiling on Instagram [@probablycompiling](https://www.instagram.com/probablycompiling)

> **Probably Compiling... definitely cute.** 😎
