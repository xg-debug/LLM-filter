#!/bin/bash

curl -X POST "http://localhost:8000/get_data/" \
-H "Content-Type: application/json" \
-d '{
    "texts": [["这个残废人需要帮助"], ["那个瞎子走路要小心"], ["不要叫他傻子"]],
    "source_ids": ["id1", "id2", "id3"],
    "platform": 0
}'