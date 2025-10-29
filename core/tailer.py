import io
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from core.ingestor import process_line
from core.storage import insert_event

class FileGrowHandler(FileSystemEventHandler):
    """
    Watches a single file for growth and reads ONLY the newly appended bytes.
    WHY: Efficient tailing. We avoid re-reading the whole file on each change.
    """
    def __init__(self, file_path: Path):
        super().__init__()
        self.file_path = file_path
        self._pos = 0  # last read position

        # Initialize position at current end-of-file (so we only read new lines)
        if self.file_path.exists():
            self._pos = self.file_path.stat().st_size

    def on_modified(self, event):
        # Only care about our target file
        if Path(event.src_path) != self.file_path:
            return

        # Read newly appended bytes
        try:
            with open(self.file_path, "rb") as f:
                f.seek(self._pos)
                chunk = f.read()
                self._pos = f.tell()
        except FileNotFoundError:
            # If file rotated/removed, skip gracefully
            return

        if not chunk:
            return

        # Decode and split into lines; handle partial lines safely
        text = chunk.decode("utf-8", errors="replace")
        buf = io.StringIO(text)
        for raw in buf:
            line = raw.rstrip("\r\n")
            if not line:
                continue
            evt = process_line(line)
            if evt:
                insert_event(evt)

def tail_file(file_path: str):
    """
    Start a watchdog observer on the file's directory.
    WHY: File system events tell us exactly when to read more data.
    """
    target = Path(file_path).resolve()
    handler = FileGrowHandler(target)
    observer = Observer()
    observer.schedule(handler, str(target.parent), recursive=False)
    observer.start()
    print(f"👀 Tailing: {target} (Ctrl+C to stop)")
    try:
        while True:
            observer.join(1)  # keep main thread alive
    except KeyboardInterrupt:
        print("Stopping tail...")
        observer.stop()
    observer.join()
