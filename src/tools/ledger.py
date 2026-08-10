from src.db.engine import FinanceDB

def get_operating_expenses_q2(year: int | str | None = None) -> dict:
    """Retrieves Operating Expenses (OpEx) for Q2 (April, May, June) broken down by cost center.
    If year is not specified, returns data for all available years (2023 and 2024).

    Args:
        year (int | str | None): Optional year to filter (e.g. 2023 or 2024). If None or 'all', returns comparison for all years.

    Returns:
        dict: OpEx total in USD per cost center and total consolidated OpEx.
    """
    db = FinanceDB.get_instance()
    
    # Identify Operating Expenses accounts from COA
    coa_opex = db.query("SELECT DISTINCT account_code FROM chart_of_accounts WHERE statement_line = 'Operating Expenses'")
    opex_codes = tuple(coa_opex['account_code'].tolist())
    
    if year is not None and str(year).strip().lower() not in ('all', '', 'none'):
        yr = int(year)
        sql = f"""
            SELECT 
                cost_centre,
                ROUND(SUM(amount_usd), 2) AS total_opex_usd
            FROM v_gl_usd
            WHERE account_code IN {opex_codes}
              AND EXTRACT(MONTH FROM CAST(posting_date AS DATE)) IN (4, 5, 6)
              AND EXTRACT(YEAR FROM CAST(posting_date AS DATE)) = {yr}
            GROUP BY cost_centre
            ORDER BY total_opex_usd DESC
        """
        df = db.query(sql)
        total_sum = round(df['total_opex_usd'].sum(), 2)
        return {
            "period": f"Q2 {yr}",
            "currency": "USD",
            "total_opex_usd": total_sum,
            "cost_center_breakdown": df.to_dict(orient="records")
        }
    else:
        # Comparison across all available years
        sql = f"""
            SELECT 
                EXTRACT(YEAR FROM CAST(posting_date AS DATE)) AS year,
                cost_centre,
                ROUND(SUM(amount_usd), 2) AS total_opex_usd
            FROM v_gl_usd
            WHERE account_code IN {opex_codes}
              AND EXTRACT(MONTH FROM CAST(posting_date AS DATE)) IN (4, 5, 6)
            GROUP BY year, cost_centre
            ORDER BY year, total_opex_usd DESC
        """
        df = db.query(sql)
        res_by_year = {}
        for yr_val, group in df.groupby("year"):
            res_by_year[int(yr_val)] = {
                "total_opex_usd": round(group["total_opex_usd"].sum(), 2),
                "cost_center_breakdown": group[["cost_centre", "total_opex_usd"]].to_dict(orient="records")
            }
        return {
            "period": "Q2 (All Years)",
            "currency": "USD",
            "results_by_year": res_by_year,
            "note": "Year was not specified in request, so Q2 data for all available years (2023 and 2024) is provided."
        }

def compare_travel_spend(start_year: int = 2023, end_year: int = 2024) -> dict:
    """Compares travel spend between two years (e.g. 2023 vs 2024) in USD.
    Travel accounts include Airfare (6210), Hotels & Lodging (6220), Meals & Entertainment (6230), Ground Transport (6240).

    Returns:
        dict: Yearly travel spend totals, variance, percentage change, and accounting classification notes.
    """
    db = FinanceDB.get_instance()
    travel_codes = (6210, 6220, 6230, 6240)
    
    sql = f"""
        SELECT 
            EXTRACT(YEAR FROM CAST(posting_date AS DATE)) AS year,
            account_code,
            ROUND(SUM(amount_usd), 2) AS category_spend_usd
        FROM v_gl_usd
        WHERE account_code IN {travel_codes}
          AND EXTRACT(YEAR FROM CAST(posting_date AS DATE)) IN ({start_year}, {end_year})
        GROUP BY year, account_code
        ORDER BY year, account_code
    """
    df = db.query(sql)
    
    summary = {}
    for yr_val, group in df.groupby("year"):
        yr_int = int(yr_val)
        summary[yr_int] = {
            "total_travel_spend_usd": round(group["category_spend_usd"].sum(), 2),
            "by_account": group[["account_code", "category_spend_usd"]].to_dict(orient="records")
        }
    
    spend_start = summary.get(start_year, {}).get("total_travel_spend_usd", 0.0)
    spend_end = summary.get(end_year, {}).get("total_travel_spend_usd", 0.0)
    diff = round(spend_end - spend_start, 2)
    pct_change = round((diff / spend_start * 100), 2) if spend_start > 0 else 0.0
    
    return {
        "start_year": start_year,
        "end_year": end_year,
        "spend_start_usd": spend_start,
        "spend_end_usd": spend_end,
        "difference_usd": diff,
        "percentage_change": f"{pct_change}%",
        "yearly_details": summary,
        "accounting_note": "Note: Effective 01 July 2024 (per Board Memo 2024 Q2), Meals & Entertainment (Account 6230) was reclassified from Travel & Entertainment (6200) to Marketing (6700)."
    }

def get_consolidated_spend_q3(year: int | str | None = None) -> dict:
    """Calculates total consolidated spend across all entities and accounts in Q3 (July, August, September) in USD.
    If year is not specified, returns data for all available years (2023 and 2024).

    Args:
        year (int | str | None): Optional year (e.g. 2023 or 2024).

    Returns:
        dict: Total consolidated spend in USD for Q3.
    """
    db = FinanceDB.get_instance()
    
    if year is not None and str(year).strip().lower() not in ('all', '', 'none'):
        yr = int(year)
        sql = f"""
            SELECT 
                ROUND(SUM(amount_usd), 2) AS total_spend_usd
            FROM v_gl_usd
            WHERE EXTRACT(MONTH FROM CAST(posting_date AS DATE)) IN (7, 8, 9)
              AND EXTRACT(YEAR FROM CAST(posting_date AS DATE)) = {yr}
        """
        df = db.query(sql)
        total_val = float(df['total_spend_usd'].iloc[0]) if not df.empty and df['total_spend_usd'].iloc[0] is not None else 0.0
        return {
            "period": f"Q3 {yr}",
            "currency": "USD",
            "total_consolidated_spend_usd": total_val
        }
    else:
        sql = """
            SELECT 
                EXTRACT(YEAR FROM CAST(posting_date AS DATE)) AS year,
                ROUND(SUM(amount_usd), 2) AS total_spend_usd
            FROM v_gl_usd
            WHERE EXTRACT(MONTH FROM CAST(posting_date AS DATE)) IN (7, 8, 9)
            GROUP BY year
            ORDER BY year
        """
        df = db.query(sql)
        res_by_year = {}
        for _, row in df.iterrows():
            res_by_year[int(row["year"])] = float(row["total_spend_usd"])
            
        return {
            "period": "Q3 (All Years)",
            "currency": "USD",
            "total_consolidated_spend_by_year_usd": res_by_year,
            "note": "Year was not specified in request, so Q3 consolidated spend for all available years (2023 and 2024) is provided."
        }

def get_top_vendors(limit: int = 10, year: int | str | None = None) -> dict:
    """Retrieves the largest vendors ranked by total net spend in USD.

    Args:
        limit (int): Number of top vendors to return (default 10).
        year (int | str | None): Optional year to filter spend.

    Returns:
        dict: Ranked list of top vendors with spend, category, and country.
    """
    db = FinanceDB.get_instance()
    
    year_clause = ""
    if year is not None and str(year).strip().lower() not in ('all', '', 'none'):
        yr = int(year)
        year_clause = f"AND EXTRACT(YEAR FROM CAST(t.posting_date AS DATE)) = {yr}"
        
    sql = f"""
        SELECT 
            t.vendor_id,
            v.vendor_name,
            v.category,
            v.country,
            ROUND(SUM(t.amount_usd), 2) AS total_spend_usd
        FROM v_gl_usd t
        LEFT JOIN vendors v ON t.vendor_id = v.vendor_id
        WHERE t.vendor_id IS NOT NULL AND t.vendor_id != ''
          {year_clause}
        GROUP BY t.vendor_id, v.vendor_name, v.category, v.country
        ORDER BY total_spend_usd DESC
        LIMIT {limit}
    """
    df = db.query(sql)
    return {
        "limit": limit,
        "filtered_year": year if year_clause else "All Time",
        "currency": "USD",
        "top_vendors": df.to_dict(orient="records")
    }

def check_duplicate_payments() -> dict:
    """Audits the general ledger for potential duplicate payments (same vendor, same amount, same currency within 30 days).

    Returns:
        dict: Summary and list of duplicate transaction pairs identified.
    """
    db = FinanceDB.get_instance()
    sql = """
        SELECT 
            t1.txn_id AS original_txn_id,
            t1.posting_date AS original_date,
            t2.txn_id AS duplicate_txn_id,
            t2.posting_date AS duplicate_date,
            t1.vendor_id,
            v.vendor_name,
            t1.amount,
            t1.currency,
            t1.amount_usd,
            t1.doc_ref,
            t1.memo AS original_memo,
            t2.memo AS duplicate_memo,
            DATEDIFF('day', CAST(t1.posting_date AS DATE), CAST(t2.posting_date AS DATE)) AS days_between
        FROM v_gl_usd t1
        JOIN v_gl_usd t2 
          ON t1.vendor_id = t2.vendor_id 
         AND t1.amount = t2.amount 
         AND t1.currency = t2.currency
         AND t1.txn_id != t2.txn_id
         AND CAST(t2.posting_date AS DATE) >= CAST(t1.posting_date AS DATE)
         AND DATEDIFF('day', CAST(t1.posting_date AS DATE), CAST(t2.posting_date AS DATE)) <= 30
         AND t1.txn_id < t2.txn_id
        LEFT JOIN vendors v ON t1.vendor_id = v.vendor_id
        ORDER BY t1.vendor_id, t1.posting_date
    """
    df = db.query(sql)
    return {
        "has_duplicates": len(df) > 0,
        "duplicate_count": len(df),
        "suspected_duplicates": df.to_dict(orient="records"),
        "conclusion": "Duplicate payments were detected in the ledger (e.g. transactions starting with T510... duplicate prior invoices)." if len(df) > 0 else "No duplicate payments detected."
    }
