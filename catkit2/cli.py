import os
from pathlib import Path

import click

from catkit2.config import read_config
from catkit2.testbed.testbed import Testbed


def resolve_config_dir(config_dir=None):
    '''Resolve the config directory to use.

    An explicit directory takes precedence over the
    ``CATKIT2_CONFIG_DIR`` environment variable. If neither is given,
    there is no default: a `ValueError` is raised.

    Parameters
    ----------
    config_dir : path-like or None
        Config directory given explicitly, e.g. via ``--config-dir``.

    Returns
    -------
    pathlib.Path
        The resolved config directory.
    '''
    if config_dir is None or not str(config_dir).strip():
        config_dir = os.environ.get('CATKIT2_CONFIG_DIR', '').strip() or None

    if config_dir is None:
        raise ValueError('No config directory specified: pass --config-dir or set CATKIT2_CONFIG_DIR')

    config_dir = Path(config_dir).expanduser()

    if not config_dir.is_dir():
        raise ValueError(f'Config directory does not exist or is not a directory: {config_dir}')

    return config_dir


def _validate_port(port):
    try:
        port = int(port)
    except (TypeError, ValueError):
        raise ValueError(f'Invalid port: {port!r}')

    if not 1 <= port <= 65535:
        raise ValueError(f'Port out of range (1-65535): {port}')

    return port


def _resolve_port(config, port):
    if port is not None:
        return _validate_port(port)

    try:
        default_port = config['testbed']['default_port']
    except (KeyError, TypeError):
        raise ValueError('No port specified with --port and the config does not define testbed.default_port')

    return _validate_port(default_port)


def start_server(config_dir=None, port=None, simulated=False):
    '''Read the config in `config_dir` and run the testbed server.

    Parameters
    ----------
    config_dir : path-like or None
        Config directory. If None, resolved from the
        ``CATKIT2_CONFIG_DIR`` environment variable (see
        `resolve_config_dir`).
    port : int or None
        Port to operate on. If None, taken from the config's
        ``testbed.default_port``.
    simulated : bool
        Whether to operate in simulated mode.
    '''
    config_dir = resolve_config_dir(config_dir)
    config = read_config(config_dir)

    for section in ('services', 'testbed'):
        if not isinstance(config.get(section), dict):
            raise ValueError(f'Config directory {config_dir} does not define a {section!r} section')

    port = _resolve_port(config, port)

    mode = 'simulated' if simulated else 'hardware'
    print(f'Starting CATKit2 testbed server on port {port} (config directory: {config_dir}, mode: {mode})', flush=True)

    server = Testbed(port, simulated, config)
    server.run()


@click.group(name='catkit2')
def main():
    '''CATKit2 testbed control.'''
    pass


@main.group()
def start():
    '''Start testbed components.'''
    pass


@start.command()
@click.option('--config-dir', 'config_dir', default=None, envvar='CATKIT2_CONFIG_DIR', show_envvar=True, metavar='DIR', help='Config directory.')
@click.option('--port', type=click.IntRange(1, 65535), default=None, help='Port to operate on. Defaults to testbed.default_port from the config.')
@click.option('--simulated', is_flag=True, help='Operate in simulated mode.')
def server(config_dir, port, simulated):
    '''Start the testbed server.'''
    try:
        start_server(config_dir, port=port, simulated=simulated)
    except (OSError, ValueError, KeyError) as error:
        raise click.ClickException(str(error))
