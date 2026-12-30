import yaml
import os
from pathlib import Path

__all__ = ['read_config', 'read_config_files']

def _get_yaml_loader(config_path):
    def path_constructor(loader, node):
        path = loader.construct_scalar(node)
        path = os.path.expanduser(path)

        if not os.path.isabs(path):
            path = os.path.abspath(os.path.join(config_path, path))

        return path

    class Loader(yaml.SafeLoader):
        pass

    Loader.add_constructor('!path', path_constructor)
    return Loader

def _read_config_file(config_file):
    contents = config_file.read_text()
    loader = _get_yaml_loader(config_file.parent)

    return yaml.load(contents, Loader=loader)

def read_config_files(config_files):
    '''Read configuration files and return a single configuration.

    Each file creates its own section in the returned configuration
    dictionary, named after its filename without file extension. Two
    files that would create the same section are an error; files are
    normally all read from a single directory (see `read_config`).

    Parameters
    ----------
    config_files : iterable of Path objects
        The configuration files to be read in.

    Returns
    -------
    dict
        A dictionary containing all configuration as read in from the files.
    '''
    config = {}

    for config_file in config_files:
        section = os.path.splitext(config_file.name)[0]
        if section in config:
            raise ValueError(f'Duplicate config section {section!r}')
        config[section] = _read_config_file(config_file)

    return config

def read_config(config_dir):
    '''Read all configuration files in a directory.

    All ``.yml`` and ``.yaml`` files in the directory are read in, each
    becoming a section named after its filename without extension.

    Parameters
    ----------
    config_dir : path-like
        Directory containing the configuration files.

    Returns
    -------
    dict
        A dictionary containing all configuration as read in from the files.
    '''
    config_dir = Path(config_dir).expanduser()

    if not config_dir.is_dir():
        raise NotADirectoryError(f'Config directory does not exist or is not a directory: {config_dir}')

    config_files = [*config_dir.glob('*.yml'), *config_dir.glob('*.yaml')]

    if not config_files:
        raise FileNotFoundError(f'No config files (*.yml, *.yaml) found in: {config_dir}')

    return read_config_files(config_files)
