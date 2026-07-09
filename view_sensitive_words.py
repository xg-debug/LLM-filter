#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import redis
import argparse
import csv
import os

def connect_redis(db_num):
    """连接到Redis数据库"""
    redis_ip = '127.0.0.1'
    redis_port = 6379
    try:
        r = redis.Redis(host=redis_ip, port=redis_port, db=db_num)
        return r
    except Exception as e:
        print(f"连接Redis数据库{db_num}失败: {str(e)}")
        return None

def get_all_sensitive_words(r):
    """获取所有敏感词"""
    if not r:
        return []
    
    # 获取所有键
    keys = r.keys()
    print(f'数据库中共有 {len(keys)} 个键')
    
    # 查找敏感词相关的键
    item_keys = [k for k in keys if k.decode('utf-8').startswith('EFFECTIVE_RULE:item_keyword,')]
    print(f'找到 {len(item_keys)} 个敏感词相关的键')
    
    # 获取所有敏感词
    all_words = []
    for key in item_keys:
        value = r.get(key)
        if value:
            try:
                value_str = value.decode('utf-8')
                segments = value_str.split('\t')
                
                # 提取敏感词
                keyword = ""
                category = ""
                other_info = ""
                
                if len(segments) > 2:
                    keyword = segments[2]  # 敏感词通常在第3个位置
                
                # 尝试多种方式提取类别信息
                if len(segments) > 6:
                    other_info = segments[6]  # 用户自定义字段
                    
                    # 方法1: 直接检查是否包含类别关键字
                    for cat in ['极高', '高', '中', '低']:
                        if cat in other_info:
                            category = cat
                            break
                    
                    # 方法2: 尝试按下划线分割
                    if not category and '_' in other_info:
                        parts = other_info.split('_')
                        if parts and parts[0] in ['极高', '高', '中', '低']:
                            category = parts[0]
                
                # 尝试从其他字段提取类别信息
                if not category:
                    for segment in segments:
                        for cat in ['极高', '高', '中', '低']:
                            if cat in segment:
                                category = cat
                                break
                        if category:
                            break
                
                all_words.append({
                    'key': key.decode('utf-8'),
                    'keyword': keyword,
                    'category': category,
                    'other_info': other_info,
                    'full_value': value_str
                })
            except Exception as e:
                print(f"解析键 {key.decode('utf-8')} 时出错: {str(e)}")
    
    return all_words

def display_words(words, limit=None, category=None, show_details=False):
    """显示敏感词列表"""
    if category:
        filtered_words = [w for w in words if w['category'] == category]
        print(f"\n类别 '{category}' 的敏感词（共 {len(filtered_words)} 个）:")
    else:
        filtered_words = words
        print(f"\n所有敏感词（共 {len(filtered_words)} 个）:")
    
    # 限制显示数量
    if limit and limit < len(filtered_words) and limit > 0:
        display_words = filtered_words[:limit]
        print(f"显示前 {limit} 个:")
    else:
        display_words = filtered_words
    
    # 显示敏感词
    for i, word in enumerate(display_words):
        line = f"{i+1}. {word['keyword']}" + (f" [{word['category']}]" if word['category'] else "")
        if show_details:
            line += f"\n   键: {word['key']}"
            line += f"\n   其他信息: {word['other_info']}"
            line += f"\n   完整值: {word['full_value']}"
        print(line)

def export_to_csv(words, filename):
    """导出敏感词到CSV文件"""
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['序号', '敏感词', '类别', '键名', '其他信息', '完整值']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for i, word in enumerate(words):
                writer.writerow({
                    '序号': i+1,
                    '敏感词': word['keyword'],
                    '类别': word['category'],
                    '键名': word['key'],
                    '其他信息': word['other_info'],
                    '完整值': word['full_value']
                })
        print(f"\n成功导出 {len(words)} 个敏感词到 {filename}")
        return True
    except Exception as e:
        print(f"导出失败: {str(e)}")
        return False

def main():
    parser = argparse.ArgumentParser(description='查看Redis数据库中的敏感词列表')
    parser.add_argument('--db', type=int, default=5, help='Redis数据库编号 (默认: 5)')
    parser.add_argument('--limit', type=int, default=20, help='显示的敏感词数量 (默认: 20, 0表示显示全部)')
    parser.add_argument('--category', type=str, help='按类别筛选敏感词 (可选值: 极高, 高, 中, 低)')
    parser.add_argument('--export', type=str, help='导出敏感词到CSV文件 (指定文件名)')
    parser.add_argument('--all', action='store_true', help='显示所有敏感词')
    parser.add_argument('--details', action='store_true', help='显示敏感词的详细信息')
    parser.add_argument('--sample', type=int, default=0, help='随机抽样显示指定数量的敏感词')
    
    args = parser.parse_args()
    
    # 连接Redis
    r = connect_redis(args.db)
    if not r:
        return
    
    # 获取所有敏感词
    words = get_all_sensitive_words(r)
    
    # 随机抽样
    if args.sample > 0 and args.sample < len(words):
        import random
        sampled_words = random.sample(words, args.sample)
        print(f"\n随机抽样 {args.sample} 个敏感词:")
        display_words(sampled_words, 0, None, args.details)
    else:
        # 显示敏感词
        limit = 0 if args.all else args.limit
        display_words(words, limit, args.category, args.details)
    
    # 统计类别分布
    categories = {}
    for word in words:
        cat = word['category'] if word['category'] else '未分类'
        categories[cat] = categories.get(cat, 0) + 1
    
    print("\n敏感词类别分布:")
    for cat, count in categories.items():
        print(f"{cat}: {count} 个 ({count/len(words)*100:.2f}%)")
    
    # 导出到CSV
    if args.export:
        export_to_csv(words, args.export)

if __name__ == '__main__':
    main()
    print("\n使用示例:")
    print("1. 查看数据库5中的敏感词（默认前20个）: python view_sensitive_words.py")
    print("2. 查看数据库9中的敏感词: python view_sensitive_words.py --db 9")
    print("3. 查看所有敏感词: python view_sensitive_words.py --all")
    print("4. 按类别查看敏感词: python view_sensitive_words.py --category 高")
    print("5. 导出敏感词到CSV: python view_sensitive_words.py --export sensitive_words.csv")
    print("6. 显示敏感词详细信息: python view_sensitive_words.py --details")
    print("7. 随机抽样显示敏感词: python view_sensitive_words.py --sample 10")