import os

class NotesLoader:
    @staticmethod
    def scan_folder(folder_path):
        """
        Scans the folder for .txt and .md files.
        :param folder_path: Path to the local folder.
        :return: List of absolute file paths.
        """
        notes = []
        if not os.path.isdir(folder_path):
            raise ValueError(f"The path {folder_path} is not a valid directory.")

        for root, dirs, files in os.walk(folder_path):
            for file in files:
                if file.endswith(('.txt', '.md')):
                    notes.append(os.path.join(root, file))
        return notes

    @staticmethod
    def read_file(file_path):
        """
        Reads the content of a single file.
        :param file_path: Path to the file.
        :return: Content of the file as string.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            raise Exception(f"Failed to read file {file_path}: {e}")

    @staticmethod
    def combine_notes(file_paths, max_chars=10000):
        """
        Reads and combines multiple notes into a single context string.
        :param file_paths: List of file paths to read.
        :param max_chars: Maximum total characters for the context.
        :return: Combined context string.
        """
        context = ""
        for path in file_paths:
            filename = os.path.basename(path)
            content = NotesLoader.read_file(path)
            note_text = f"--- Note: {filename} ---\n{content}\n\n"

            if len(context) + len(note_text) > max_chars:
                # If adding the next note exceeds limit, we can either stop or clip.
                # Stopping for now to avoid partial notes in context.
                break
            context += note_text

        return context
