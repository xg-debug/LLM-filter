from pathlib import Path
import os
# coding=UTF-8
redis_ip = "127.0.0.1".encode("utf-8")
redis_port = 6379
redis_db = 5
projectPATH = Path(__file__).parent.parent
libPATH = os.path.join(projectPATH, 'lib/libmaat4.so')
logPATH = os.path.join(projectPATH, 'log/maat_python.log').encode("utf-8")
recordPath=os.path.join(projectPATH, 'log/')
table_info_path = os.path.join(projectPATH, 'demo_table_info.conf').encode("utf-8")
dataPATH = os.path.join(projectPATH, 'result.csv')


compile_name = "COMPILE"
group_name = "GROUP2COMPILE"
item_name = "item_keyword"
g2g_table_name="GROUP2GROUP"

prefix_compile_key = 'EFFECTIVE_RULE:'+compile_name+','
prefix_group_key = 'EFFECTIVE_RULE:'+group_name+','
prefix_item_key = 'EFFECTIVE_RULE:'+item_name+','


sensityType = ['极高', "高", "中", "低"]
sensityTrigger = [1, 1, 3, 5]
state = [-1, 1, 0]

regxALL = []

START_COMPILE_ID = 1000
START_GROUP_ID = 1000
START_ITEM_ID = 1000
ARRAY_SIZE = 10
HIT_PATH_SIZE = 128
WAIT_FOR_EFFECTIVE_S = 2

REGEX_START_COMPILE_ID = 0
REGEX_START_GROUP_ID = 0
REGEX_START_ITEM_ID = 0