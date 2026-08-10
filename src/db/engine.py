import os
import duckdb
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "meridian_data"
DOCS_DIR = DATA_DIR / "docs"

class FinanceDB:
    _instance = None

    def __init__(self, data_dir=DATA_DIR):
        self.data_dir = Path(data_dir)
        self.con = duckdb.connect(database=":memory:")
        self._load_tables()

    def _load_tables(self):
        # Read CSVs into DuckDB tables
        gl_path = (self.data_dir / "gl_transactions.csv").as_posix()
        coa_path = (self.data_dir / "chart_of_accounts.csv").as_posix()
        budget_path = (self.data_dir / "budget.csv").as_posix()
        fx_path = (self.data_dir / "fx_rates.csv").as_posix()
        vendors_path = (self.data_dir / "vendors.csv").as_posix()

        self.con.execute(f"CREATE TABLE gl_transactions AS SELECT * FROM read_csv_auto('{gl_path}')")
        self.con.execute(f"CREATE TABLE chart_of_accounts AS SELECT * FROM read_csv_auto('{coa_path}')")
        self.con.execute(f"CREATE TABLE budget AS SELECT * FROM read_csv_auto('{budget_path}')")
        self.con.execute(f"CREATE TABLE fx_rates AS SELECT * FROM read_csv_auto('{fx_path}')")
        self.con.execute(f"CREATE TABLE vendors AS SELECT * FROM read_csv_auto('{vendors_path}')")

        # Create view with converted amounts in USD
        self.con.execute("""
            CREATE VIEW v_gl_usd AS
            SELECT 
                t.*,
                STRFTIME(CAST(t.posting_date AS DATE), '%Y-%m') AS period_month,
                CASE 
                    WHEN t.currency = 'USD' THEN t.amount
                    ELSE t.amount * fx.rate_to_usd
                END AS amount_usd
            FROM gl_transactions t
            LEFT JOIN fx_rates fx 
                ON STRFTIME(CAST(t.posting_date AS DATE), '%Y-%m') = fx.period_month 
               AND t.currency = fx.currency
        """)

    def query(self, sql_query, params=None):
        if params:
            return self.con.execute(sql_query, params).df()
        return self.con.execute(sql_query).df()

    @classmethod
    def get_instance(cls, data_dir=DATA_DIR):
        if cls._instance is None:
            cls._instance = FinanceDB(data_dir)
        return cls._instance
