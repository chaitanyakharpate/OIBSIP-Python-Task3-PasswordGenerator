# SecurePass — Random Password Generator

A production-quality desktop application for generating cryptographically secure random passwords. Built with Python and Tkinter as part of the **Oasis Infobyte Python Programming Internship – Task 3 (Advanced Tier)**.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Project Overview

**SecurePass** is a modern desktop password generator that creates strong, random passwords using Python's `secrets` module — the cryptographically secure alternative to `random`. The application features a polished GUI, real-time strength analysis, clipboard integration, and in-memory password history.

Designed with clean architecture principles (SOLID, modular design, separation of concerns), this project demonstrates professional Python desktop development suitable for internship portfolio evaluation.

---

## Features

### Core Password Generation
- Cryptographically secure generation via `secrets` (never `random`)
- Configurable password length (minimum 8, up to 128 characters)
- Character type selection: Uppercase, Lowercase, Numbers, Symbols
- At least two character types required
- Guaranteed inclusion of at least one character from each selected category
- Optional exclusion of ambiguous characters (`0`, `O`, `1`, `I`, `l`)

### Modern GUI
- Professional, responsive Tkinter interface
- Password display field with monospace font
- Synchronized length slider and spinbox
- Rounded-style action buttons with hover effects
- Real-time password strength indicator with colored progress bar
- Scrollable password history panel (last 5 passwords, in-memory only)
- Status bar with contextual feedback

### Password Strength Analyzer
- Evaluates strength as **Weak**, **Medium**, **Strong**, or **Very Strong**
- Based on password length, character diversity, and entropy estimation
- Visual colored progress bar with detailed metrics

### Clipboard Integration
- One-click **Copy Password** button
- Automatic clipboard copy after generation
- Confirmation dialogs for successful operations
- Graceful handling of clipboard failures

### Input Validation & Error Handling
- Invalid length detection
- Minimum character type enforcement
- Clipboard failure recovery
- Application never crashes on unexpected errors

---

## Screenshots

> Place application screenshots in `assets/screenshots/` before uploading to GitHub.

| Main Window | Strength Indicator |
|:-----------:|:------------------:|
| *(Add screenshot here)* | *(Add screenshot here)* |

---

## Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Steps

1. **Clone or download** the project:
   ```bash
   git clone https://github.com/yourusername/Python-Task3-PasswordGenerator.git
   cd Python-Task3-PasswordGenerator
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run

```bash
python main.py
```

The SecurePass window will open. Configure your options, click **Generate Password**, and the password will appear in the display field and be copied to your clipboard automatically.

---

## Technologies Used

| Technology | Purpose |
|------------|---------|
| **Python 3.10+** | Core language |
| **Tkinter / ttk** | Desktop GUI framework |
| **secrets** | Cryptographically secure random generation |
| **string** | Character set definitions |
| **pyperclip** | Cross-platform clipboard access |
| **typing** | Static type hints |

---

## Folder Structure

```
Python-Task3-PasswordGenerator/
│
├── main.py              # Application entry point
├── gui.py               # Tkinter GUI and event handling
├── generator.py         # Secure password generation logic
├── strength.py          # Password strength analyzer
├── clipboard.py         # Clipboard operations
├── constants.py         # App constants, colors, character sets
├── utils.py             # Validation and utility functions
│
├── requirements.txt     # Python dependencies
├── README.md            # Project documentation
├── LICENSE              # MIT License
├── .gitignore           # Git ignore rules
│
└── assets/
    ├── screenshots/     # Application screenshots
    └── icons/           # Application icons
```

---

## Security Considerations

- **Cryptographic randomness**: All passwords are generated using Python's `secrets` module, which is designed for security-sensitive applications.
- **No persistent storage**: Passwords are stored only in memory (history limited to 5 entries) and are never written to disk.
- **Character guarantee**: Every generated password contains at least one character from each selected category, ensuring complexity requirements are met.
- **Entropy estimation**: Strength analysis uses Shannon entropy approximation to provide meaningful security feedback.
- **Ambiguous character exclusion**: Optional filtering removes visually similar characters to reduce transcription errors.

> **Note**: This tool generates passwords locally on your machine. No data is transmitted over the network.

---

## Future Improvements

- [ ] Export password history to encrypted file
- [ ] Custom character set configuration
- [ ] Passphrase generation mode (word-based)
- [ ] Dark mode theme toggle
- [ ] System tray integration
- [ ] Password policy presets (e.g., "Banking", "Wi-Fi")
- [ ] Unit test suite with pytest
- [ ] Cross-platform packaging with PyInstaller

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## Author

**Your Name**
- Oasis Infobyte Python Programming Internship — Task 3
- GitHub: [@yourusername](https://github.com/yourusername)

---

<p align="center">
  Built with Python & Tkinter · Secure by Design
</p>
