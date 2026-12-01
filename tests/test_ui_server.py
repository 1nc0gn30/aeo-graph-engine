"""
Unit tests for AEO Studio UI HTTP server and REST endpoints.
"""

import json
import os
import threading
import urllib.error
import urllib.request
from aeo_graph_engine import __version__ as PKG_VERSION
from aeo_graph_engine.ui_server import start_ui_server


def test_ui_server_get_html(monkeypatch):
    monkeypatch.setenv("AEO_ALLOW_PRIVATE_URLS", "1")
    server = start_ui_server(host="127.0.0.1", port=0)
    host, port = server.server_address
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()

    try:
        url = f"http://{host}:{port}/"
        with urllib.request.urlopen(url) as response:
            assert response.status == 200
            html = response.read().decode("utf-8")
            assert "AEO" in html
            assert "Schema.org" in html

        # Test API Status
        status_url = f"http://{host}:{port}/api/status"
        with urllib.request.urlopen(status_url) as response:
            assert response.status == 200
            data = json.loads(response.read().decode("utf-8"))
            assert data["status"] == "healthy"
            assert data["engine"] == "aeo-graph-engine"
            assert data["version"] == PKG_VERSION

        # Test API Generate
        gen_url = f"http://{host}:{port}/api/generate"
        req_data = json.dumps({"site_name": "API Tester", "domain": "apitester.dev", "niche": "saas"}).encode("utf-8")
        req = urllib.request.Request(gen_url, data=req_data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as response:
            assert response.status == 200
            gen_res = json.loads(response.read().decode("utf-8"))
            assert "schema" in gen_res
            assert "llms_txt" in gen_res
            assert "robots_txt" in gen_res
            assert "validation" in gen_res

        # Test API Inject
        inj_url = f"http://{host}:{port}/api/inject"
        inj_data = json.dumps({"html": "<html><head><title>App</title></head><body></body></html>", "config": {"site_name": "App"}}).encode("utf-8")
        inj_req = urllib.request.Request(inj_url, data=inj_data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(inj_req) as response:
            assert response.status == 200
            inj_res = json.loads(response.read().decode("utf-8"))
            assert '<script type="application/ld+json">' in inj_res["injected_html"]

        # Test API Live Scan endpoint on self (with test-only AEO_ALLOW_PRIVATE_URLS=1)
        scan_url = f"http://{host}:{port}/api/scan"
        scan_data = json.dumps({"url": f"http://{host}:{port}", "max_pages": 1}).encode("utf-8")
        scan_req = urllib.request.Request(scan_url, data=scan_data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(scan_req) as response:
            assert response.status == 200
            scan_res = json.loads(response.read().decode("utf-8"))
            assert "overall_aeo_score" in scan_res
            assert "category_scores" in scan_res
            assert "ai_engine_compatibility" in scan_res
            assert "backlink_and_distribution_intelligence" in scan_res

        # Test GET /api/ai/settings
        ai_set_url = f"http://{host}:{port}/api/ai/settings"
        with urllib.request.urlopen(ai_set_url) as response:
            assert response.status == 200
            ai_data = json.loads(response.read().decode("utf-8"))
            assert "active_provider" in ai_data
            assert "endpoints" in ai_data

        # Test POST /api/ai/test
        ai_test_url = f"http://{host}:{port}/api/ai/test"
        ai_test_req = urllib.request.Request(
            ai_test_url,
            data=json.dumps({"provider": "heuristic"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(ai_test_req) as response:
            assert response.status == 200
            test_res = json.loads(response.read().decode("utf-8"))
            assert test_res["success"] is True

        # Test POST /api/ai/simulate
        sim_url = f"http://{host}:{port}/api/ai/simulate"
        sim_req = urllib.request.Request(
            sim_url,
            data=json.dumps({"brand_name": "TestBrand", "domain": "testbrand.io", "provider": "heuristic"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(sim_req) as response:
            assert response.status == 200
            sim_res = json.loads(response.read().decode("utf-8"))
            assert "TestBrand" in sim_res["simulated_answer"]
            assert "testbrand.io" in sim_res["simulated_answer"]
            assert sim_res["mode"] == "offline_heuristic"

        # Test POST /api/bot-audit
        bot_url = f"http://{host}:{port}/api/bot-audit"
        bot_req = urllib.request.Request(
            bot_url,
            data=json.dumps({"url": f"http://{host}:{port}", "timeout": 2.0}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(bot_req) as response:
            assert response.status == 200
            bot_res = json.loads(response.read().decode("utf-8"))
            assert bot_res["total_bots"] == 10

        # Test POST /api/report
        report_url = f"http://{host}:{port}/api/report"
        report_req = urllib.request.Request(
            report_url,
            data=json.dumps({"url": f"http://{host}:{port}"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(report_req) as response:
            assert response.status == 200
            report_res = json.loads(response.read().decode("utf-8"))
            assert "markdown" in report_res
            assert "html" in report_res
            assert "AEO & Answer Engine Optimization Audit Report" in report_res["markdown"]

    finally:
        server.shutdown()
        server.server_close()
