import asyncio
import json
import sys
from mcp.server.fastmcp import FastMCP
from mcp_server.tools import generate_checklist, check_application_status, find_nearest_office

# Initialize official FastMCP server instance
mcp_app = FastMCP("ShorkariSheba Government MCP Server")

@mcp_app.tool()
def tool_generate_checklist(service_type: str, applicant_details: str = "") -> str:
    """
    Generate required document checklist and fee breakdown for Bangladeshi government service.
    
    Args:
        service_type: One of 'NID', 'Passport', 'Birth Certificate', 'Land Record', 'Trade License'
        applicant_details: Additional details (e.g. age, urgency, minor status)
    """
    res = generate_checklist(service_type, applicant_details)
    return json.dumps(res, indent=2, ensure_ascii=False)

@mcp_app.tool()
def tool_check_application_status(tracking_id: str) -> str:
    """
    Check application status and stage for a given tracking ID (e.g., PASS-8829104, NID-2026-88412).
    
    Args:
        tracking_id: Tracking ID or Application Reference number
    """
    res = check_application_status(tracking_id)
    return json.dumps(res, indent=2, ensure_ascii=False)

@mcp_app.tool()
def tool_find_nearest_office(service_type: str, district: str) -> str:
    """
    Find local government office location, address, helpline, and office hours for a given district.
    
    Args:
        service_type: Service category name (NID, Passport, Birth Certificate, Land Record, Trade License)
        district: District name in Bangladesh (e.g., Dhaka, Chittagong, Sylhet, Rajshahi, Khulna)
    """
    res = find_nearest_office(service_type, district)
    return json.dumps(res, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    mcp_app.run(transport='stdio')
