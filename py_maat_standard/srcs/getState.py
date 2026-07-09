# coding=UTF-8
import re
from datetime import datetime
import redis
from py_maat_standard.srcs import redisConnection,replaceSensity
from py_maat_standard.includes.init_args_n import *


# 返回state的功能函数，
def getState(results):
    r = redis.Redis(redis_ip, port=redis_port, db=redis_db)
    # 查询数据
    Trigger = sensityTrigger[:]
    sensityName = []
    regexSensityID = []
    for compile_id in results:
        if int(compile_id) == 0:
            break
        key = prefix_compile_key + str(compile_id)
        # print(key)
        if r.get(key) is not None:
            value = (r.get(key)).decode('utf-8')
        else:
            continue
        #例子：2010\t0\t0\t0\t0\t0\t高_监管部门下发_习近平+登基___登基\t1\t1\t0.0
        valueSegments=value.split("\t")
        # 把compile表的一行取出来，把下标为6的用户自定义字段拿出来用
        valueSegment = valueSegments[6]
        if (len(valueSegment.split('_'))!=7) & (valueSegment.split('_')[0] not in sensityType):  
            regexSensityID.append(compile_id)
            print("数据格式有错误")
            continue
        # 记录下命中规则对应的根敏感词
        sensityroot = (valueSegment.split("_"))[-1]
        sensityName.append(sensityroot)
    return sensityName



def evaluateSensitivity(user_defind, Trigger):
    sensity = (user_defind.split("_"))[0]
    # sensityName.append((valueSegment.split("_"))[-1])
    if sensity in sensityType:
        index = sensityType.index(sensity)
        Trigger[index] -= 1
    return Trigger


def evaluateTimeEffectiveness(user_defind, Trigger):

    startTime = (user_defind.split("_"))[3]
    endTime = (user_defind.split("_"))[4]
    # 防止数据集含有不正确的数据格式，直接结束校验
    if (str(startTime) == '') | (str(endTime) == ''):
        return Trigger
    # 数据格式有问题，提取其中包含日期的部分
    startTime = re.search(r"\d{4}/\d+/\d+", str(startTime))
    endTime = re.search(r"\d{4}/\d+/\d+", str(endTime))
    if startTime:
        startTime = startTime.group(0)
    if endTime:
        endTime = endTime.group(0)
    date_format = "%Y/%m/%d"

    if (str(startTime) == "0000/00/00") & (str(endTime) == "0000/00/00"):
        return Trigger
    elif str(startTime) == "0000/00/00":
        endTime = datetime.strptime(endTime, date_format)
        if datetime.now() < endTime:
            Trigger[0] -= 1
    elif str(endTime) == "0000/00/00":
        startTime = datetime.strptime(startTime, date_format)
        if datetime.now() > startTime:
            Trigger[0] -= 1
    else:
        startTime = datetime.strptime(startTime, date_format)
        endTime = datetime.strptime(endTime, date_format)
        if (startTime < datetime.now()) and (datetime.now() < endTime):
            Trigger[0] -= 1
    return Trigger


def getItem_id2Keyword(state, n_hit_result, lib, ffi):
    n_groups = 128
    groups = ffi.new("struct maat_hit_group[]", n_groups)
    ret = lib.maat_state_get_hit_groups(state, 2, groups, n_groups)
    if int(n_hit_result[0])==0:
        print("命中策略的数量::::::::::::::::::::::::::::::::::::::::::::::", n_hit_result[0])
    if int(ret) == 0:
        return None
    items_id = []
    # print("命中敏感词的数量：", ret)
    for i in range(ret):
        items_id.append(groups[i].item_id)
    hit_keywords = redisConnection.Item_id2Keyword(items_id)
    return hit_keywords

