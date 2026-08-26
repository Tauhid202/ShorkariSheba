import os
import json
import re
from typing import List, Dict, Any

RAW_DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw_documents")
CHUNKS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "processed_chunks.json")

def parse_markdown_to_chunks(file_path: str, service_type: str) -> List[Dict[str, Any]]:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by section headers (## or ###)
    sections = re.split(r'\n(?=##?\s+)', content)
    chunks = []

    doc_title = os.path.basename(file_path).replace('.md', '').replace('_', ' ').title()

    for idx, sec in enumerate(sections):
        sec_text = sec.strip()
        if not sec_text:
            continue
        
        # Extract title from section header if present
        header_match = re.match(r'^(##?\s+)(.+)', sec_text)
        section_title = header_match.group(2).strip() if header_match else f"Section {idx+1}"

        chunks.append({
            "chunk_id": f"{service_type.lower()}_sec_{idx+1}",
            "service_type": service_type,
            "doc_title": doc_title,
            "section_title": section_title,
            "text": sec_text,
            "source_file": os.path.basename(file_path)
        })

    return chunks

def build_knowledge_chunks() -> List[Dict[str, Any]]:
    file_map = {
        "nid_correction.md": "NID",
        "passport_service.md": "Passport",
        "birth_certificate.md": "Birth Certificate",
        "land_record.md": "Land Record",
        "trade_license.md": "Trade License"
    }

    all_chunks = []
    for filename, service_type in file_map.items():
        file_path = os.path.join(RAW_DOCS_DIR, filename)
        if os.path.exists(file_path):
            chunks = parse_markdown_to_chunks(file_path, service_type)
            all_chunks.extend(chunks)

    # Save processed chunks to disk
    os.makedirs(os.path.dirname(CHUNKS_FILE), exist_ok=True)
    with open(CHUNKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(all_chunks, f, indent=2, ensure_ascii=False)

    print(f"Successfully processed {len(all_chunks)} chunks across 5 Bangladeshi government services.")
    return all_chunks

if __name__ == "__main__":
    build_knowledge_chunks()
