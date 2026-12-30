from pathlib import Path

import catkit2.config


def read_config(config_dir=None):
    if config_dir is None:
        config_dir = Path(__file__).parent

    return catkit2.config.read_config(config_dir)
