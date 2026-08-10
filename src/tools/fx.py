from src.db.engine import FinanceDB

def convert_currency(amount: float, from_currency: str, period_month: str) -> dict:
    """Converts a monetary amount from a given currency (USD, CAD, EUR) to USD using the FX rate for the specified month.

    Args:
        amount (float): Transaction amount.
        from_currency (str): Source currency code ('USD', 'CAD', 'EUR').
        period_month (str): Year and month in format 'YYYY-MM' (e.g. '2024-03').

    Returns:
        dict: Converted amount in USD, FX rate used, and status.
    """
    db = FinanceDB.get_instance()
    curr_clean = from_currency.upper().strip()
    
    if curr_clean == "USD":
        return {
            "original_amount": amount,
            "from_currency": "USD",
            "period_month": period_month,
            "rate_to_usd": 1.0,
            "converted_amount_usd": round(amount, 2)
        }
        
    sql = f"""
        SELECT rate_to_usd 
        FROM fx_rates 
        WHERE period_month = '{period_month}' AND currency = '{curr_clean}'
    """
    df = db.query(sql)
    if df.empty:
        return {
            "error": f"No FX rate found for currency '{curr_clean}' in month '{period_month}'."
        }
        
    rate = float(df['rate_to_usd'].iloc[0])
    converted = round(amount * rate, 2)
    return {
        "original_amount": amount,
        "from_currency": curr_clean,
        "period_month": period_month,
        "rate_to_usd": rate,
        "converted_amount_usd": converted
    }
