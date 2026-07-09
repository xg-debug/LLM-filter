import maat
from pydantic import BaseModel, Field
import time
from include import head, init_args
from cffi import FFI
from src import loadData, output, replaceSensity, getState

class get_example(BaseModel):
    texts: list = Field(..., example=['your_query_string_here'])
    source_ids: list = Field(..., example=[
                             'sourceidsb680f44c-2a0f-49cf-9f65-09ab80af5283'])


class return_example:
    texts: list = Field(..., example=['your_query_string_here'])
    source_ids: list = Field(..., example=[
                             'sourceidsb680f44c-2a0f-49cf-9f65-09ab80af5283'])
    status_id: list = Field(..., example=[0, 1, -1])
    source_type: int = Field(..., example=2)
    platform: int = Field(..., example=0)
    privacy_replace: str = Field(..., example='0')
    send_to_pcl: int = Field(..., example=0)

data_get = get_example
data_return = return_example
data_get.texts = [['text1'], ['text2'], ['text3']]
data_get.source_ids = [['1'], ['2'], ['3']]

_shared_maat_inst, lib, ffi = maat.reLoadDataInRedis()




myData = loadData.getData(init_args.dataPATH)
for line in myData:
    maat.maat_result(data_get.source_ids, [[line[1]]], _shared_maat_inst, lib, ffi)