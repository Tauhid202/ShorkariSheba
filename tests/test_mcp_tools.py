from mcp_server.tools import generate_checklist, check_application_status, find_nearest_office

def test_mcp_generate_checklist():
    res = generate_checklist("Passport")
    assert res["service_type"] == "Passport"
    assert len(res["required_documents"]) > 0
    assert "fee_breakdown" in res

def test_mcp_status_lookup():
    res = check_application_status("PASS-8829104")
    assert res["found"] is True
    assert res["data"]["applicant_name"] == "Tanvir Hasan"

def test_mcp_office_locator():
    res = find_nearest_office("NID", "Dhaka")
    assert res["found"] is True
    assert "Agargaon" in res["office"]["office_name"]
