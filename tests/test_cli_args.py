from __future__ import annotations

import os

from nxdk_pgraph_test_runner import apply_args_to_config, parse_args
from nxdk_pgraph_test_runner.config import Config


def test_output_dir_argument_overrides_config(tmp_path):
    output_dir = str(tmp_path / "out")
    config = Config()

    apply_args_to_config(parse_args(["-o", output_dir]), config)

    assert callable(config.set_output_dir)
    assert config.to_dict()["output_dir"] == output_dir
    assert config.ensure_output_dir() == output_dir
    assert os.path.isdir(output_dir)


def test_work_dir_argument_overrides_config(tmp_path):
    work_dir = str(tmp_path / "work")
    config = Config()

    apply_args_to_config(parse_args(["--work-dir", work_dir]), config)

    assert callable(config.set_work_dir)
    assert config.to_dict()["work_dir"] == work_dir
    assert config.ensure_data_dir() == os.path.join(work_dir, "data")


def test_output_and_work_dir_default_when_not_provided(tmp_path):
    config = Config(work_dir=str(tmp_path / "work"), output_dir=str(tmp_path / "out"))

    apply_args_to_config(parse_args([]), config)

    assert config.to_dict()["work_dir"] == str(tmp_path / "work")
    assert config.to_dict()["output_dir"] == str(tmp_path / "out")


def test_simple_arguments_override_config():
    config = Config()

    apply_args_to_config(
        parse_args(
            [
                "--emulator-commandline",
                "xemu -dvd_path {ISO}",
                "--iso-path",
                "/path/to/tests.iso",
                "--ftp-ip",
                "1.2.3.4",
                "-I",
                "lo0",
                "--override-ftp-ip",
                "10.0.2.2",
                "-T",
                "42",
                "--just-suites",
                "Suite A",
                "Suite B",
            ]
        ),
        config,
    )

    assert config.build_emulator_command("x.iso") == ["xemu", "-dvd_path", "x.iso"]
    assert config.iso_path == "/path/to/tests.iso"
    assert config.ftp_ip == "1.2.3.4"
    assert config.ftp_preferred_interface == "lo0"
    assert config.ftp_ip_override == "10.0.2.2"
    assert config.timeout_seconds == 42
    assert config.suite_allowlist == ["Suite A", "Suite B"]
