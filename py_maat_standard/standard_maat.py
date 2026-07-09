# coding=UTF-8
from pydantic import BaseModel, Field
import time
from .includes import head_n, init_args_n
from cffi import FFI
from .srcs import loadData, output, replaceSensity, getState
import sys
sys.dont_write_bytecode = True
filterState = init_args_n.state[:]

def connectRedis():
    _shared_maat_inst, lib, ffi = head_n.initSetting_no()
    return _shared_maat_inst, lib, ffi

def reLoadDataInRedis():
    # 初始化maat实例，初始化调用c++函数的实例，需要调用c++的函数的都要调用lib.XXXX进行调用
    _shared_maat_inst, lib, ffi = head_n.initSetting()
    # 加载data.csv数据进redis里面
    tree_table_id=loadData.loadRawData(_shared_maat_inst, lib, ffi,init_args_n.START_COMPILE_ID,init_args_n.START_GROUP_ID,init_args_n.START_ITEM_ID)
    # 加载正则表达式进redis里面
    loadData.loadRegex(_shared_maat_inst, lib, ffi,init_args_n.REGEX_START_COMPILE_ID,init_args_n.REGEX_START_GROUP_ID,init_args_n.REGEX_START_ITEM_ID)
    time.sleep(2)
    return tree_table_id


def standard_maat(strB,_shared_maat_inst, lib, ffi):
    num = len(strB)
    thread_id = 0
    sensityName = []
    hit_keywords=[]
    state = lib.maat_state_new(_shared_maat_inst, thread_id)
    table_id = lib.maat_get_table_id(_shared_maat_inst, head_n.transBytes(init_args_n.item_name))
    for i in range(num):
        results = ffi.new("long long[]", 10)
        n_hit_result = ffi.new("size_t*",0)
        tex = str(strB[i])
        keyword = ffi.new("char[]", (tex).encode())
        lib.maat_state_reset(state)
        ret = lib.maat_scan_string(_shared_maat_inst, table_id, keyword, len(keyword), results, 10, n_hit_result, state)
        sensityNameTem = getState.getState(results)
        sensityName.append(sensityNameTem)
    if sensityName is None:
        pass
    else:
        BMresult = BM(strB,sensityName)
        standarad_hit,standard_status = standarad_kill(BMresult,sensityName)
    return sensityName,standarad_hit,standard_status



# BM 匹配算法
def boyerMoore(T: str, p: str) -> int:
    n, m = len(T), len(p)
    
    bc_table = generateBadCharTable(p)              # 生成坏字符位置表
    gs_list = generageGoodSuffixList(p)             # 生成好后缀规则后移位数表
    
    i = 0
    while i <= n - m:
        j = m - 1
        while j > -1 and T[i + j] == p[j]:          # 进行后缀匹配，跳出循环说明出现坏字符
            j -= 1
        if j < 0:
            return i                                # 匹配完成，返回模式串 p 在文本串 T 中的位置
        bad_move = j - bc_table.get(T[i + j], -1)   # 坏字符规则下的后移位数
        good_move = gs_list[j]                      # 好后缀规则下的后移位数
        i += max(bad_move, good_move)               # 取两种规则下后移位数的最大值进行移动
    return -1
            
    
# 生成坏字符位置表
# bc_table[bad_char] 表示坏字符在模式串中最后一次出现的位置
def generateBadCharTable(p: str):
    bc_table = dict()
    
    for i in range(len(p)):
        bc_table[p[i]] = i                          # 更新坏字符在模式串中最后一次出现的位置
    return bc_table

# 生成好后缀规则后移位数表
# gs_list[j] 表示在 j 下标处遇到坏字符时，可根据好规则向右移动的距离
def generageGoodSuffixList(p: str):
    # 好后缀规则后移位数表
    # 情况 1: 模式串中有子串匹配上好后缀
    # 情况 2: 模式串中无子串匹配上好后缀，但有最长前缀匹配好后缀的后缀
    # 情况 3: 模式串中无子串匹配上好后缀，也找不到前缀匹配
    
    m = len(p)
    gs_list = [m for _ in range(m)]                 # 情况 3：初始化时假设全部为情况 3
    suffix = generageSuffixArray(p)                 # 生成 suffix 数组
    
    j = 0                                           # j 为好后缀前的坏字符位置
    for i in range(m - 1, -1, -1):                  # 情况 2：从最长的前缀开始检索
        if suffix[i] == i + 1:                      # 匹配到前缀，即 p[0...i] == p[m-1-i...m-1]
            while j < m - 1 - i:
                if gs_list[j] == m:
                    gs_list[j] = m - 1 - i          # 更新在 j 处遇到坏字符可向后移动位数
                j += 1
        
    for i in range(m - 1):                          # 情况 1：匹配到子串 p[i-s...i] == p[m-1-s, m-1]
        gs_list[m - 1 - suffix[i]] = m - 1 - i      # 更新在好后缀的左端点处遇到坏字符可向后移动位数
    return gs_list

# 生成 suffix 数组
# suffix[i] 表示为以下标 i 为结尾的子串与模式串后缀匹配的最大长度
def generageSuffixArray(p: str):
    m = len(p)
    suffix = [m for _ in range(m)]                  # 初始化时假设匹配的最大长度为 m
    for i in range(m - 2, -1, -1):                  # 子串末尾从 m - 2 开始
        start = i                                   # start 为子串开始位置
        while start >= 0 and p[start] == p[m - 1 - i + start]:
            start -= 1                              # 进行后缀匹配，start 为匹配到的子串开始位置
        suffix[i] = i - start                       # 更新以下标 i 为结尾的子串与模式串后缀匹配的最大长度
    return suffix

def BM(T: list, P: list) -> list:
    BMresult = []
    for num in range(len(T)):
        if not P[num]:  # 更清晰的检查列表是否为空或None
            BMresult.append(None)
            continue
        
        innerresult = []
        for pattern in P[num]:
            match_index = boyerMoore(T[num][0], pattern)
            if match_index != -1:  # 检查是否找到匹配
                matched_text = T[num][0][match_index:match_index+len(pattern)]
                if matched_text:  # 确保匹配文本不为空
                    innerresult.append(matched_text)

        if innerresult:
            BMresult.append(innerresult)
        else:
            BMresult.append(None)

    return BMresult
        
def standarad_kill(BMresult:list,pinyin:list) -> list:
    if len(BMresult) != len(pinyin):
        raise ValueError("The two lists must have the same length.")
    nested_list = []
    standard_status=[]
    for i in range(len(BMresult)):
        if pinyin[i] is not None and len(pinyin[i])>=1:
            if  BMresult[i]  is None:
                nested_list.append(pinyin[i])
                standard_status.append(-1)
                continue
            setBMresult = set(BMresult[i])
            setpinyin = set(pinyin[i])
            difference = list(setBMresult - setpinyin)
            if difference ==[]:
                nested_list.append([])
                standard_status.append(0)
            else:
                nested_list.append(difference)
                standard_status.append(-1)
        else:
            nested_list.append([])
            standard_status.append(0)
    return nested_list,standard_status

# _shared_maat_inst, lib, ffi = reLoadDataInRedis()
# myData = loadData.getData(init_args_n.dataPATH)
