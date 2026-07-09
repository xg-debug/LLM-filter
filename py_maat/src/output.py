from . import loadData



def outputStatus(texts, source_ids, status_id, source_type, platform, privacy_replace, hit_groupword,hit_keywords,sensitiveCategories):
    data = {
        "texts": texts,
        "source_ids": source_ids,
        "status_id": status_id,
        "source_type": source_type,
        "platform": platform,
        "privacy_replace": privacy_replace,
        "hit_groupword": hit_groupword,
        "hit_keywords":hit_keywords,
        "sensitiveCategories":sensitiveCategories,
        "standardwords":standardwords
    }
    loadData.saveOutput(data)
    return data


text = [['习近平    xjp    xjb'], ['asdfasdfasdf']]
source_ids = [['asdfasdgs'], ['asdfasdfasdf']]
status_id, source_type, platform, privacy_replace, hit_groupword, send_to_pcl,standardwords = 1, 2, 3, 4, 5, 6,7

