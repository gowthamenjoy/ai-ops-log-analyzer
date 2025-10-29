from core.ingestor import read_logs
from core.storage import init_db

if __name__ == "__main__":
    # pointing to the sample log file
    init_db()
    read_logs("logs/sample.log")
