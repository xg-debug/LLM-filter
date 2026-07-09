#!/bin/bash

# 设置库文件路径 - 包含所有可能包含libcrypto.so.10的目录
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/filter/New_Filter/LLM-filter/py_maat/lib:/home/filter/New_Filter/LLM-filter/py_maat_standard:/home/filter/New_Filter/LLM-filter/py_maat/include:/home/filter/New_Filter/LLM-filter/py_maat_standard/includes

# 切换到应用目录
cd /home/filter/New_Filter/LLM-filter

# 启动应用
python main.py