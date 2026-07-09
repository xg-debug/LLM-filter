#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import redis
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description='查询Redis数据库中的敏感词列表')
    parser.add_argument('--db', type=int, default=9, help='Redis数据库编号 (默认: 9)')
    parser.add_argument('--limit', type=int, default=50, help='显示的敏感词数量 (默认: 50, 0表示显示全部)')
    parser.add_argument('--search', type=str, help='搜索包含指定关键字的敏感词')
    
    args = parser.parse_args()
    
    # 连接Redis数据库
    try:
        r = redis.Redis(host='127.0.0.1', port=6379, db=args.db)
        # 测试连接
        r.ping()
    except Exception as e:
        print(f"连接Redis数据库失败: {str(e)}")
        sys.exit(1)
    
    # 获取所有键
    keys = r.keys()
    print(f"数据库中共有 {len(keys)} 个键")
    
    # 查找敏感词相关的键
    item_keys = [k for k in keys if k.decode('utf-8').startswith('EFFECTIVE_RULE:item_keyword,')]
    print(f"找到 {len(item_keys)} 个敏感词相关的键")
    
    # 获取所有敏感词
    sensitive_words = []
    for key in item_keys:
        try:
            value = r.get(key)
            if value:
                value_str = value.decode('utf-8')
                segments = value_str.split('\t')
                
                # 提取敏感词和其他信息
                keyword = segments[2] if len(segments) > 2 else ""
                
                # 只添加包含搜索关键字的敏感词
                if args.search and args.search.lower() not in keyword.lower():
                    continue
                
                sensitive_words.append({
                    'key': key.decode('utf-8'),
                    'keyword': keyword,
                    'value': value_str
                })
        except Exception as e:
            print(f"解析键 {key.decode('utf-8')} 时出错: {str(e)}")
    
    # 按敏感词排序
    sensitive_words.sort(key=lambda x: x['keyword'])
    
    # 显示敏感词
    limit = len(sensitive_words) if args.limit == 0 else args.limit
    print(f"\n敏感词列表（共 {len(sensitive_words)} 个）:")
    
    if args.search:
        print(f"搜索关键字: '{args.search}', 找到 {len(sensitive_words)} 个匹配项")
    
    for i, word in enumerate(sensitive_words[:limit]):
        print(f"{i+1}. {word['keyword']}")
        
        # 显示键名和值的前100个字符
        print(f"   键: {word['key']}")
        print(f"   值: {word['value'][:100]}" + ("..." if len(word['value']) > 100 else ""))
        print()
    
    if limit < len(sensitive_words):
        print(f"... 还有 {len(sensitive_words) - limit} 个敏感词未显示")


if __name__ == '__main__':
    main()
    print("\n使用示例:")
    print("1. 查看默认数据库中的敏感词: python list_sensitive_words.py")
    print("2. 查看指定数据库中的敏感词: python list_sensitive_words.py --db 5")
    print("3. 显示更多敏感词: python list_sensitive_words.py --limit 100")
    print("4. 显示所有敏感词: python list_sensitive_words.py --limit 0")
    print("5. 搜索包含特定关键字的敏感词: python list_sensitive_words.py --search 习近平")