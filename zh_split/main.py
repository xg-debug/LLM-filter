# -*- coding: utf-8 -*-
#新增敏感词的预处理
from pathlib import Path
import os
import pypinyin
import pandas as pd
import numpy as np
from itertools import chain
from allpairspy import AllPairs
from cnradical import Radical, RunOption
from list2str import split2pinyin,con_Letter      #每弹出两个进行拼音组合  #生成字母全组合序列
import openpyxl as op
from hanzichaizi_master.hanzi_chaizi import HanziChaizi
import re
import os
import xlsxwriter
import torch
from bert_sklearn import BertClassifier
from bert_sklearn import load_model
from transformers import BertTokenizer
# os.environ['CUDA_VISIBLE_DEVICES'] = '0'



#将汉字拆成偏旁组合形式
def chaihanzi(queryitem):
    return HanziChaizi.query(queryitem)


#读取表中敏感程度极高的派生词list
def get_highest_sensitivity(DataFrame):    
    df_max=DataFrame[DataFrame["敏感程度"]=="极高"]
    df_max=df_max.drop("敏感程度", axis=1)
    df_df_max_list = df_max.values.tolist()#可以将DataFrame 数据类型转化为list数据类型
    flat_max_list = [item[0] for item in df_df_max_list]
    return flat_max_list

#将表中组合敏感词（+和/or\)拆开
def split_combine_sensitive_words(Dataframe):
    new_rows = pd.DataFrame(columns=Dataframe.columns)
    for index,row_words in Dataframe.iterrows():
        errorindex=[]
        print(index,row_words)
        is_plus = False  # 是否只包含 "+"
        is_slash = False  # 是否只包含 "/" or "\\"
        is_both = False  # 是否同时包含 "+" 和 "/" or "\\"

        if "+" in str(row_words['敏感词派生词']) and not ("/" or "\\") in str(row_words['敏感词派生词']):
            is_plus = True
        elif ("/" or "\\") in str(row_words['敏感词派生词']) and not "+" in str(row_words['敏感词派生词']):
            is_slash = True
        elif "+" in str(row_words['敏感词派生词']) and ("/" or "\\") in str(row_words['敏感词派生词']):
            is_both = True

        # 处理符号只是 "+"
        if is_plus:
           
            temp = row_words['敏感词派生词']
            splitpluslist = row_words['敏感词派生词'].split('+') #将敏感派生词以+号拆开  
            splitpluslist += [temp]
            sentiplus=False
            if "+" in str(row_words['敏感词']):              #判断根敏感词是否也是+组合的形式
                sentiplus=True
                sentiplussenti=row_words['敏感词'].split('+')

            for rowindex,item in enumerate(splitpluslist):
                new_row = row_words.copy()
                if sentiplus and rowindex<len(splitpluslist)-1:                           #根敏感词是+组合的形式则根敏感词与派生词一一对应，否则将派生词作为根敏感词
                    new_row['敏感词'] = sentiplussenti[rowindex]
                elif sentiplus and rowindex>=len(splitpluslist)-1:
                    new_row['敏感词'] = row_words['敏感词']
                else:
                    errorindex.append(index)
                    new_row['敏感词'] = item
                new_row['敏感词派生词'] = item
                new_row['generated_by_machine'] += 'A'
                new_row=pd.DataFrame(new_row).T
                # print(new_row,type(new_row),new_row.shape)
                new_rows=pd.concat([new_row,new_rows],axis=0)

        
        # 处理符号只是 "/" or "\\"
        elif is_slash:
            if "\\" in str(row_words['敏感词派生词']):
                splitslashlist = row_words['敏感词派生词'].split('\\') #将敏感派生词以/号拆开 
            else:    
                splitslashlist = row_words['敏感词派生词'].split('/') #将敏感派生词以/号拆开  
            for item in splitslashlist :
                new_row = row_words.copy()
                if row_words['敏感词'] !=None:              #判断根敏感词是否已有，有则使用，无则使用第一个词
                    new_row['敏感词'] = row_words['敏感词']
                else:
                    new_row['敏感词'] = splitslashlist[0]
                new_row['敏感词派生词'] = item
                new_row['generated_by_machine'] += 'A'
                new_row=pd.DataFrame(new_row).T
                new_rows=pd.concat([new_row,new_rows],axis=0)

            
        # 处理符号同时包含 "+" 和 "/" or "\\"
        elif is_both:
            combine_word = "" 
            splitpluslist = row_words['敏感词派生词'].split('+') #将敏感派生词以+号拆开
            numsonwords=len(splitpluslist)
            sentiplus=False
            if "+" in str(row_words['敏感词']):
                sentiplus=True
                sentiplussenti=row_words['敏感词'].split('+')
                numfatherwords=len(sentiplussenti)
            for row_words_index,item in enumerate(splitpluslist):
                if "\\" in splitpluslist:
                    itemlist = item.split('\\') #分割每个小字串，以/号分开为list
                else:    
                    itemlist = item.split('/') #分割每个小字串，以/号分开为list    
                combine_word +=itemlist[0] + '+'
                for key in itemlist:
                    new_row = row_words.copy()
                    if sentiplus:         #根敏感词是+组合的形式则根敏感词与派生词一一对应，否则将派生词作为根敏感词
                        new_row['敏感词'] = sentiplussenti[row_words_index]
                    elif sentiplus and rowindex>=len(splitpluslist)-1:
                        new_row['敏感词'] = row_words['敏感词']

                        # if sentiplus:
                        #     new_row['敏感词'] = sentiplussenti[row_words_index]
                    else:
                        errorindex.append(index)
                        new_row['敏感词'] = splitpluslist[0]
                    new_row['敏感词派生词'] = key
                    new_row['generated_by_machine'] += 'A'
                    # print(new_row,type(new_row),new_row.shape)
                    new_row=pd.DataFrame(new_row).T
                    # print(new_row,type(new_row),new_row.shape)
                    new_rows=pd.concat([new_row,new_rows],axis=0)   #添加每个以/分割的子项
                    
            combine_word = combine_word[:-1]  #移除最后的+号
            last_row = row_words.copy()       #组合的形式加在最下边
            if sentiplus:
                        last_row['敏感词'] = row_words['敏感词']
            else:
                        last_row['敏感词'] = combine_word
            last_row['敏感词派生词'] = combine_word
            last_row=pd.DataFrame(last_row).T
            # print(new_row,type(new_row),new_row.shape)
            new_rows=pd.concat([last_row,new_rows],axis=0)

        # 处理符号不包含 "+" 和 "/" or "\\" 的情况,不是组合敏感词情况
        else:
            continue
    
    # row_words=pd.DataFrame(row_words).T
    # new_rows=pd.concat([row_words,new_rows],axis=0)
    resultDataFrame = pd.DataFrame(new_rows)
    # resultDataFrame.to_csv('./text.csv')
    Dataframe = Dataframe.drop(Dataframe.index[errorindex])
    return resultDataFrame[::-1].reset_index(drop=True), Dataframe
  

#将汉字拆成拼音组合并存储到新的df中
def hanzi2pinyin(highest_sensitivity_word):
    global nrows   #修改全局变量nrows
    strhighest_sensitivity_word = str(highest_sensitivity_word).lower()
    highest_sensitivity_word = re.findall(r'[\u4e00-\u9fa5]+|[a-z]+', strhighest_sensitivity_word)#匹配字母和汉字并将汉字字母分开放list(s)
    # print(s)
    strhighest_sensitivity_word = ''.join(highest_sensitivity_word)         #str1
    py_result = []
    hanzi_txt = []
    if(strhighest_sensitivity_word.isalpha() and len(highest_sensitivity_word) == 1):  #只包含字母/只包含汉字往里走。len==1表示只包含
        for k in highest_sensitivity_word:
            if '\u4e00' <= k <= '\u9fff':   #只包含汉字
                first_txt = pypinyin.pinyin(k, style=pypinyin.FIRST_LETTER, heteronym=False, errors='default')   #返回汉字首字母
                py_result += first_txt


            else:                    #只包含字母
                py_result +=k
                py_result= [[x] for x in py_result]
            if(len(py_result)==1):
                py_result+=py_result
            combine_pyresult = []
            combine_pyresult = con_Letter(py_result)

            for i in highest_sensitivity_word:
                try:
                    hanzi_txt.append(chaihanzi(i))
                except:
                    hanzi_txt.append(i)
                continue

            hanzi_txt = list(chain.from_iterable(hanzi_txt))
            hanzi_txt = [''.join(hanzi_txt)]

            # print('-------------------------------------')
            df= pd.DataFrame(columns=['根敏感词', '派生敏感词'])
            df.loc[nrows,'根敏感词'] = str(highest_sensitivity_word[0])
            strlistresult = [strhighest_sensitivity_word]
            strlistresult += combine_pyresult + hanzi_txt  # 合并
            strlistresult = ','.join(strlistresult)
            df.loc[nrows,'派生敏感词'] = strlistresult
            nrows = nrows + 1

    else:
            for k in highest_sensitivity_word:

                if '\u4e00' <= k <= '\u9fff':
                    first_txt = pypinyin.pinyin(k, style=pypinyin.FIRST_LETTER, heteronym=True, errors='default')
                    py_result += first_txt
                    # first_txt = con_Letter(first_txt)
                    #print(first_txt)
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

                        tem_arr = []
                        for i in range(len(text)):
                            if text[i] != 'g':
                                tem_arr.append(text[i])
                        tem_arr = ''.join(tem_arr)
                        py_no_g += [tem_arr]

                        tem_arr = []
                        for i in range(len(text)):
                            if text[i] != 'n' and text[i] != 'g':
                                tem_arr.append(text[i])
                        tem_arr = ''.join(tem_arr)
                        py_no_ng += [tem_arr]

                    py_result += [py_no_n + py_no_g + py_no_ng]
                    # print(py_result)

            if (len(py_result) == 1):
                print(py_result)
                py_result += py_result
                combine_pyresult = []
                combine_pyresult = con_Letter(py_result)
                combine_pyresult = combine_pyresult[0]
                for i in highest_sensitivity_word:
                    try:
                        hanzi_txt.append(chaihanzi(i))
                    except:
                        hanzi_txt.append(i)
                    continue

                hanzi_txt = list(chain.from_iterable(hanzi_txt))
                hanzi_txt = [''.join(hanzi_txt)]

                # print('-------------------------------------')
                df.loc[nrows,'根敏感词'] = str(highest_sensitivity_word[0])
                strlistresult = [strhighest_sensitivity_word]
                strlistresult += combine_pyresult + hanzi_txt  # 合并
                strlistresult = ','.join(strlistresult)
                df.loc[nrows,'派生敏感词'] = strlistresult
                nrows = nrows + 1

            else:
                combine_pyresult = []
                combine_pyresult = con_Letter(py_result)

                for i in highest_sensitivity_word:
                    try:
                        hanzi_txt.append(chaihanzi(i))
                    except:
                        hanzi_txt.append(i)
                    continue

                hanzi_txt = list(chain.from_iterable(hanzi_txt))
                hanzi_txt = [''.join(hanzi_txt)]

                # print('-------------------------------------')

                df.loc[nrows,'根敏感词'] = str(highest_sensitivity_word[0])
                strlistresult = [strhighest_sensitivity_word]
                strlistresult += combine_pyresult + hanzi_txt  # 合并
                strlistresult = ','.join(strlistresult)
                df.loc[nrows,'派生敏感词'] = strlistresult
                nrows = nrows + 1
    return df

shengmu = ['b', 'p', 'm', 'f', 'd', 't', 'n', 'l', 'g', 'k', 'h', 'j', 'q', 'x', 'er',
           'zh', 'ch', 'sh', 'r', 'z', 'c', 's', 'y', 'w']
radical = Radical(RunOption.Radical) #获取偏旁
predict_mode = False
dir = Path(__file__).parent
dfpinyin = pd.DataFrame(columns=['根敏感词', '派生敏感词'])
nrows = dfpinyin.shape[0]  # 获得行数

rawwords_df = pd.read_excel(os.path.join(dir, 'rawwords.xlsx'))
rawwords_df.loc[:, 'generated_by_machine'] = ''
split_combine,rawwords_df=split_combine_sensitive_words(rawwords_df)

after_split_combine_df=pd.concat([split_combine,rawwords_df],axis=0)

after_split_combine_df = after_split_combine_df.drop_duplicates()

highest_sensitivity_word = get_highest_sensitivity(after_split_combine_df)   #list
for i in range(len(highest_sensitivity_word)):
    print(len(highest_sensitivity_word),highest_sensitivity_word,i)
    pattern = r"[+/\\]"  # 使用正则表达式模式匹配 + 或 /
    is_match = re.search(pattern, highest_sensitivity_word[i])
    if(is_match):
        continue       #组合形式敏感词不做首字母拆分
    else:
        dfpinyin=pd.concat([dfpinyin,hanzi2pinyin(highest_sensitivity_word[i])] ,ignore_index=True)
        

  #非组合形式敏感词进行首字母拆分
#dfpinyin = pd.read_excel('1.xlsx', sheet_name=0)#读取第二个工作表的数据(极高敏感词汉字拆拼音)
print(dfpinyin)
dfpinyin = dfpinyin.drop_duplicates()
dfpinyin.to_csv('text.csv')

#插入拆分为拼音首字母和偏旁的数据
for i in range(after_split_combine_df.shape[0]):   #按照行进行循环遍历
    for j in range(dfpinyin.shape[0]):
        if(after_split_combine_df.values[i][1]==dfpinyin.values[j][0]): #匹配派生敏感词相同的项
            after_split_combine_df.iloc[i,1]=dfpinyin.iloc[j,1]
            
after_split_combine_df.columns=["敏感词","敏感词派生词","敏感程度","审查方式","标签","敏感时效起","敏感时效止","类型","generated_by_machine"]
def is_num(x):
    try:
        float(x)
        return ''
    except:
        return x

after_split_combine_df=after_split_combine_df.dropna(axis=0, how='any',  subset=['敏感词派生词'], inplace=False)

after_split_combine_df=after_split_combine_df.dropna(axis=0, how='all',  subset=None, inplace=False)

after_split_combine_df['敏感词派生词'] = after_split_combine_df.敏感词派生词.apply(lambda x: str(x).split(','))  #将敏感派生词以逗号拆开

#after_split_combine_df = after_split_combine_df.explode('敏感词派生词')   
#将拆开后的列表按每个元素展开
new_rows = []
for i, row in after_split_combine_df.iterrows():       #外层遍历整个dafter_split_combine_df的行
    word_add_list = row['敏感词派生词']
    for item in word_add_list:      #内层遍历拆分后的list
        new_row = row.copy()
        new_row['敏感词派生词'] = item
        pattern = re.compile(r'^[a-zA-Z]+$')
        if re.match(pattern,item):    #匹配到纯英文的派生字段，进行修改
            new_row['敏感词'] = row['敏感词']+'拼音'
            new_row['敏感程度'] = "中"
            new_row['generated_by_machine'] += 'B'
        new_rows.append(new_row)

after_split_combine_df = pd.DataFrame(new_rows)


after_split_combine_df = after_split_combine_df.drop_duplicates('敏感词派生词')       #删除重复的值

after_split_combine_df = after_split_combine_df.reset_index(drop=True)
if predict_mode:
    mask  = after_split_combine_df[['敏感词派生词']].isnull().all(axis=1)
    data1 = after_split_combine_df[~mask]
    test_df = data1[data1['类型'].isnull()]
    if test_df.empty:
        print("所有敏感词类型已存在")
        after_split_combine_df.to_csv(os.path.join(dir.parent, 'py_maat/result.csv'), encoding='utf-8',header=False,index=False)
    else:
        X_test = test_df['敏感词派生词']
        model = load_model(os.path.join(dir, 'mymodel.bin'))
        # make predictions
        data1.loc[X_test.index,'类型'] = model.predict(X_test)
        data1.loc[X_test.index,'generated_by_machine'] += 'C'
        data1.to_csv(os.path.join(dir.parent, 'py_maat/result.csv'), encoding='utf-8',header=False,index=False)
        print("finish here")
else:
    after_split_combine_df.to_csv(os.path.join(dir.parent, 'py_maat/result.csv'), encoding='utf-8',header=False,index=False)
    print("finish here")


'''

shengmu = ['b', 'p', 'm', 'f', 'd', 't', 'n', 'l', 'g', 'k', 'h', 'j', 'q', 'x', 'er',
           'zh', 'ch', 'sh', 'r', 'z', 'c', 's', 'y', 'w']

def load_and_initialize_data(file_path):
    radical = Radical(RunOption.Radical) #获取偏旁
    predict_mode = False
    dir = Path(file_path).parent
    dfpinyin = pd.DataFrame(columns=['根敏感词', '派生敏感词'])
    rawwords_df = pd.read_excel(os.path.join(dir, 'rawwords.xlsx'))
    rawwords_df.loc[:, 'generated_by_machine'] = ''
    return rawwords_df, dfpinyin, dir, predict_mode, radical

def split_and_combine_words(rawwords_df):
    split_combine, rawwords_df = split_combine_sensitive_words(rawwords_df)
    after_split_combine_df = pd.concat([split_combine, rawwords_df], axis=0)
    return after_split_combine_df.drop_duplicates()

def convert_to_pinyin(highest_sensitivity_word):
    dfpinyin = pd.DataFrame(columns=['根敏感词', '派生敏感词'])
    for i in range(len(highest_sensitivity_word)):
        print(len(highest_sensitivity_word), highest_sensitivity_word, i)
        pattern = r"[+/\\]"  # 使用正则表达式模式匹配 + 或 /
        is_match = re.search(pattern, highest_sensitivity_word[i])
        if is_match:
            continue       #组合形式敏感词不做首字母拆分
        else:
            dfpinyin = pd.concat([dfpinyin, hanzi2pinyin(highest_sensitivity_word[i])], ignore_index=True)
    return dfpinyin.drop_duplicates()

def replace_derived_words(after_split_combine_df, dfpinyin):
    for i in range(after_split_combine_df.shape[0]):   #按照行进行循环遍历
        for j in range(dfpinyin.shape[0]):
            if after_split_combine_df.values[i][1] == dfpinyin.values[j][0]: #匹配派生敏感词相同的项
                after_split_combine_df.iloc[i, 1] = dfpinyin.iloc[j, 1]
    return after_split_combine_df

def clean_data(after_split_combine_df):
    def is_num(x):
        try:
            float(x)
            return ''
        except:
            return x
    after_split_combine_df = after_split_combine_df.dropna(axis=0, how='any', subset=['敏感词派生词'], inplace=False)
    after_split_combine_df = after_split_combine_df.dropna(axis=0, how='all', subset=None, inplace=False)
    after_split_combine_df['敏感词派生词'] = after_split_combine_df.敏感词派生词.apply(lambda x: str(x).split(','))  #将敏感派生词以逗号拆开
    return after_split_combine_df

def explode_and_mark_derived_words(after_split_combine_df):
    new_rows = []
    for i, row in after_split_combine_df.iterrows():       #外层遍历整个dafter_split_combine_df的行
        word_add_list = row['敏感词派生词']
        for item in word_add_list:      #内层遍历拆分后的list
            new_row = row.copy()
            new_row['敏感词派生词'] = item
            pattern = re.compile(r'^[a-zA-Z]+$')
            if re.match(pattern, item):    #匹配到纯英文的派生字段，进行修改
                new_row['敏感词'] = row['敏感词'] + '拼音'
                new_row['敏感程度'] = "中"
                new_row['generated_by_machine'] += 'B'
            new_rows.append(new_row)
    after_split_combine_df = pd.DataFrame(new_rows)
    return after_split_combine_df.drop_duplicates('敏感词派生词').reset_index(drop=True)

def predict_and_save(after_split_combine_df, dir, predict_mode):
    if predict_mode:
        mask = after_split_combine_df[['敏感词派生词']].isnull().all(axis=1)
        data1 = after_split_combine_df[~mask]
        test_df = data1[data1['类型'].isnull()]
        if test_df.empty:
            print("所有敏感词类型已存在")
            after_split_combine_df.to_csv(os.path.join(dir.parent, 'py_maat/result.csv'), encoding='utf-8', header=False, index=False)
        else:
            X_test = test_df['敏感词派生词']
            model = load_model(os.path.join(dir, 'mymodel.bin'))
            # make predictions
            data1.loc[X_test.index, '类型'] = model.predict(X_test)
            data1.loc[X_test.index, 'generated_by_machine'] += 'C'
            data1.to_csv(os.path.join(dir.parent, 'py_maat/result.csv'), encoding='utf-8', header=False, index=False)
            print("finish here")
    else:
        after_split_combine_df.to_csv(os.path.join(dir.parent, 'py_maat/result.csv'), encoding='utf-8', header=False, index=False)
        print("finish here")

def main():
    # 1. 数据读取和初始化
    rawwords_df, dfpinyin, dir, predict_mode, radical = load_and_initialize_data(__file__)

    # 2. 敏感词拆分和合并
    after_split_combine_df = split_and_combine_words(rawwords_df)

    # 3. 获取最高敏感词并转换拼音
    highest_sensitivity_word = get_highest_sensitivity(after_split_combine_df)   #list
    dfpinyin = convert_to_pinyin(highest_sensitivity_word)

    # 4. 保存拼音数据
    #dfpinyin = pd.read_excel('1.xlsx', sheet_name=0)#读取第二个工作表的数据(极高敏感词汉字拆拼音)
    print(dfpinyin)
    dfpinyin.to_csv('text.csv')

    # 5. 替换派生词
    after_split_combine_df = replace_derived_words(after_split_combine_df, dfpinyin)

    # 6. 设置列名
    after_split_combine_df.columns = ["敏感词", "敏感词派生词", "敏感程度", "审查方式", "标签", "敏感时效起", "敏感时效止", "类型", "generated_by_machine"]

    # 7. 数据清洗
    after_split_combine_df = clean_data(after_split_combine_df)

    # 8. 派生词展开和标记
    after_split_combine_df = explode_and_mark_derived_words(after_split_combine_df)

    # 9. 预测和保存结果
    predict_and_save(after_split_combine_df, dir, predict_mode)

if __name__ == "__main__":
    main()
'''