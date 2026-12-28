"""Native architecture selection for the downloader CLI."""
from unittest.mock import patch

import pytest

from blender_downloader import run


@pytest.mark.parametrize(
    ('host_os', 'machine', 'version', 'options', 'expected'),
    (
        ('windows', 'ARM64', '4.3.0', (), 'windows-arm64.zip'),
        ('macos', 'arm64', '4.3.0', (), 'macos-arm64.dmg'),
        ('macos', 'aarch64', '4.3.0', (), 'macos-arm64.dmg'),
        ('windows', 'AMD64', '4.3.0', (), 'windows-x64.zip'),
        ('macos', 'x86_64', '4.3.0', (), 'macos-x64.dmg'),
        ('windows', 'ARM64', '4.3.0', ('--arch', 'x64'), 'windows-x64.zip'),
        ('windows', 'ARM64', '4.3.0', ('--os', 'macos'), 'macos-x64.dmg'),
        ('windows', 'ARM64', '4.2.0', (), 'windows-x64.zip'),
        ('macos', 'arm64', '2.92.0', (), 'macOS.dmg'),
    ),
)
def test_native_architecture(  # noqa: PLR0917
    monkeypatch, tmp_path, host_os, machine, version, options, expected,
):
    monkeypatch.setattr('blender_downloader.get_running_os', lambda: host_os)
    monkeypatch.setattr('platform.machine', lambda: machine)
    major_minor = '.'.join(version.split('.')[:2])
    if version == '4.3.0':
        suffixes = (
            'windows-arm64.zip', 'windows-x64.zip',
            'macos-arm64.dmg', 'macos-x64.dmg',
        )
    else:
        suffixes = (expected,)

    def releases(url, **_kwargs):
        if url.endswith('/release/'):
            return f'<a href="Blender{major_minor}/">'
        return '\n'.join(
            f'<a href="blender-{version}-{suffix}">' for suffix in suffixes
        )

    monkeypatch.setattr('blender_downloader.GET', releases)
    with patch('blender_downloader.download_release') as download:
        assert run([
            version, '--no-cache', '--output-directory', str(tmp_path),
            *options,
        ]) == 0
    expected_url = (
        'https://download.blender.org/release/'
        f'Blender{major_minor}/blender-{version}-{expected}'
    )
    download.assert_called_once_with(expected_url, str(tmp_path), quiet=False)
