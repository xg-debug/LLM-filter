# coding=UTF-8
import time
import os
import redis
from . import redisConnection
import pandas as pd
import numpy as np
from py_maat.include import head, init_args
import csv

def getRedis():
    r2 = redis.Redis(init_args.redis_ip, port=init_args.redis_port, db=init_args.redis_db+1)
    r1 = redis.Redis(init_args.redis_ip, port=init_args.redis_port, db=init_args.redis_db)
    return r1,r2

# 转化excel格式
def flushResult():
    with open(init_args.dataPATH, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([])

def excel_to_csv(excel_file, csv_file):
    # 读取Excel文件
    df = pd.read_excel(excel_file)
    # 将数据保存为CSV文件
    df.to_csv(csv_file, index=False)

# 加载data.csv文件
def getData(dataPath):
    data = np.loadtxt(dataPath, dtype='str', delimiter=',')
    return data

# 把data.csv文件加载到redis里面。
def loadRawData(maat_inst, lib, ffi,Start_comiple_id,Start_group_id,Start_item_id):
    table_name = head.transChar(ffi, init_args.item_name)
    thread_id = 0
    state = lib.maat_state_new(maat_inst, thread_id)
    compile_table_name = head.transChar(ffi, init_args.compile_name)
    g2c_table_name = head.transChar(ffi, init_args.group_name)
    g2g_table_name = head.transChar(ffi, init_args.g2g_table_name)
    myData = getData(init_args.dataPATH)
    compile_id = Start_comiple_id
    group1_id = Start_group_id
    item1_id = Start_item_id
    sensitiveName = ""
    line_count=0
    for line in myData:
        line_count+=1
        if line_count%1000==0:
            print("line_count:",line_count)
        #获取当前派生词
        keyword = line[1]
        #定义用户自定义字段
        otherInformation = '_'.join(line[2:8])+"_"+line[0]
        #查询当前类别是否存在，存在则代表singlegroup_id存在（也就是非组合形式出现）
        if str(line[0])=='':
            continue
        nameFlag = redisConnection.findReplicationSensityName(line[0])
        if nameFlag is None:
            single_group1_id = -1
            single_compile_id = -1
            sensitiveName = line[0]
            segment = 1
            if keyword.find('+') == -1:
                compile_id += 1
                single_compile_id = compile_id
                get_group_id = redisConnection.findReplication(
                    keyword)  # None未重复，存在group_id就重复
                #item存在，此时关键词属于本根敏感词的组合形式(√)，或者其他根敏感词的组合形式(√)或非组合形式(√)
                if get_group_id != -1:
                    single_group1_id = get_group_id
                    ret = redisConnection.group2compile_table_set_line(
                        maat_inst, g2c_table_name, 1, single_group1_id, compile_id, 0, "null", segment, 0, ffi, lib)
                else:
                    item1_id += 1
                    group1_id += 1
                    single_group1_id = group1_id
                    ret = redisConnection.group2compile_table_set_line(
                        maat_inst, g2c_table_name, 1, group1_id, compile_id, 0, "null", segment, 0, ffi, lib)
                    ret = redisConnection.expr_table_set_line(
                        maat_inst, table_name, 1, item1_id, group1_id, keyword, 0, 0, 0, 0, ffi, lib)
                ret = redisConnection.compile_table_set_line(
                    maat_inst, compile_table_name, 1, single_compile_id, otherInformation, segment, 0, ffi, lib)
                redisConnection.setSensityName(
                    sensitiveName, single_compile_id, single_group1_id)
            else:
                keywordArray = keyword.split('+')
                compile_id += 1
                for keywordSegment in keywordArray:
                    get_group_id = redisConnection.findReplication(
                        keywordSegment)
                    if get_group_id != -1:
                        ret = redisConnection.group2compile_table_set_line(
                            maat_inst, g2c_table_name, 1, get_group_id, compile_id, 0, "null", segment, 0, ffi, lib)
                    else:
                        group1_id += 1
                        item1_id += 1
                        ret = redisConnection.group2compile_table_set_line(
                            maat_inst, g2c_table_name, 1, group1_id, compile_id, 0, "null", segment, 0, ffi, lib)
                        ret = redisConnection.expr_table_set_line(
                            maat_inst, table_name, 1, item1_id, group1_id, keywordSegment, 0, 0, 0, 0, ffi, lib)
                    segment += 1
                segment -= 1
                ret = redisConnection.compile_table_set_line(
                    maat_inst, compile_table_name, 1, compile_id, otherInformation, segment, 0, ffi, lib)
                group1_id+=1
                compile_id+=1
                redisConnection.setSensityName(
                    sensitiveName, compile_id, group1_id)
        else:
            single_compile_id, single_group1_id = nameFlag.split("_")
            if keyword.find('+') == -1:
                get_group_id = redisConnection.findReplication(keyword)
                # 此时item表存在重复（例子：第一行是xdd【group_id：1】+国家【2】(compile_id：10)，第二行是X主席【3】(compile_id:11)，第三行是xdd【1,3】.就出现问题了）,添加group行(3,10..1) 
                # if int(get_group_id) != int(single_group1_id):
                #     item1_id += 1
                #     print("重复设置：",keyword)
                #     ret = redisConnection.expr_table_set_line(
                #         maat_inst, table_name, 1, item1_id, single_group1_id, keyword, 0, 0, 0, 0, ffi, lib)

                if int(get_group_id) == -1:
                    item1_id += 1
                    ret = redisConnection.expr_table_set_line(
                        maat_inst, table_name, 1, item1_id, single_group1_id, keyword, 0, 0, 0, 0, ffi, lib)
                elif int(get_group_id) != int(single_group1_id):
                    print("item已经存在，但是single_group_id存在，那么group_id就会冲突",keyword)
                    ret = redisConnection.group2group_table_set_line(
                            maat_inst, g2g_table_name, 1,int(single_group1_id), int(get_group_id),  0, 0, ffi, lib)
                    ret = redisConnection.group2compile_table_set_line(
                            maat_inst, g2c_table_name, 1, int(single_group1_id), int(single_group1_id), 0, "null", 1, 0, ffi, lib)
            else:
                keywordArray = keyword.split('+')
                compile_id += 1
                segment_2 = 1
                for keywordSegment in keywordArray:
                    get_group_id = -1
                    get_group_id = redisConnection.findReplication(
                        keywordSegment)

                    if get_group_id != -1:
                        ret = redisConnection.group2compile_table_set_line(
                            maat_inst, g2c_table_name, 1, get_group_id, compile_id, 0, "null", segment_2, 0, ffi, lib)
                        segment_2 += 1
                        continue
                    group1_id += 1
                    item1_id += 1

                    ret = redisConnection.group2compile_table_set_line(
                        maat_inst, g2c_table_name, 1, group1_id, compile_id, 0, "null", segment_2, 0, ffi, lib)
                    ret = redisConnection.expr_table_set_line(
                        maat_inst, table_name, 1, item1_id, group1_id, keywordSegment, 0, 0, 0, 0, ffi, lib)
                    segment_2 += 1
                segment_2 -= 1
                ret = redisConnection.compile_table_set_line(
                    maat_inst, compile_table_name, 1, compile_id, otherInformation, segment_2, 0, ffi, lib)
    lib.maat_state_free(state)
    state = None
    return [compile_id,group1_id,item1_id]

# 正则表达式的规则也加载到redis里面，但是由于数据过少，也没有专门的数据，目前就直接写死在代码里面


def loadRegex(maat_inst, lib, ffi,REGEX_Start_comiple_id,REGEX_Start_group_id,REGEX_Start_item_id):

    table_name = head.transChar(ffi, init_args.item_name)
    compile_table_name = head.transChar(ffi, init_args.compile_name)
    g2c_table_name = head.transChar(ffi, init_args.group_name)

    data = init_args.regxALL
    for key, value in zip(range(1, len(data)+1), data):
        # print(key,"---------",value)
        ret = redisConnection.compile_table_set_line(
            maat_inst, compile_table_name, 1, REGEX_Start_comiple_id + key, value, 1, 0, ffi, lib)
        ret = redisConnection.group2compile_table_set_line(
            maat_inst, g2c_table_name, 1, REGEX_Start_group_id + key, REGEX_Start_comiple_id + key, 0, "null", 1, 0, ffi, lib)
        ret = redisConnection.expr_table_set_line(
            maat_inst, table_name, 1, REGEX_Start_item_id + key, REGEX_Start_group_id + key, value, 2, 0, 0, 0, ffi, lib)


def saveOutput(data):
    # 获取当前时间戳
    current_time = time.time()
    # 将时间戳转换为本地时间
    local_time = time.localtime(current_time)
    # 格式化日期
    formatted_date = time.strftime("%Y_%m_%d", local_time)
    filename = init_args.recordPath+'record_'+str(formatted_date)+".csv"
    file_exists = os.path.isfile(filename)
    with open(filename, 'a', newline='') as file:
        writer = csv.writer(file)
        # 如果文件不存在，则写入表头
        if not file_exists:
            header = data.keys()
            writer.writerow(header)
        # 写入数据行
        writer.writerow(data.values())