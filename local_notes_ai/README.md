# Local AI Notes Assistant

A clean, modern Windows desktop application that acts as a local AI assistant for your personal notes using LM Studio.

## Features
- **Folder Selection**: Scan local folders for `.txt` and `.md` notes.
- **Contextual Chat**: Ask questions about your notes.
- **Quick Actions**: Summarize, create action plans, or get learning recommendations.
- **Modern Dark Theme**: User-friendly dark interface built with PySide6.
- **Privacy Focused**: All processing is done locally via LM Studio. No cloud APIs used.

## Requirements
- Python 3.8+
- [LM Studio](https://lmstudio.ai/) running locally.

## Installation

1. Clone or download this project.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to use

1. **Start LM Studio**:
   - Open LM Studio.
   - Load a model of your choice.
   - Go to the **Local Server** tab (↔️ icon).
   - Click **Start Server**. Ensure it's running on `http://localhost:1234`.

2. **Run the App**:
   ```bash
   python app.py
   ```

3. **Select Notes**:
   - Click "Select Notes Folder" and choose a folder containing your text or markdown files.
   - Use the chat or quick action buttons to interact with your notes.

## Building a Windows .exe

To package the application into a single executable file for Windows:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Build the app:
   ```bash
   pyinstaller --noconsole --onefile app.py
   ```
3. Find the `.exe` in the `dist` folder.

## Troubleshooting

- **Connection Error**: Ensure LM Studio local server is started and accessible at `http://localhost:1234`.
- **No Response**: Verify that a model is actually loaded and ready in LM Studio.
- **No Notes Found**: Check that your notes have `.txt` or `.md` extensions.
