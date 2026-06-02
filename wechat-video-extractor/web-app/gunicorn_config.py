# Gunicorn配置文件

import multiprocessing

# 服务器套接字
bind = "0.0.0.0:5000"

# 工作进程数
# 建议：CPU核心数 * 2 + 1
workers = multiprocessing.cpu_count() * 2 + 1

# 工作类
worker_class = "sync"

# 超时（秒）
timeout = 120

# 保持 alive
keepalive = 5

# 日志
accesslog = "-"
errorlog = "-"
loglevel = "info"

# 进程命名
proc_name = "wechat-video-extractor"

# 守护进程（在后台运行）
# daemon = True

# PID文件
# pidfile = "/tmp/gunicorn.pid"

# 预加载应用（节省内存）
preload_app = True

# 最大并发连接数
max_requests = 1000
max_requests_jitter = 50

# 临时文件夹
tmp_upload_dir = None

# 服务器钩子
def on_starting(server):
    """服务器启动时调用"""
    pass

def post_fork(server, worker):
    """工作进程fork后调用"""
    pass

def pre_exec(server):
    """主进程exec前调用"""
    pass

def pre_fork(server, worker):
    """工作进程fork前调用"""
    pass

def post_worker_init(worker):
    """工作进程初始化后调用"""
    pass

def worker_exit(server, worker):
    """工作进程退出时调用"""
    pass

def worker_abort(worker):
    """工作进程被终止时调用"""
    pass
