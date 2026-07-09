# coding=UTF-8
import numpy as np
from .init_args_n import *
import redis
from cffi import FFI
# maat 用c++实现


def getHead():
    HEAD = """
        enum maat_operation
        {
            MAAT_OP_DEL = 0,
            MAAT_OP_ADD,
            MAAT_OP_RENEW_TIMEOUT // Rule expire time is changed to now+cmd->expire_after
        };

        struct maat_cmd_line
        {
            const char *table_name;
            const char *table_line;
            long long rule_id; // for MAAT_OP_DEL, only rule_id and table_name are necessary.
            int expire_after;  // expired after $timeout$ seconds, set to 0 for never timeout.
        };
        int maat_cmd_set_line(struct maat *maat_instance, const struct maat_cmd_line *line_rule);

        int maat_cmd_set_file(struct maat *maat_instance, const char *key, const char *value,
                            size_t size, enum maat_operation op);

        long long maat_cmd_incrby(struct maat *maat_instance, const char *key, int increment);

        int maat_cmd_flushDB(struct maat *maat_instance);

        struct maat;

        struct maat_hit_path
        {
            int Nth_scan;
            int vtable_id; // 0 is not a virtual table.
            long long item_id;
            long long sub_group_id;
            long long top_group_id;
            long long compile_id;
        };

        struct maat_hit_group {
            long long item_id;
            long long group_id;
            int vtable_id;
        };

        enum maat_scan_status
        {
            MAAT_SCAN_ERR = -1, // scan error
            MAAT_SCAN_OK,       // scan but not hit(group or compile)
            MAAT_SCAN_HALF_HIT, // half hit: hit group, not hit compile
            MAAT_SCAN_HIT       // scan hit compile
        };

        enum maat_update_type
        {
            MAAT_UPDATE_TYPE_INVALID = 0,
            MAAT_UPDATE_TYPE_FULL,
            MAAT_UPDATE_TYPE_INC
        };

        enum maat_list_type
        {
            MAAT_LIST_TYPE_FULL = 1,
            MAAT_LIST_TYPE_INC
        };

        struct ip_addr
        {
            int ip_type; // 4: IPv4, 6: IPv6
            union
            {
                unsigned int ipv4; // network order
                unsigned int ipv6[4];
            };
        };

        enum log_level
        {
            LOG_LEVEL_TRACE,
            LOG_LEVEL_DEBUG,
            LOG_LEVEL_INFO,
            LOG_LEVEL_WARN,
            LOG_LEVEL_ERROR,
            LOG_LEVEL_FATAL
        };

        typedef void maat_start_callback_t(int update_type, void *u_param);

        typedef void maat_update_callback_t(int table_id, const char *table_line, void *u_para);

        typedef void maat_finish_callback_t(void *u_para);

        typedef void maat_ex_new_func_t(const char *table_name, int table_id, const char *key,
                                        const char *table_line, void **ad, long argl, void *argp);

        typedef void maat_ex_free_func_t(int table_id, void **ad, long argl, void *argp);

        typedef void maat_ex_dup_func_t(int table_id, void **to, void **from, long argl, void *argp);

        struct maat_options;

        struct maat_options *maat_options_new(void);

        void maat_options_free(struct maat_options *opts);

        int maat_options_set_instance_name(struct maat_options *opts, const char *instance_name);

        int maat_options_set_caller_thread_number(struct maat_options *opts, size_t n_thread);

        int maat_options_set_accept_tags(struct maat_options *opts, const char *accept_tags);

        int maat_options_set_rule_effect_interval_ms(struct maat_options *opts, int interval_ms);

        int maat_options_set_rule_update_checking_interval_ms(struct maat_options *opts, int interval_ms);

        int maat_options_set_gc_timeout_ms(struct maat_options *opts, int interval_ms);

        int maat_options_set_deferred_load_on(struct maat_options *opts);

        int maat_options_set_stat_on(struct maat_options *opts);

        int maat_options_set_perf_on(struct maat_options *opts);

        int maat_options_set_foreign_cont_dir(struct maat_options *opts, const char *dir);

        int maat_options_set_logger(struct maat_options *opts, const char *log_path,
                                    enum log_level level);

        int maat_options_set_iris(struct maat_options *opts, const char *full_directory,
                                const char *increment_directory);

        int maat_options_set_json_file(struct maat_options *opts, const char *json_filename);

        int maat_options_set_json_file_gzip_flag(struct maat_options *opts, int flag);

        int maat_options_set_json_file_decrypt_key(struct maat_options *opts, const char *decrypt_key);

        int maat_options_set_redis(struct maat_options *opts, const char *redis_ip,
                                uint16_t redis_port, int redis_db);

        int maat_options_set_stat_file(struct maat_options *opts, const char *stat_filename);

        struct maat *maat_new(struct maat_options *opts, const char *table_info_path);
        void maat_free(struct maat *instance);

        int maat_helper_read_column(const char *table_line, int Nth_column,
                                    size_t *column_offset, size_t *column_len);

        int maat_helper_verify_regex_expression(const char *expression);

        int maat_get_table_id(struct maat *instance, const char *table_name);

        int maat_table_callback_register(struct maat *instance, int table_id,
                                        maat_start_callback_t *start,
                                        maat_update_callback_t *update,
                                        maat_finish_callback_t *finish,
                                        void *u_para);

        int maat_plugin_table_ex_schema_register(struct maat *instance, const char *table_name,
                                                maat_ex_new_func_t *new_func,
                                                maat_ex_free_func_t *free_func,
                                                maat_ex_dup_func_t *dup_func,
                                                long argl, void *argp);
        void *maat_plugin_table_get_ex_data(struct maat *instance, int table_id,
                                            const char *key, size_t key_len);

        int maat_ip_plugin_table_get_ex_data(struct maat *instance, int table_id,
                                            const struct ip_addr *ip, void **ex_data_array,
                                            size_t n_ex_data);

        int maat_fqdn_plugin_table_get_ex_data(struct maat *instance, int table_id,
                                            const char *fqdn, void **ex_data_array,
                                            size_t n_ex_data);

        int maat_bool_plugin_table_get_ex_data(struct maat *instance, int table_id,
                                            unsigned long long *item_ids, size_t n_item,
                                            void **ex_data_array, size_t n_ex_data);
        struct maat_state;

        int maat_scan_flag(struct maat *instance, int table_id,
                        long long flag, long long *results, size_t n_result,
                        size_t *n_hit_result, struct maat_state *state);
        int maat_scan_integer(struct maat *instance, int table_id,
                            long long integer, long long *results, size_t n_result,
                            size_t *n_hit_result, struct maat_state *state);

        int maat_scan_ipv4(struct maat *instance, int table_id,
                        uint32_t ip_addr, uint16_t port, int protocol,
                        long long *results, size_t n_result,
                        size_t *n_hit_result, struct maat_state *state);
        int maat_scan_ipv6(struct maat *instance, int table_id,
                        uint8_t *ip_addr, uint16_t port, int protocol,
                        long long *results, size_t n_result,
                        size_t *n_hit_result, struct maat_state *state);
        int maat_scan_string(struct maat *instance, int table_id,
                            const char *data, size_t data_len, long long *results,
                            size_t n_result, size_t *n_hit_result,
                            struct maat_state *state);
        struct maat_stream;
        struct maat_stream *maat_stream_new(struct maat *instance, int table_id,
                                            struct maat_state *state);
        int maat_stream_scan(struct maat_stream *stream, const char *data, int data_len,
                            long long *results, size_t n_result, size_t *n_hit_result,
                            struct maat_state *state);
        void maat_stream_free(struct maat_stream *stream);
        struct maat_state *maat_state_new(struct maat *instance, int thread_id);
        void maat_state_reset(struct maat_state *state);
        void maat_state_free(struct maat_state *state);
        int maat_state_set_scan_district(struct maat_state *state, int table_id,
                                        const char *district, size_t district_len);
        int maat_state_set_last_scan(struct maat_state *state);
        int maat_state_set_scan_compile_table(struct maat_state *state, int compile_table_id);
        int maat_state_get_hit_paths(struct maat_state *state, struct maat_hit_path *paths,
                                    size_t n_path);
        size_t maat_state_get_scan_count(struct maat_state *state);
        int maat_state_get_hit_groups(struct maat_state *state, enum maat_list_type type,
                              struct maat_hit_group *groups, size_t n_group);
        int maat_hit_group_compile_id(struct maat *instance, struct maat_hit_group *group);
    """
    return HEAD


def initSetting():
    ffi = FFI()
    ffi.cdef(getHead())
    lib = ffi.dlopen(libPATH)
    opts = lib.maat_options_new()
    lib.maat_options_set_redis(opts, redis_ip, redis_port, redis_db)
    lib.maat_options_set_logger(opts, logPATH, 0)
    _shared_maat_inst = lib.maat_new(opts, table_info_path)
    lib.maat_cmd_flushDB(_shared_maat_inst)
    cleanDB1()
    lib.maat_free(_shared_maat_inst)
    _shared_maat_inst = lib.maat_new(opts, table_info_path)
    lib.maat_options_free(opts)
    if _shared_maat_inst is None:
        print("_shared_maat_inst初始化出错了")
    print("redis初始化完成")
    return _shared_maat_inst, lib, ffi


def cleanDB1():
    # 连接到Redis
    r = redis.Redis()
    # 选择db=1的数据库
    r.select(redis_db+1)
    # 清空db=1的数据库
    r.flushdb()
    r.close()


def initSetting_no():
    ffi = FFI()
    ffi.cdef(getHead())
    lib = ffi.dlopen(libPATH)
    opts = lib.maat_options_new()
    lib.maat_options_set_redis(opts, redis_ip, redis_port, redis_db)
    lib.maat_options_set_logger(opts, logPATH, 0)
    _shared_maat_inst = lib.maat_new(opts, table_info_path)
    lib.maat_options_free(opts)
    if _shared_maat_inst is None:
        print("_shared_maat_inst初始化出错了")
    print("redis初始化完成(未清空redis函数)")
    return _shared_maat_inst, lib, ffi


def transBytes(str):
    return str.encode("utf-8")


def transChar(ffi, str):
    return ffi.new("char[]", str.encode())


def transSize_t(num):
    return np.uint64(num)
