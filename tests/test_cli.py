import pytest

from stress_hydrique import cli


def test_cli_help_lists_commands(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    output = capsys.readouterr().out
    for command in (
        "ingest-weather",
        "ingest-modis",
        "build-silver",
        "quality",
        "build-gold",
        "train",
        "drift",
        "demo",
        "serve",
    ):
        assert command in output


def test_unknown_command_is_rejected():
    with pytest.raises(SystemExit):
        cli.main(["nimporte-quoi"])
