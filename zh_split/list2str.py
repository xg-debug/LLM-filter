# -*- coding: utf-8 -*-
#业务数据流的处理，输出list(原文字    (若有：首字母去n    首字母去g)    首字母去ng)
import pypinyin
import pandas as pd
import numpy as np
from itertools import chain
from allpairspy import AllPairs
import openpyxl as op
import re


shengmu = ['b', 'p', 'm', 'f', 'd', 't', 'n', 'l', 'g', 'k', 'h', 'j', 'q', 'x', 'er',
               'zh', 'ch', 'sh', 'r', 'z', 'c', 's', 'y', 'w']

#生成字母全组合序列
def con_Letter(array):
    ready = []
    for pairs in AllPairs(array[:2]):
        ready.append(''.join(pairs))
    for i in range(2, len(array)):
        new_r = []
        for pairs in AllPairs([ready, array[i]]):
            new_r.append(''.join(pairs))
            ready = new_r
    return ready

#每弹出两个进行拼音组合
def split2pinyin(x, array):
    array = list(array)
    array.pop(x)
    array.pop(x)
    array = ''.join(array)
    return array


def initial_letters(data):
    input=data
    str_last = []
    resultlist = []
    result = []
    for i in input:
        result.append(i[0])
    ''.join(result)

    for j in range(len(result)):
        str1 = []
        str2 = []
        str3 = []
        str4 = []

        key = result[j].lower()
        s = re.findall(r'[\u4e00-\u9fa5]+|[a-z]+|[0-9]', key)
        a = ''.join(s)
        str1+=[a]
        for k in s:
            if '\u4e00' <= k <= '\u9fff':
                first_txt = pypinyin.pinyin(k, style=pypinyin.FIRST_LETTER, heteronym=False, errors='default')

                str2 += first_txt
                str3 += first_txt
                str4 += first_txt


            else:
                py_no_yunmu = []
                py_no_n = []
                py_no_g = []
                py_no_ng = []
                k = [k]
                for text in k:
                    tem_arr = []
                    try:
                        i = 0
                        while i <= len(text):
                            try:
                                if [text[i], text[i + 1]] == ['e', 'r']:
                                    tem_arr.append(text[i])
                                    tem_arr.append(text[i + 1])
                                    text = split2pinyin(i, text)
                                if [text[i], text[i + 1]] == ['c', 'h']:
                                    tem_arr.append(text[i])
                                    text = split2pinyin(i, text)
                                if [text[i], text[i + 1]] == ['s', 'h']:
                                    tem_arr.append(text[i])
                                    text = split2pinyin(i, text)
                                if [text[i], text[i + 1]] == ['z', 'h']:
                                    tem_arr.append(text[i])
                                    text = split2pinyin(i, text)
                            except:
                                pass
                            if text[i] in shengmu:
                                tem_arr.append(text[i])
                                text = list(text)
                                text.pop(i)
                                text = ''.join(text)
                            else:
                                i += 1

                    except:
                        pass

                    tem_arr = ''.join(tem_arr)
                    py_no_yunmu += [tem_arr]
                for text in py_no_yunmu:
                    tem_arr = []
                    for i in range(len(text)):
                        if text[i] != 'n':
                            tem_arr.append(text[i])
                    tem_arr = ''.join(tem_arr)
                    py_no_n += [tem_arr]
                    str2 += [py_no_n]
                    tem_arr = []
                    for i in range(len(text)):
                        if text[i] != 'g':
                            tem_arr.append(text[i])
                    tem_arr = ''.join(tem_arr)
                    py_no_g += [tem_arr]
                    str3 += [py_no_g]
                    tem_arr = []
                    for i in range(len(text)):
                        if text[i] != 'n' and text[i] != 'g':
                            tem_arr.append(text[i])
                    tem_arr = ''.join(tem_arr)
                    py_no_ng += [tem_arr]
                    str4 += [py_no_ng]
        if len(str3)>1:
            splitstr3=con_Letter((str3))
        else:
            splitstr3 = sum(str3, [])
        if len(str2) > 1:
            splitstr2 = con_Letter((str2))
        else:
            splitstr2 = sum(str2, [])
        if len(str4) > 1:
            splitstr4 = con_Letter((str4))
        else:
            splitstr4 = sum(str4, [])
        resultlist = str1 + splitstr2 + splitstr3 + splitstr4

        #删除重复的首字母拼音字段
        for i in range(len(resultlist)-1,0,-1):
            for j in range(i-1,0,-1):
                if resultlist[i] == resultlist[j]:
                    del resultlist[i] 
                    break

        str_test = ['    '.join(resultlist)]
        str_last += [str_test]
   
    return str_last

def pinyin_standard(data):
    input=data
    str_last = []
    resultlist = []
    result = []
    for i in input:
        result.append(i[0])
    ''.join(result)

    for j in range(len(result)):
        str1 = []
        str2 = []
        str3 = []
        str4 = []

        key = result[j].lower()
        s = re.findall(r'[\u4e00-\u9fa5]+|[a-z]+|[0-9]', key)
        a = ''.join(s)
        str1+=[a]
        for k in s:
            if '\u4e00' <= k <= '\u9fff':
                first_txt = pypinyin.pinyin(k, style=pypinyin.NORMAL,heteronym=False, errors='default')

                str2 += first_txt
                str3 += first_txt
                str4 += first_txt


            else:
                py_no_yunmu = []
                py_no_n = []
                py_no_g = []
                py_no_ng = []
                k = [k]
                for text in k:
                    tem_arr = []
                    try:
                        i = 0
                        while i <= len(text):
                            try:
                                if [text[i], text[i + 1]] == ['e', 'r']:
                                    tem_arr.append(text[i])
                                    tem_arr.append(text[i + 1])
                                    text = split2pinyin(i, text)
                                if [text[i], text[i + 1]] == ['c', 'h']:
                                    tem_arr.append(text[i])
                                    text = split2pinyin(i, text)
                                if [text[i], text[i + 1]] == ['s', 'h']:
                                    tem_arr.append(text[i])
                                    text = split2pinyin(i, text)
                                if [text[i], text[i + 1]] == ['z', 'h']:
                                    tem_arr.append(text[i])
                                    text = split2pinyin(i, text)
                            except:
                                pass
                            if text[i] in shengmu:
                                tem_arr.append(text[i])
                                text = list(text)
                                text.pop(i)
                                text = ''.join(text)
                            else:
                                i += 1

                    except:
                        pass

                    tem_arr = ''.join(tem_arr)
                    py_no_yunmu += [tem_arr]
                for text in py_no_yunmu:
                    tem_arr = []
                    for i in range(len(text)):
                        if text[i] != 'n':
                            tem_arr.append(text[i])
                    tem_arr = ''.join(tem_arr)
                    py_no_n += [tem_arr]
                    str2 += [py_no_n]
                    tem_arr = []
                    for i in range(len(text)):
                        if text[i] != 'g':
                            tem_arr.append(text[i])
                    tem_arr = ''.join(tem_arr)
                    py_no_g += [tem_arr]
                    str3 += [py_no_g]
                    tem_arr = []
                    for i in range(len(text)):
                        if text[i] != 'n' and text[i] != 'g':
                            tem_arr.append(text[i])
                    tem_arr = ''.join(tem_arr)
                    py_no_ng += [tem_arr]
                    str4 += [py_no_ng]
        if len(str3)>1:
            splitstr3=con_Letter((str3))
        else:
            splitstr3 = sum(str3, [])
        if len(str2) > 1:
            splitstr2 = con_Letter((str2))
        else:
            splitstr2 = sum(str2, [])
        if len(str4) > 1:
            splitstr4 = con_Letter((str4))
        else:
            splitstr4 = sum(str4, [])
        resultlist = str1 + splitstr2 + splitstr3 + splitstr4

        #删除重复的首字母拼音字段
        for i in range(len(resultlist)-1,0,-1):
            for j in range(i-1,0,-1):
                if resultlist[i] == resultlist[j]:
                    del resultlist[i] 
                    break

        str_test = ['    '.join(resultlist)]
        str_last += [str_test]
   
    return str_last

# print(initial_letters([["1"],["asdfafsd"],["以至于玩家基础不对等的《三国杀》完全没有"],['比'],['s']]))
#print(pinyin_standard([['中国共产党'],['习近平'],['快乐天'],['习JingP'],['茄子和雪茄茄茄']]))
# print(initial_letters([['快乐'],['乐'],['音乐'],['X主席']]))