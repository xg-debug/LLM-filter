# coding=UTF-8
from pathlib import Path
import os
redis_ip = "127.0.0.1".encode("utf-8")
redis_port = 6379
redis_db = 9
projectPATH = Path(__file__).parent.parent
libPATH = os.path.join(projectPATH, 'lib/libmaat4.so')
logPATH = os.path.join(projectPATH, 'log/maat_python.log').encode("utf-8")
recordPath=os.path.join(projectPATH, 'log/')
table_info_path = os.path.join(projectPATH, 'demo_table_info.conf').encode("utf-8")
dataPATH = os.path.join(projectPATH, 'result.csv')
#dataPATH = os.path.join(projectPATH, 'data.csv')

compile_name = "COMPILE"
group_name = "GROUP2COMPILE"
item_name = "item_keyword"
g2g_table_name="GROUP2GROUP"

prefix_compile_key = 'EFFECTIVE_RULE:'+compile_name+','
prefix_group_key = 'EFFECTIVE_RULE:'+group_name+','
prefix_item_key = 'EFFECTIVE_RULE:'+item_name+','


sensityType = ['极高', "高", "中", "低"]
sensityTrigger = [1, 1, 10,10]
# sensityTrigger = [5, 3, 3, 5]
state = [-1, 1, 0]

replace_str = "******"

regxALL = [
    "([京津沪渝冀豫云辽黑湘皖鲁新苏浙赣鄂桂甘晋蒙陕吉闽贵粤青藏川宁琼使领]{1}[A-Z]{1}(([0-9]{5}[DF]{1})|([DF]{1}([A-HJ-NP-Z0-9]){1}[0-9]{4})|([A-HJ-NP-Z0-9]{4}[A-HJ-NPZ0-9挂学警港澳]{1})))",
    "[1-9]\\d{5}(18|19|([23]\\d))\\d{2}((0[1-9])|(10|11|12))(([0-2][1-9])|10|20|30|31)\\d{3}[0-9Xx]",
    "[1-9]\\d{5}\\d{2}((0[1-9])|(10|11|12))(([0-2][1-9])|10|20|30|31)\\d{2}",
    "1[3-9]{1}[0-9]{9}",
    "1((34[0-8])|(8\\d{2})|(([35][0-35-9]|4[579]|66|7[35678]|9[1389])\\d{1}))\\d{7}"]

START_COMPILE_ID = 1000
START_GROUP_ID = 1000
START_ITEM_ID = 1000
ARRAY_SIZE = 10
HIT_PATH_SIZE = 128
WAIT_FOR_EFFECTIVE_S = 2

REGEX_START_COMPILE_ID = 0
REGEX_START_GROUP_ID = 0
REGEX_START_ITEM_ID = 0