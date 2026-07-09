from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import subprocess
import time
from pathlib import Path
import os
dir = Path(__file__).parent
class MyHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.src_path == os.path.join(dir, 'rawwords.xlsx'):
            print("xlsx文件被修改了")
            time.sleep(5)
            subprocess.call(["python", "main.py", "xlsx"])
        if event.src_path == os.path.join(dir, 'rawwords.xls'):
            print("xls文件被修改了")
            time.sleep(5)
            subprocess.call(["python", "main.py", "xls"])
        if event.src_path == os.path.join(dir, 'rawwords.csv'):
            print("csv文件被修改了")
            time.sleep(5)
            subprocess.call(["python", "main.py", "csv"])


event_handler = MyHandler()
observer = Observer()
observer.schedule(event_handler, path=dir, recursive=False)
observer.start()


try:
   while True:
       time.sleep(1)
except KeyboardInterrupt:
   observer.stop()

observer.join()
