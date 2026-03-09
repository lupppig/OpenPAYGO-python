from io import StringIO
from unittest.mock import patch

import pytest

from openpaygo.cli import main


def test_cli_token_generate():
    test_args = [
        "openpaygo",
        "token",
        "generate",
        "--key",
        "dac86b1a29ab82edc5fbbc41ec9530f6",
        "--count",
        "1",
        "--value",
        "7",
    ]
    with patch("sys.argv", test_args):
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            main()
            output = mock_stdout.getvalue()
            assert "Successfully generated token!" in output
            assert "Token:" in output
            assert "New Count: 2" in output


def test_cli_token_decode():
    test_args = [
        "openpaygo",
        "token",
        "decode",
        "--token",
        "082162833",
        "--key",
        "dac86b1a29ab82edc5fbbc41ec9530f6",
        "--count",
        "1",
    ]
    with patch("sys.argv", test_args):
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            main()
            output = mock_stdout.getvalue()
            assert "Valid: Yes" in output
            assert "Token Type: ADD_TIME" in output
            assert "Value: 7" in output
            assert "Updated Count: 2" in output


def test_cli_invalid_command():
    test_args = ["openpaygo", "unknown_command"]
    with patch("sys.argv", test_args):
        with pytest.raises(SystemExit):
            main()
