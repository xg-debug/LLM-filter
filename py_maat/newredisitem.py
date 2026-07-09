import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import maat
import time
from pydantic import BaseModel, Field
from pathlib import Path
current_file_path = Path(__file__)
class MyHandler(FileSystemEventHandler):
    def __init__(self, compile_id, group_id, item_id):
        self.compile_id = compile_id
        self.group_id = group_id
        self.item_id = item_id
    def on_modified(self, event):
        result_path = current_file_path/'result.csv'
        if event.src_path == result_path:
            print("csv文件被修改了")
            # 初始化maat实例，初始化调用c++函数的实例，需要调用c++的函数的都要调用lib.XXXX进行调用
            time.sleep(10)
            #self.compile_id,self.group_id,self.item_id=maat.LoadDataInRedis(self.compile_id,self.group_id,self.item_id)
            self.compile_id,self.group_id,self.item_id=maat.LoadDataInRedis(self.compile_id,self.group_id,self.item_id)
print("---------------")
tree_table_id=maat.reLoadDataInRedis()
print("---------------")
compile_id,group_id,item_id=tree_table_id  
event_handler = MyHandler(compile_id,group_id,item_id)
observer = Observer()
observer.schedule(event_handler, path=current_file_path.parent, recursive=False)
observer.start()

try:
       while True:
                  time.sleep(1)
except KeyboardInterrupt:
       observer.stop()
          
observer.join()
