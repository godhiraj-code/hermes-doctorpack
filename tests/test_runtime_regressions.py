from hermes_doctorpack import cli
from hermes_doctorpack.audit import plugin_check


def test_windows_slash_paths(monkeypatch):
    seen = {}
    monkeypatch.setattr(cli, 'config_audit', lambda args: seen.update(args) or {})
    cli.doctorpack_command(r'scan --hermes-home C:\Users\local\hermes')
    assert seen['hermes_home'] == r'C:\Users\local\hermes'


def test_plugin_scope_and_success_counts(tmp_path):
    (tmp_path / 'logs').mkdir()
    (tmp_path / 'logs' / 'gateway.log').write_text(
        'WARNING plugin unrelated failed\n'
        'INFO plugin doctorpack HTTP 200 {"failed":0}\n'
        'WARNING plugin doctorpack timed out\n'
        'ERROR plugin doctorpack {"failed":0}\n', encoding='utf8')
    result = plugin_check({'hermes_home': str(tmp_path), 'plugin_name': 'doctorpack'})
    evidence = next(f['evidence'] for f in result['findings'] if f['id'] == 'plugins.log_evidence')
    assert [e['message'].split()[0] for e in evidence] == ['WARNING', 'ERROR']
