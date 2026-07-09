#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import redis

# 连接到Redis数据库
redis_ip = '127.0.0.1'
redis_port = 6379

# 尝试连接两个数据库，因为代码中使用了db=5和db=9
dbs = [5, 9]

for db_num in dbs:
    print(f'\n查询Redis数据库 {db_num}:')
    try:
        r = redis.Redis(host=redis_ip, port=redis_port, db=db_num)
        
        # 获取所有键
        keys = r.keys()
        print(f'数据库中共有 {len(keys)} 个键')
        
        # 查找敏感词相关的键
        item_keys = [k for k in keys if k.decode('utf-8').startswith('EFFECTIVE_RULE:item_keyword,')]
        print(f'找到 {len(item_keys)} 个敏感词相关的键')
        
        # 显示部分敏感词
        if item_keys:
            print('\n敏感词列表示例（前10个）:')
            for i, key in enumerate(item_keys[:10]):
                value = r.get(key)
                if value:
                    value_str = value.decode('utf-8')
                    segments = value_str.split('\t')
                    if len(segments) > 2:
                        keyword = segments[2]  # 根据代码分析，敏感词在第3个位置
                        print(f'{i+1}. {key.decode("utf-8")} -> {keyword}')
                    else:
                        print(f'{i+1}. {key.decode("utf-8")} -> {value_str}')
        
        # 尝试获取所有敏感词
        if item_keys:
            print('\n获取所有敏感词:')
            all_keywords = []
            for key in item_keys:
                value = r.get(key)
                if value:
                    value_str = value.decode('utf-8')
                    segments = value_str.split('\t')
                    if len(segments) > 2:
                        keyword = segments[2]
                        all_keywords.append(keyword)
            
            print(f'总共找到 {len(all_keywords)} 个敏感词')
            if all_keywords:
                print('敏感词列表（前20个）:')
                for i, keyword in enumerate(all_keywords[:20]):
                    print(f'{i+1}. {keyword}')
    
    except Exception as e:
        print(f'连接数据库 {db_num} 时出错: {str(e)}')