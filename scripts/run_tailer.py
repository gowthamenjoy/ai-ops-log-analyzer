from core.storage import init_db
from core.tailer import tail_file

if __name__ == "__main__":
    init_db()
    tail_file("logs/sample.log")
