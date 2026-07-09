from pydantic import BaseModel, Field
import time
from includes import head_n, init_args_n
from cffi import FFI
from srcs import loadData, output, replaceSensity, getState

def connectRedis():
    _shared_maat_inst, lib, ffi = head_n.initSetting_no()
    return _shared_maat_inst, lib, ffi


def reLoadDataInRedis():
    # 初始化maat实例，初始化调用c++函数的实例，需要调用c++的函数的都要调用lib.XXXX进行调用
    _shared_maat_inst, lib, ffi = head_n.initSetting()
    # 加载data.csv数据进redis里面
    tree_table_id=loadData.loadRawData(_shared_maat_inst, lib, ffi,init_args_n.START_COMPILE_ID,init_args_n.START_GROUP_ID,init_args_n.START_ITEM_ID)
    time.sleep(2)
    return tree_table_id


_shared_maat_inst, lib, ffi = reLoadDataInRedis()
myData = loadData.getData(init_args_n.dataPATH)
# for line in myData:
#     maat.maat_result(data_get.source_ids, [[line[1]]], _shared_maat_inst, lib, ffi)