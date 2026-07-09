# coding=UTF-8
import re
from py_maat_standard.srcs import redisConnection
from py_maat_standard.includes import init_args_n


def simpleReplaceSensity(compli_id, str_text):
    pattern = redisConnection.findReplaceSensitive(compli_id)
    if pattern != None:
        str_text = re.sub(pattern, init_args_n.replace_str, str_text)
        return str_text
    return str_text
