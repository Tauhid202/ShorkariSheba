import os
import json
from typing import Dict, Any, Optional

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
OFFICE_FILE = os.path.join(DATA_DIR, "office_locations.json")
STATUS_FILE = os.path.join(DATA_DIR, "mock_status_db.json")

def generate_checklist(service_type: str, applicant_details: Optional[str] = "") -> Dict[str, Any]:
    """
    Generates required documents checklist and official government fee breakdown
    for a given service type (NID, Passport, Birth Certificate, Land Record, Trade License).
    """
    st_lower = service_type.strip().lower()
    
    if "passport" in st_lower:
        return {
            "service_type": "Passport",
            "required_documents": [
                "Printed Application Summary & Online Registration Slip",
                "Original Smart NID Card (18+) or 17-Digit Digital Birth Registration Certificate",
                "Online Payment / Bank Chalan Receipt",
                "Existing Passport (Original & Photocopy) if renewing",
                "NOC / GO (if government employee)"
            ],
            "fee_breakdown": {
                "48_pages_5_years_regular": "BDT 4,025",
                "48_pages_5_years_express": "BDT 6,325",
                "48_pages_10_years_regular": "BDT 5,750",
                "64_pages_10_years_regular": "BDT 6,900",
                "64_pages_10_years_express": "BDT 9,200",
                "64_pages_10_years_super_express": "BDT 13,800"
            },
            "portal_url": "https://epassport.gov.bd",
            "notes": "Biometric appointment required at designated Regional Passport Office."
        }
    elif "nid" in st_lower:
        return {
            "service_type": "NID",
            "required_documents": [
                "SSC / Public Exam Certificate or Online Birth Certificate (17-digit)",
                "Parents NID card copies (for father/mother name update)",
                "Utility Bill / Holding Tax Receipt (for address change)",
                "GD Copy from local police station (if lost card re-issue)"
            ],
            "fee_breakdown": {
                "regular_correction_or_reissue": "BDT 230 (BDT 200 fee + 15% VAT BDT 30)",
                "second_time_reissue": "BDT 345 (BDT 300 fee + 15% VAT BDT 45)",
                "urgent_reissue": "BDT 575 (BDT 500 fee + 15% VAT BDT 75)"
            },
            "portal_url": "https://services.nidw.gov.bd",
            "notes": "Requires face verification via NID Wallet App."
        }
    elif "birth" in st_lower:
        return {
            "service_type": "Birth Certificate",
            "required_documents": [
                "Hospital Discharge Certificate or EPI Vaccination Card",
                "17-Digit Digital Birth Certificates of Father and Mother",
                "Parents Smart NID copies",
                "Current Holding Tax Receipt or Utility Bill for address proof"
            ],
            "fee_breakdown": {
                "within_45_days": "FREE",
                "46_days_to_5_years": "BDT 25",
                "after_5_years": "BDT 50",
                "correction_or_english_copy": "BDT 50"
            },
            "portal_url": "https://bdris.gov.bd",
            "notes": "Submit printed application slip to local Ward Councilor / UP office within 15 days."
        }
    elif "land" in st_lower or "khatian" in st_lower or "mutation" in st_lower or "porchia" in st_lower:
        return {
            "service_type": "Land Record",
            "required_documents": [
                "Khatian Number / Dag (Plot) Number / Mouza Details",
                "Registered Deed (Dalil) copy for Namjari",
                "Latest Land Development Tax Receipt (Khajana Dakhila)",
                "Applicant NID & Mobile Number"
            ],
            "fee_breakdown": {
                "khatian_online_search": "FREE",
                "certified_khatian_copy": "BDT 140 (BDT 100 Court Fee + BDT 40 Postal Delivery)",
                "namjari_mutation_total": "BDT 1,170 (Fixed legally: BDT 20 App + BDT 50 Notice + BDT 1000 Correction + BDT 100 Khatian)"
            },
            "portal_url": "https://eporchia.gov.bd & https://land.gov.bd",
            "notes": "Certified hardcopies are delivered directly to home address via Bangladesh Post."
        }
    elif "trade" in st_lower or "license" in st_lower:
        return {
            "service_type": "Trade License",
            "required_documents": [
                "Completed Trade License Application Form",
                "Applicant NID copy & 3 Passport Size Photographs",
                "Office Space Rental Agreement (Chuktipatra) or Land Deed",
                "E-TIN Certificate",
                "Company MoA/AoA & RJSC Incorporation (if Ltd Company)"
            ],
            "fee_breakdown": {
                "union_parishad": "BDT 500 - BDT 2,000",
                "pourashava": "BDT 1,000 - BDT 5,000",
                "city_corporation_it_commercial": "BDT 3,000 - BDT 10,000 + 15% VAT + Signboard tax"
            },
            "portal_url": "https://etradelicense.gov.bd",
            "notes": "Valid for 1 fiscal year (July-June). Renew before Sept 30 annually."
        }
    else:
        return {
            "service_type": service_type,
            "error": "Service type not recognized. Please choose from: NID, Passport, Birth Certificate, Land Record, Trade License."
        }

def check_application_status(tracking_id: str) -> Dict[str, Any]:
    """
    Looks up application progress and tracking state from sandboxed mock database.
    """
    clean_id = tracking_id.strip().upper()
    
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE, 'r', encoding='utf-8') as f:
            mock_db = json.load(f)
            
        if clean_id in mock_db:
            return {
                "found": True,
                "data": mock_db[clean_id]
            }

    # If exact ID not found, return helpful sandbox error with sample working IDs
    return {
        "found": False,
        "query_id": tracking_id,
        "message": f"Tracking ID '{tracking_id}' not found in sandboxed records.",
        "sample_valid_tracking_ids": [
            "NID-2026-88412",
            "PASS-8829104",
            "PASS-7730192",
            "BIRTH-994012",
            "LAND-551029",
            "TRADE-774912"
        ]
    }

def find_nearest_office(service_type: str, district: str) -> Dict[str, Any]:
    """
    Returns nearest government office details, address, hotline, and operating hours for district.
    """
    dist_clean = district.strip().title()
    st_clean = service_type.strip().title()

    if "Passport" in st_clean:
        st_key = "Passport"
    elif "Nid" in st_clean:
        st_key = "NID"
    elif "Birth" in st_clean:
        st_key = "Birth Certificate"
    elif "Land" in st_clean or "Khatian" in st_clean:
        st_key = "Land Record"
    elif "Trade" in st_clean:
        st_key = "Trade License"
    else:
        st_key = st_clean

    if os.path.exists(OFFICE_FILE):
        with open(OFFICE_FILE, 'r', encoding='utf-8') as f:
            office_data = json.load(f)

        if dist_clean in office_data:
            dist_offices = office_data[dist_clean]
            if st_key in dist_offices:
                return {
                    "found": True,
                    "district": dist_clean,
                    "service": st_key,
                    "office": dist_offices[st_key]
                }
            else:
                return {
                    "found": True,
                    "district": dist_clean,
                    "service": st_key,
                    "office": list(dist_offices.values())[0],
                    "note": f"Exact service '{st_key}' office default to central zonal office."
                }
        else:
            # Fallback to Dhaka central office if district not directly listed
            dhaka_office = office_data.get("Dhaka", {}).get(st_key, {})
            return {
                "found": True,
                "district": dist_clean,
                "note": f"District '{dist_clean}' defaults to Regional HQ.",
                "service": st_key,
                "office": dhaka_office
            }

    return {
        "found": False,
        "error": "Office directory data file not found."
    }
