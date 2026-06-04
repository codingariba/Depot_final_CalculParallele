import logging
import json

def setup_logger(name, logfile):
    logger= logging.getLogger(name)
    logger.setLevel(logging.INFO)

    fh= logging.FileHandler(logfile)
    fh.setLevel(logging.INFO)

    formatter= logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)

    if not logger.handlers:
        logger.addHandler(fh)
    return logger

def log_dict(logger, dict_data):
    logger.info(json.dumps(dict_data))