"""Contract tests for the Knowledge Graph SVG export buttons (Copy SVG / Download .svg)."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INDEX = os.path.join(ROOT, "public", "index.html")


def _html():
    with open(INDEX, encoding="utf-8") as f:
        return f.read()


def test_svg_export_buttons_present_in_visualizer_card():
    html = _html()
    for needle in ("btnCopyKgSvg", "btnDownloadKgSvg", "Copy SVG", "Download .svg"):
        assert needle in html, f"missing {needle}"
    # Buttons live inside the visualizer tab card, next to Refresh Graph.
    vis = html.split('id="tab-visualizer"', 1)[1].split("</section>", 1)[0]
    assert "btnRefreshGraph" in vis
    assert "btnCopyKgSvg" in vis
    assert "btnDownloadKgSvg" in vis


def test_export_serializes_live_svg_not_stale_text():
    html = _html()
    # The live graph is an injected <svg> inside #kgSvgStage; the export must
    # serialize that live node (XMLSerializer), not a stale text snapshot.
    assert "function currentKgSvgMarkup" in html
    block = html.split("function currentKgSvgMarkup", 1)[1][:400]
    assert "kgSvgStage" in block
    assert "querySelector('svg')" in block
    assert "XMLSerializer" in block


def test_download_names_file_from_sanitized_site_slug():
    html = _html()
    start = html.index("document.getElementById('btnDownloadKgSvg')")
    block = html[start:start + 1200]
    assert "getFormConfig().site_name" in block
    assert ".toLowerCase().replace(/[^a-z0-9_-]+/g, '-')" in block
    assert "image/svg+xml" in block
    assert "knowledge-graph.svg" in block


def test_export_adds_no_network_sinks_or_secrets():
    html = _html()
    start = html.index("function currentKgSvgMarkup")
    end = html.index("showToast('Knowledge graph SVG downloaded');") + 120
    block = html[start:end]
    assert "fetch(" not in block
    assert "XMLHttpRequest" not in block
    assert "innerHTML" not in block
    assert "apiKey" not in block
    assert "localStorage" not in block


def test_export_guards_empty_stage_with_toast():
    html = _html()
    assert html.count("showToast('Refresh Graph first')") == 2
