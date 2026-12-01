"""Contract tests for the Claim Matrix report export buttons (v2.3.0)."""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INDEX = os.path.join(ROOT, "public", "index.html")


def _html():
    with open(INDEX, encoding="utf-8") as f:
        return f.read()


def test_export_buttons_present_in_claims_card():
    html = _html()
    for needle in ("btnCopyMatrix", "btnDownloadMatrix", "Copy Report", "Download .md"):
        assert needle in html, f"missing {needle}"
    # Buttons live inside the claims tab card, next to Analyze Claims.
    claims = html.split('id="tab-claims"', 1)[1].split("</section>", 1)[0]
    assert "btnAnalyzeClaims" in claims
    assert "btnCopyMatrix" in claims
    assert "btnDownloadMatrix" in claims


def test_export_reads_live_textarea_value_not_default_text():
    html = _html()
    # textContent on a textarea only sees the default value; the live report
    # must come from .value.
    assert "md.value" in html or "claimsMarkdown').value" in html or 'claimsMarkdown").value' in html
    block = html.split("function currentMatrixText", 1)[1][:400]
    assert ".value" in block


def test_download_names_file_from_sanitized_title():
    html = _html()
    assert "lastMatrixTitle" in html
    assert "url_or_title" in html
    assert ".toLowerCase().replace(/[^a-z0-9]+/g, '-')" in html
    assert "text/markdown" in html
    assert ".md" in html


def test_export_adds_no_network_sinks_or_secrets():
    html = _html()
    start = html.index("document.getElementById('btnCopyMatrix')")
    end = html.index("showToast('Matrix report downloaded');") + 120
    block = html[start:end]
    assert "fetch(" not in block
    assert "XMLHttpRequest" not in block
    assert "innerHTML" not in block
    assert "apiKey" not in block
    assert "localStorage" not in block
