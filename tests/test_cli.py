import pytest

from catkit2 import cli


def test_resolve_config_dir_argument_takes_precedence(tmp_path, monkeypatch):
    other = tmp_path / 'other'
    other.mkdir()
    monkeypatch.setenv('CATKIT2_CONFIG_DIR', str(other))

    assert cli.resolve_config_dir(tmp_path) == tmp_path


def test_resolve_config_dir_from_environment(tmp_path, monkeypatch):
    monkeypatch.setenv('CATKIT2_CONFIG_DIR', str(tmp_path))

    assert cli.resolve_config_dir() == tmp_path


def test_resolve_config_dir_not_set(tmp_path, monkeypatch):
    monkeypatch.delenv('CATKIT2_CONFIG_DIR', raising=False)

    with pytest.raises(ValueError, match='CATKIT2_CONFIG_DIR'):
        cli.resolve_config_dir()


def test_resolve_config_dir_empty_environment(tmp_path, monkeypatch):
    monkeypatch.setenv('CATKIT2_CONFIG_DIR', '  ')

    with pytest.raises(ValueError, match='CATKIT2_CONFIG_DIR'):
        cli.resolve_config_dir()


def test_resolve_config_dir_missing_directory(tmp_path, monkeypatch):
    monkeypatch.delenv('CATKIT2_CONFIG_DIR', raising=False)

    with pytest.raises(ValueError, match='does not exist'):
        cli.resolve_config_dir(tmp_path / 'does-not-exist')


class FakeTestbed:
    instances = []

    def __init__(self, port, simulated, config):
        self.port = port
        self.simulated = simulated
        self.config = config
        self.ran = False
        FakeTestbed.instances.append(self)

    def run(self):
        self.ran = True


@pytest.fixture
def fake_testbed(monkeypatch):
    FakeTestbed.instances = []

    def fake_read_config(config_dir):
        return {
            'services': {},
            'testbed': {'default_port': 5235},
        }

    monkeypatch.setattr(cli, 'Testbed', FakeTestbed)
    monkeypatch.setattr(cli, 'read_config', fake_read_config)

    return FakeTestbed


def test_start_server_uses_config_default_port(tmp_path, fake_testbed):
    cli.start_server(tmp_path)

    server = fake_testbed.instances[0]
    assert server.port == 5235
    assert server.simulated is False
    assert server.ran


def test_start_server_explicit_port_and_simulated(tmp_path, fake_testbed):
    cli.start_server(tmp_path, port=9999, simulated=True)

    server = fake_testbed.instances[0]
    assert server.port == 9999
    assert server.simulated is True


def test_start_server_missing_default_port(tmp_path, fake_testbed, monkeypatch):
    monkeypatch.setattr(cli, 'read_config', lambda config_dir: {'services': {}, 'testbed': {}})

    with pytest.raises(ValueError, match='default_port'):
        cli.start_server(tmp_path)


def test_start_server_missing_section(tmp_path, fake_testbed, monkeypatch):
    monkeypatch.setattr(cli, 'read_config', lambda config_dir: {'testbed': {'default_port': 1}})

    with pytest.raises(ValueError, match="'services'"):
        cli.start_server(tmp_path)
