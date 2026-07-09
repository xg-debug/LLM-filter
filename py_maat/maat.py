# coding=UTF-8
from pydantic import BaseModel, Field
import time
from .include import head, init_args
from cffi import FFI
from .src import loadData, output, replaceSensity, getState
import sys




sys.dont_write_bytecode = True
filterState = init_args.state[:]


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
    sensitiveCategories: list = Field(..., example=[["1涉政治敏感"],["5涉偏见歧视"]])
    standardwords: list = Field(..., example=[['word1'],['word2'],['word3']])

data_get = get_example
data_return = return_example
data_get.texts = [['text1'], ['text2'], ['text3']]
data_get.source_ids = [['1'], ['2'], ['3']]

# 调用隐私替换的案例


def connectRedis():
    _shared_maat_inst, lib, ffi = head.initSetting_no()
    return _shared_maat_inst, lib, ffi


def reLoadDataInRedis():
    # 初始化maat实例，初始化调用c++函数的实例，需要调用c++的函数的都要调用lib.XXXX进行调用
    _shared_maat_inst, lib, ffi = head.initSetting()
    # 加载data.csv数据进redis里面
    tree_table_id=loadData.loadRawData(_shared_maat_inst, lib, ffi,init_args.START_COMPILE_ID,init_args.START_GROUP_ID,init_args.START_ITEM_ID)
    # 加载正则表达式进redis里面
    loadData.loadRegex(_shared_maat_inst, lib, ffi,init_args.REGEX_START_COMPILE_ID,init_args.REGEX_START_GROUP_ID,init_args.REGEX_START_ITEM_ID)
    time.sleep(2)
    return tree_table_id


def LoadDataInRedis(compile_id,group_id,item_id):
    # 初始化maat实例，初始化调用c++函数的实例，需要调用c++的函数的都要调用lib.XXXX进行调用
    _shared_maat_inst, lib, ffi = head.initSetting_no()
    # 加载data.csv数据进redis里面
    tree_table_id=loadData.loadRawData(_shared_maat_inst, lib, ffi,compile_id,group_id,item_id)
    loadData.flushResult()
    time.sleep(2)
    return tree_table_id


def maat_result(Source_ids, strA, _shared_maat_inst, lib, ffi):
    num = len(strA)
    print("strA:",strA)
    status_id, privacy_replace, source_type = [], [], []
    Texts = []
    thread_id = 0
    state = lib.maat_state_new(_shared_maat_inst, thread_id)
    print("state:",(state))
    table_id = lib.maat_get_table_id(
        _shared_maat_inst, head.transBytes(init_args.item_name))
    myData = strA
    sensityName = []
    hit_keywords=[]
    sensitiveCategories=[]
    for i in range(num):
        print("--------------------------------------")
        results = ffi.new("long long[]", 100)
        n_hit_result = ffi.new("size_t*",0)
        print("n_hit_result",n_hit_result)
        print(type(n_hit_result))
        # n_hit_result[0] = 0
        tex = str(strA[i])
        keyword = ffi.new("char[]", (tex).encode())
        print("keywordt",keyword)
        lib.maat_state_reset(state)
        ret = lib.maat_scan_string(_shared_maat_inst, table_id, keyword, len(keyword), results, 100, n_hit_result, state)
        print("ret",ret)
        hit_keywords.append(getState.getItem_id2Keyword(state,n_hit_result,lib,ffi))   
        str_text = strA[i][0]
        check = str_text
        print("待审核数据：",strA[i])
        # 此时会获得两个信息，一个是状态，一个是触发到哪些根敏感词
        print("results:",results)
        lastState, sensityNameTem,regexSensityID,sensitiveCategory = getState.getState(results)

        print("lastState:",lastState)
        sensityName.append(sensityNameTem)
        sensitiveCategories.append(sensitiveCategory)
        print("这个可不兴说：",hit_keywords[i])
        if lastState == filterState[0]:
            print("直接过滤掉：",str_text,sensityName[i])
            A = -1
        elif lastState == filterState[1]:
            A = -1
            print("进入敏感区域：",str_text,sensityName[i])
        else:
            # A = 0
            A=0
            print("通行_最终输出：",str_text,sensityName[i])
        for getReturn in regexSensityID:
            str_text = replaceSensity.simpleReplaceSensity(
                getReturn, str_text)
        end_time=time.time()

        # 判断是否发生敏感词替换（1为替换）
        if str_text != check:
            change = 1
        else:
            change = 0

        status_id.append(A)
        privacy_replace.append(change)
        Texts.append([str_text.split(' ')[0]])
    state=None
    data = output.outputStatus(
        Texts, Source_ids, status_id, 2, 0, privacy_replace, sensityName,hit_keywords,sensitiveCategories)
    return data


# connectRedis,reLoadDataInRedis
# reLoadDataInRedis()
# _shared_maat_inst, lib, ffi = connectRedis()
# maat_result(data_get.source_ids, [['皕']], _shared_maat_inst,lib, ffi)
# myData = loadData.getData(init_args.dataPATH)
# for line in myData:
#     maat_result(data_get.source_ids, [[line[1]]], _shared_maat_inst, lib, ffi)
    
# print("end------------")
