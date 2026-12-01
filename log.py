import logging
import os
import sys
from logging.handlers import RotatingFileHandler

if getattr(sys, "frozen", False):          # PyInstaller 打包后
    BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "app.log")

_FMT = "%(asctime)s [%(levelname)-5s] %(name)s: %(message)s"
_DATEFMT = "%Y-%m-%d %H:%M:%S"



def setup_logging(level=logging.INFO, console=True):
    """初始化日志。重复调用安全。"""
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger("gmp")      # 自己的命名空间，别用 root
    logger.setLevel(logging.DEBUG)         # 总闸开到最低，让 handler 去过滤
    logger.propagate = False               # 不往 root 冒泡，否则每条打两遍

    if logger.handlers:                    # 已经初始化过就不再重复加
        return logger

    fmt = logging.Formatter(_FMT, datefmt=_DATEFMT)

    # 文件：2MB 轮转，留 5 份，UTF-8（Windows 默认 GBK 会炸中文）
    fh = RotatingFileHandler(
        LOG_FILE,
        maxBytes=2 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
        delay=True,                        # 不写日志就不建文件
    )
    fh.setLevel(level)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    if console:
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(level)
        ch.setFormatter(fmt)
        logger.addHandler(ch)

    return logger


def install_excepthook(logger):
    """未捕获的异常也写进日志，而不是只在控制台闪一下"""
    def _hook(exc_type, exc, tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc, tb)
            return
        logger.critical("未捕获异常", exc_info=(exc_type, exc, tb))
    sys.excepthook = _hook


log = logging.getLogger("gmp")

level = logging.DEBUG if os.getenv("GMP_DEBUG") else logging.INFO
log = setup_logging(level)