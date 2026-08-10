import re
from pathlib import Path
from src.db.engine import FinanceDB, DOCS_DIR

TIER1_CITIES = {"new york", "san francisco", "chicago", "boston", "london", "amsterdam", "toronto", "zurich"}

def read_internal_document(document_name: str) -> dict:
    """Reads internal company policy documents, contracts, or board memos.

    Args:
        document_name (str): Document filename or search term (e.g. 'travel_expense_policy.md', 'board_memo_2024_q2.md', 'contract_kestrel.md', 'contract_northgate_advisory.md', 'policy', 'board memo', 'headcount').

    Returns:
        dict: Document content or list of matching documents.
    """
    doc_clean = document_name.lower().strip()
    
    available_files = list(DOCS_DIR.glob("*.md"))
    matched_file = None
    
    for f in available_files:
        if doc_clean in f.name.lower() or f.stem.lower() in doc_clean:
            matched_file = f
            break
            
    if not matched_file:
        if "travel" in doc_clean or "expense" in doc_clean or "policy" in doc_clean:
            matched_file = DOCS_DIR / "travel_expense_policy.md"
        elif "board" in doc_clean or "memo" in doc_clean or "headcount" in doc_clean or "fte" in doc_clean:
            matched_file = DOCS_DIR / "board_memo_2024_q2.md"
        elif "kestrel" in doc_clean or "rebate" in doc_clean:
            matched_file = DOCS_DIR / "contract_kestrel.md"
        elif "northgate" in doc_clean or "advisory" in doc_clean:
            matched_file = DOCS_DIR / "contract_northgate_advisory.md"

    if matched_file and matched_file.exists():
        content = matched_file.read_text(encoding="utf-8")
        return {
            "document_name": matched_file.name,
            "path": str(matched_file),
            "content": content
        }
        
    return {
        "error": f"Document matching '{document_name}' not found.",
        "available_documents": [f.name for f in available_files]
    }

def audit_te_policy_breaches() -> dict:
    """Audits the ledger for transactions that breach Meridian's Travel & Entertainment policy rules.

    Rules checked:
    1. Nightly lodging rates exceeding caps (USD 275 in Tier 1 cities, USD 190 elsewhere).
    2. Client entertainment expenses exceeding USD 500 without prior approval.
    3. Any single T&E expense >= USD 1,000 without pre-approval reference.
    4. Business class airfare bookings.

    Returns:
        dict: Categorized audit findings of policy breaches.
    """
    db = FinanceDB.get_instance()
    
    # 1. Lodging Cap Breaches
    sql_lodging = """
        SELECT txn_id, posting_date, entity, amount_usd, memo, approval_ref
        FROM v_gl_usd
        WHERE account_code = 6220
    """
    df_lodging = db.query(sql_lodging)
    
    lodging_breaches = []
    for _, row in df_lodging.iterrows():
        memo = str(row["memo"])
        m = re.search(r'hotel\s*-\s*(\d+)\s*nights?,\s*(.*)', memo, re.IGNORECASE)
        if m:
            nights = int(m.group(1))
            city = m.group(2).strip()
            nightly_rate = round(row["amount_usd"] / nights, 2)
            cap = 275.0 if city.lower() in TIER1_CITIES else 190.0
            if nightly_rate > cap:
                lodging_breaches.append({
                    "txn_id": row["txn_id"],
                    "posting_date": str(row["posting_date"])[:10],
                    "city": city,
                    "nights": nights,
                    "total_usd": row["amount_usd"],
                    "nightly_rate_usd": nightly_rate,
                    "max_allowed_rate_usd": cap,
                    "excess_per_night_usd": round(nightly_rate - cap, 2),
                    "memo": memo
                })

    # 2. Client Entertainment > $500 without approval_ref
    sql_ent = """
        SELECT txn_id, posting_date, entity, amount_usd, memo, approval_ref
        FROM v_gl_usd
        WHERE account_code = 6230
          AND amount_usd > 500
          AND (approval_ref IS NULL OR approval_ref = '')
          AND LOWER(memo) LIKE '%client%'
    """
    df_ent = db.query(sql_ent)
    
    # 3. T&E single expense >= $1,000 without approval_ref
    sql_1k = """
        SELECT txn_id, posting_date, entity, account_code, amount_usd, memo
        FROM v_gl_usd
        WHERE account_code IN (6210, 6220, 6230, 6240)
          AND amount_usd >= 1000
          AND (approval_ref IS NULL OR approval_ref = '')
    """
    df_1k = db.query(sql_1k)
    
    # 4. Business class airfare
    sql_biz = """
        SELECT txn_id, posting_date, entity, amount_usd, memo, approval_ref
        FROM v_gl_usd
        WHERE account_code = 6210
          AND LOWER(memo) LIKE '%business%'
    """
    df_biz = db.query(sql_biz)

    return {
        "summary": {
            "lodging_rate_breaches_count": len(lodging_breaches),
            "client_entertainment_unapproved_count": len(df_ent),
            "te_expenses_over_1k_unapproved_count": len(df_1k),
            "business_class_airfare_count": len(df_biz)
        },
        "lodging_rate_breaches": lodging_breaches,
        "client_entertainment_unapproved_sample": df_ent.head(10).to_dict(orient="records"),
        "te_expenses_over_1k_unapproved_sample": df_1k.head(10).to_dict(orient="records"),
        "business_class_airfare_sample": df_biz.head(10).to_dict(orient="records")
    }
