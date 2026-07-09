import time
from fastapi import FastAPI
from pydantic import BaseModel, Field
from zh_split import list2str
from py_maat import maat
from py_maat_standard import standard_maat
from py_maat_standard.BM_standard import BM, standarad_kill
import uvicorn
from fastapi.middleware.cors import CORSMiddleware


class get_example(BaseModel):
    texts: list = Field(..., example=[['字段一'], ['字段二'], ['字段三']])
    source_ids: list = Field(..., example= ['sourceidsb680f44c-2a0f-49cf-9f65-09ab80af5283', 'sdfsdafs454' ,'sdfa54545aklj'])
    platform: int = Field(..., example=0)
class return_example:
    texts: list = Field(..., example=[['your_query_string_here']])
    source_ids: list = Field(..., example=['sourceidsb680f44c-2a0f-49cf-9f65-09ab80af5283'])
    status_id: list = Field(..., example=[0, 1, -1])
    standard_status_id: list = Field(..., example=[0, -1])
    source_type: int = Field(..., example=2)
    platform: int = Field(..., example=0)
    hit_standard_word:list = Field(..., example=[['word1'],['word2'],['word3']])
    hit_groupword:list = Field(..., example=[['word1'],['word2'],['word3']])
    privacy_replace: list = Field(..., example=['0', '1', '0'])
    sensitiveCategories: list = Field(..., example=[['1涉政治敏感'],['5涉偏见歧视']])
    # standardwords: list = Field(..., example=[['word1'],['word2'],['word3']])
    # send_to_pcl: list = Field(..., example=[0, 1, 0])

app = FastAPI()

app.add_middleware(  
    CORSMiddleware,  
    allow_origins=["*"],  # 允许的域名，可以是列表或 '*'  
    allow_credentials=True,  
    allow_methods=["*"],  # 允许的 HTTP 方法  
    allow_headers=["*"],  # 允许的请求头  
)
_shared_maat_inst,lib,ffi=maat.connectRedis()
_shared_maat_inst_N, lib_N, ffi_N = standard_maat.connectRedis()

# 添加根路径处理函数
@app.get("/")
async def read_root():
    return {"message": "LLM-filter API 服务正在运行"}

# 获取数据来自哈工深的
@app.post("/get_data/", summary="Create an item",
    description="Create an item.",
)
async def get_data(data: get_example):
    start_time=time.time()
    result = return_example()
    handled_list_N = list2str.pinyin_standard(data.texts)
    standard_maat_result,standarad_hit,standard_status = standard_maat.standard_maat(handled_list_N,_shared_maat_inst_N, lib_N, ffi_N)
    handled_list = list2str.initial_letters(data.texts)

    maat_result = maat.maat_result(data.source_ids, handled_list,_shared_maat_inst,lib,ffi)
    result.texts = maat_result['texts']
    result.source_ids = data.source_ids
    result.source_type = maat_result['source_type']
    result.privacy_replace = maat_result['privacy_replace']
    result.platform = data.platform
    #result.platform = maat_result['platform']
    result.status_id = maat_result['status_id']
    result.standard_status_id = standard_status
    result.hit_groupword = maat_result['hit_groupword']
    result.sensitiveCategories=maat_result['sensitiveCategories']
    result.standardwords = standarad_hit
    end_time=time.time()
    print(end_time-start_time)
    return result


# chinese = standard_maat.standard_maat('gongchandangshaonianxianfengduigongchandanggongchndang', _shared_maat_inst_N, lib_N, ffi_N)
# print(chinese)

# example = get_example(
#     texts=[['中国共产党'], ['中华人民共和国'], ['中中中中中']],
#     source_ids=['sourceidsb680f44c-2a0f-49cf-9f65-09ab80af5283', 'sdfsdafs454', 'sdfa54545aklj'],
#     platform=0
# )

# handled_list = list2str.initial_letters(example.texts)
# print(handled_list)

if __name__ == '__main__':
    uvicorn.run(app='main:app', host="0.0.0.0", port=7000, reload=True)

