import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QListWidget, QFileDialog,
    QLabel, QLineEdit, QSplitter, QFrame, QMessageBox
)
from PySide6.QtCore import Qt, Signal, Slot, QThread, QObject
from PySide6.QtGui import QTextCursor
from notes_loader import NotesLoader
from lmstudio_client import LMStudioClient

class AIWorker(QObject):
    finished = Signal(str)
    error = Signal(str)

    def __init__(self, client, system_prompt, user_prompt):
        super().__init__()
        self.client = client
        self.system_prompt = system_prompt
        self.user_prompt = user_prompt

    def run(self):
        try:
            response = self.client.ask(self.system_prompt, self.user_prompt)
            self.finished.emit(response)
        except Exception as e:
            self.error.emit(str(e))

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Local AI Notes Assistant")
        self.resize(1200, 800)

        # Initialize components
        self.notes_loader = NotesLoader()
        self.lm_client = LMStudioClient()
        self.current_folder = ""
        self.found_files = []

        # Setup UI
        self.setup_ui()
        self.apply_styles()

    def apply_styles(self):
        dark_qss = """
        QMainWindow {
            background-color: #1e1e1e;
        }
        QWidget {
            background-color: #1e1e1e;
            color: #d4d4d4;
            font-family: 'Segoe UI', sans-serif;
            font-size: 14px;
        }
        QTextEdit {
            background-color: #252526;
            border: 1px solid #3e3e42;
            border-radius: 4px;
            padding: 10px;
            color: #d4d4d4;
        }
        QLineEdit {
            background-color: #3c3c3c;
            border: 1px solid #3e3e42;
            border-radius: 4px;
            padding: 8px;
            color: #ffffff;
        }
        QListWidget {
            background-color: #252526;
            border: 1px solid #3e3e42;
            border-radius: 4px;
        }
        QPushButton {
            background-color: #0e639c;
            color: white;
            border: none;
            padding: 8px 15px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #1177bb;
        }
        QPushButton:pressed {
            background-color: #094771;
        }
        QLabel {
            font-weight: bold;
            margin-top: 10px;
            margin-bottom: 5px;
        }
        QSplitter::handle {
            background-color: #3e3e42;
        }
        """
        self.setStyleSheet(dark_qss)

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Main Splitter
        self.main_splitter = QSplitter(Qt.Horizontal)

        # 1. Left Sidebar: Folder Selection and File List
        self.sidebar = QWidget()
        sidebar_layout = QVBoxLayout(self.sidebar)

        self.btn_select_folder = QPushButton("Select Notes Folder")
        self.btn_select_folder.clicked.connect(self.select_folder)
        sidebar_layout.addWidget(self.btn_select_folder)

        sidebar_layout.addWidget(QLabel("Found Notes:"))
        self.file_list_widget = QListWidget()
        sidebar_layout.addWidget(self.file_list_widget)

        # 2. Center Panel: Chat Window
        self.chat_panel = QWidget()
        chat_layout = QVBoxLayout(self.chat_panel)

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        chat_layout.addWidget(self.chat_display)

        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Ask about your notes...")
        self.input_field.returnPressed.connect(self.send_question)
        self.btn_send = QPushButton("Send")
        self.btn_send.clicked.connect(self.send_question)
        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.btn_send)
        chat_layout.addLayout(input_layout)

        # 3. Right Panel: Recommendations
        self.right_panel = QWidget()
        right_layout = QVBoxLayout(self.right_panel)

        right_layout.addWidget(QLabel("Quick Actions"))

        actions = [
            ("Summarize my notes", "Summarize the key points from my notes."),
            ("Learning recommendations", "Based on my notes, what should I learn next?"),
            ("Create an action plan", "Create an action plan based on these notes."),
            ("Find project ideas", "Suggest some project ideas based on my notes."),
            ("Career suggestions", "Give me career-related suggestions based on these notes.")
        ]

        for text, prompt in actions:
            btn = QPushButton(text)
            btn.clicked.connect(lambda checked, p=prompt: self.quick_action(p))
            right_layout.addWidget(btn)

        right_layout.addStretch()

        # Add to main splitter
        self.main_splitter.addWidget(self.sidebar)
        self.main_splitter.addWidget(self.chat_panel)
        self.main_splitter.addWidget(self.right_panel)

        # Set initial sizes for splitter
        self.main_splitter.setStretchFactor(0, 1)
        self.main_splitter.setStretchFactor(1, 3)
        self.main_splitter.setStretchFactor(2, 1)

        main_layout.addWidget(self.main_splitter)

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Notes Folder")
        if folder:
            self.current_folder = folder
            self.refresh_file_list()

    def refresh_file_list(self):
        try:
            self.found_files = self.notes_loader.scan_folder(self.current_folder)
            self.file_list_widget.clear()
            if not self.found_files:
                QMessageBox.information(self, "No Notes Found", "The selected folder contains no .txt or .md files.")
            for file_path in self.found_files:
                self.file_list_widget.addItem(os.path.basename(file_path))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not scan folder: {e}")

    def send_question(self):
        question = self.input_field.text().strip()
        if not question:
            return

        self.chat_display.append(f"<b>You:</b> {question}")
        self.input_field.clear()

        self.process_ai_request(question)

    def quick_action(self, prompt):
        self.chat_display.append(f"<b>Action:</b> {prompt}")
        self.process_ai_request(prompt)

    def process_ai_request(self, user_prompt):
        if not self.found_files:
            QMessageBox.warning(self, "No Context", "Please select a folder with notes first.")
            return

        # Prepare context from notes
        context = self.notes_loader.combine_notes(self.found_files)
        system_prompt = (
            "You are a helpful AI assistant for personal notes. "
            "Use the following notes to answer the user's request. "
            "If the answer is not in the notes, use your general knowledge but mention it's not in the notes.\n\n"
            f"NOTES CONTEXT:\n{context}"
        )

        self.chat_display.append("<i>AI is thinking...</i>")
        self.set_ui_enabled(False)

        # Setup Thread and Worker
        self.thread = QThread()
        self.worker = AIWorker(self.lm_client, system_prompt, user_prompt)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.handle_ai_response)
        self.worker.error.connect(self.handle_ai_error)

        # Cleanup
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def set_ui_enabled(self, enabled):
        self.btn_send.setEnabled(enabled)
        self.input_field.setEnabled(enabled)
        self.btn_select_folder.setEnabled(enabled)

    def handle_ai_response(self, response):
        self.remove_thinking_message()
        self.chat_display.append(f"<b>AI:</b> {response}<br>")
        self.set_ui_enabled(True)

    def handle_ai_error(self, error_msg):
        self.remove_thinking_message()
        QMessageBox.critical(self, "Error", error_msg)
        self.set_ui_enabled(True)

    def remove_thinking_message(self):
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.End)
        cursor.select(QTextCursor.LineUnderCursor)
        cursor.removeSelectedText()
        # Move cursor back to end to ensure append works correctly
        cursor.movePosition(QTextCursor.End)
        self.chat_display.setTextCursor(cursor)
