import sys
from xml.etree import ElementTree

import pytest
from sphinx.cmd.build import build_main


def test_generate_config(tmp_path, monkeypatch):
    pytest.importorskip("astropy", minversion="4.1")

    # Use a small package with a known option instead of depending on the
    # contents of Astropy's own configuration file.
    package = tmp_path / "example_config_package"
    package.mkdir()
    (package / "__init__.py").write_text("""
from astropy.config import ConfigItem, ConfigNamespace


class Conf(ConfigNamespace):
    retries = ConfigItem(3, "Number of retries.")
""")
    monkeypatch.syspath_prepend(str(tmp_path))

    (tmp_path / "conf.py").write_text(
        "extensions = ['sphinx_astropy.ext.generate_config']\n"
    )
    (tmp_path / "index.rst").write_text(
        ".. generate_config:: example_config_package\n"
    )
    output = tmp_path / "xml"
    try:
        status = build_main(["-W", "-b", "xml", str(tmp_path), str(output)])
    finally:
        sys.modules.pop(package.name, None)

    assert status == 0
    document = ElementTree.parse(output / "index.xml")
    block = document.find(".//literal_block")
    assert block is not None
    assert "Number of retries." in block.text
    assert "# retries = 3" in block.text
