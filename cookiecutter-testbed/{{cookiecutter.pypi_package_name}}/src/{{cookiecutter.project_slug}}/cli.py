'''
The control software for an example testbed called {{cookiecutter.project_slug}}.

Usage:
  {{cookiecutter.project_slug}} start server [--port PORT_ID] [--simulated] [--config-dir DIR]
  {{cookiecutter.project_slug}} (-h | --help)
  {{cookiecutter.project_slug}} --version

Options:
  -p, --port PORT_ID      The port number on which the testbed server operates.
                          Defaults to testbed.default_port in the config file.
  --simulated             Whether the testbed server should be run in simulated mode.
  --config-dir DIR        Config directory. Defaults to the config directory of
                          this package, or $CATKIT2_CONFIG_DIR if that is set.
  -h, --help              Show this help message and exit.
  --version               Show version and exit.
'''

import os
from pathlib import Path

from docopt import docopt

import catkit2.cli


def main():
    arguments = docopt(__doc__, version='0.1')

    if arguments['start']:
        config_dir = arguments['--config-dir']
        if config_dir is None and not os.environ.get('CATKIT2_CONFIG_DIR', '').strip():
            config_dir = Path(__file__).parent / 'config'

        try:
            catkit2.cli.start_server(config_dir, port=arguments['--port'], simulated=arguments['--simulated'])
        except (OSError, ValueError, KeyError) as error:
            raise SystemExit(f'error: {error}')
