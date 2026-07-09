# coding=UTF-8
import re
from . import redisConnection
from py_maat.include import init_args


def simpleReplaceSensity(compli_id, str_text):
    pattern = redisConnection.findReplaceSensitive(compli_id)
    if pattern != None:
        str_text = re.sub(pattern, init_args.replace_str, str_text)
        return str_text
    return str_text
