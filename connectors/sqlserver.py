import urllib
from sqlalchemy import create_engine, text


def _build_conn_string(cfg):
    user = urllib.parse.quote_plus(cfg.get('username', ''))
    password = urllib.parse.quote_plus(cfg.get('password', ''))
    host = cfg.get('host')
    port = cfg.get('port', '1433')
    database = cfg.get('database', '')
    driver = 'ODBC+Driver+17+for+SQL+Server'
    if database:
        return f"mssql+pyodbc://{user}:{password}@{host}:{port}/{database}?driver={driver}"
    else:
        return f"mssql+pyodbc://{user}:{password}@{host}:{port}/?driver={driver}"


def assess_sql_server(cfg):
    """Connect to SQL Server and collect metadata: databases, schemas, tables, row counts."""
    conn_str = _build_conn_string(cfg)
    engine = create_engine(conn_str)
    out = {'databases': []}

    with engine.connect() as conn:
        # list databases
        try:
            rows = conn.execute(text("SELECT name FROM sys.databases"))
            dbs = [r[0] for r in rows]
        except Exception:
            dbs = []

        for db in dbs:
            db_info = {'name': db, 'schemas': []}
            # switch context
            try:
                rows = conn.execute(text(f"SELECT schema_name FROM [{db}].INFORMATION_SCHEMA.SCHEMATA"))
                schemas = [r[0] for r in rows]
            except Exception:
                schemas = []

            for s in schemas:
                try:
                    rows = conn.execute(text(f"SELECT TABLE_NAME FROM [{db}].INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = :schema"), {'schema': s})
                    tables = [r[0] for r in rows]
                except Exception:
                    tables = []

                tables_info = []
                for t in tables:
                    # attempt to get row count (may be slow for large tables)
                    rowcount = None
                    try:
                        rc = conn.execute(text(f"SELECT COUNT(1) FROM [{db}].[{s}].[{t}]")).scalar()
                        rowcount = int(rc)
                    except Exception:
                        rowcount = None
                    tables_info.append({'table': t, 'rows': rowcount})

                db_info['schemas'].append({'schema': s, 'tables': tables_info})

            out['databases'].append(db_info)

    return out
