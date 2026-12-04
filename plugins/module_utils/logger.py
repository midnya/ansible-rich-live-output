from functools import wraps
import logging
import traceback

logger = logging.getLogger("midnya.rlo")

# TODO: Actually make a good logger
def get_logger(filename):
    logging.basicConfig(filename=filename, encoding='utf-8', level=logging.DEBUG)
    logger.debug("Initialized RLO logger")
    return logger

def log_exception(logger):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            try:
                return f(*args, **kwargs)
            except Exception as e:
                logger.exception(traceback.format_exc())
                raise e
        return wrapper
    return decorator
