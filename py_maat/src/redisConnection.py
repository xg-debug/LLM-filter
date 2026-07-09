import redis
from py_maat.include.init_args import *
from py_maat.include.head import *

def findSensityTime():
    r = redis.Redis(redis_ip, port=redis_port, db=redis_db+1)
    keys = r.keys()


def Item_id2Keyword(items_id):
    r = redis.Redis(redis_ip, port=redis_port, db=redis_db)
    values=[]
    for item_id in items_id:
       value = r.get(prefix_item_key+str(item_id))
       valueChina = value.decode('utf-8')
       valueArray = valueChina.split("\t")
       tem = valueArray[2]
       values.append(tem)
    r.close()
    return values


def findReplicationSensityName(keyword):
    r = redis.Redis(redis_ip, port=redis_port, db=redis_db+1)
    keys = r.keys()
    for key in keys:
        if keyword == (key.decode("utf-8")):
            value = r.get(key)
            r.close()
            return value.decode("utf-8")
    r.close()
    return None


def setSensityName(keyword, compile_id, group_id):
    r = redis.Redis(redis_ip, port=redis_port, db=redis_db+1)
    r.set(str(keyword), str(compile_id)+"_"+str(group_id))
    r.close()

#把组合形式的compile_ID记录下来，以便统计数据的时候使用
def setCompile_id(keyword, compile_id, group_id):
    r = redis.Redis(redis_ip, port=redis_port, db=redis_db+1)
    r.set(str(keyword), str(compile_id)+"_"+str(group_id))
    r.close()



# 插入数据前需要判断数据有没重复
def findReplication(keyword):
    r = redis.Redis(redis_ip, port=redis_port, db=redis_db)
    # 查询数据
    values = r.mget(r.keys(prefix_item_key+'*'))
    for value in values:
        valueChina = value.decode('utf-8')
        valueArray = valueChina.split("\t")
        tem = valueArray[2]
        if str(keyword) == str(tem):
            r.close()
            return int(valueArray[1])
    r.close()
    return -1

# 查询匹配到的compile_id对应的敏感度，返回


def findReplaceSensitive(compile_id):
    r = redis.Redis(redis_ip, port=redis_port, db=redis_db)
    # 查询数据
    compile_id = str(compile_id)
    value = r.get(prefix_compile_key+compile_id)
    valueChina = value.decode('utf-8')
    # print(compile_id,":::::::::::::::",valueChina)
    valueArray = valueChina.split("\t")
    r.close()
    return valueArray[6]



#以下均是往redis里插入数据的函数，此部分由文坛兄提供，我只是简单转化成python
def compile_table_set_line(maat_inst, table_name,op,compile_id,user_region,clause_num,expire_after,ffi,lib):
    table_line = bytearray(1024 * 16)
    table_line = "{0}\t0\t0\t0\t0\t0\t{1}\t{2}\t{3}\t0.0".format(compile_id, user_region, op, clause_num)
    table_line = ffi.new("char[]", table_line.encode())
    line_rule=ffi.new("struct maat_cmd_line *",[table_name,table_line,compile_id,expire_after])

    return lib.maat_cmd_set_line(maat_inst, line_rule)

def to_group2x_key(group_id, parent_id, clause_index):
    return (group_id << 32 | parent_id) + clause_index

def group2compile_table_set_line(maat_inst,table_name,
                                 op, group_id,
                                 compile_id, not_flag,
                                 vtable_name, clause_index,
                                expire_after,ffi,lib):
    table_line = "{0}\t{1}\t{2}\t{3}\t{4}\t{5}".format(group_id, compile_id, op, not_flag, vtable_name, clause_index)
    table_line = ffi.new("char[]", table_line.encode())
    
    rule_id=to_group2x_key(group_id, compile_id, clause_index)
    rule_id=ffi.cast("long long",rule_id)
    line_rule=ffi.new("struct maat_cmd_line *",[table_name,table_line,rule_id,expire_after])
    return lib.maat_cmd_set_line(maat_inst, line_rule)

def group2group_table_set_line(maat_inst,table_name,op, group_id,superior_group_id,is_exclude,expire_after,ffi,lib):
    table_line = "{0}\t{1}\t{2}\t{3}".format(group_id, superior_group_id, is_exclude, op)
    table_line = ffi.new("char[]", table_line.encode())
    rule_id=to_group2x_key(group_id, superior_group_id, 0)
    rule_id=ffi.cast("long long",rule_id)
    line_rule=ffi.new("struct maat_cmd_line *",[table_name,table_line,rule_id,expire_after])
    return lib.maat_cmd_set_line(maat_inst, line_rule)

def expr_table_set_line(maat_inst,table_name,
                        op,item_id,
                        group_id,keywords,
                        expr_type, match_method, is_hexbin,
                         expire_after,ffi,lib):
    table_id = lib.maat_get_table_id(maat_inst, table_name);
    if table_id < 0:
        return 0

    table_line = "{0}\t{1}\t{2}\t{3}\t{4}\t{5}\t{6}".format(item_id, group_id, keywords, expr_type, match_method, is_hexbin, op)
    table_line = ffi.new("char[]", table_line.encode())

    line_rule=ffi.new("struct maat_cmd_line *",[table_name,table_line,item_id,expire_after])

    return lib.maat_cmd_set_line(maat_inst, line_rule)

