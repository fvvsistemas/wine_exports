import os
import psycopg2
import pandas as pd
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    """Create and return a PostgreSQL connection."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "demo"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        port=os.getenv("DB_PORT", "5432")
    )


def get_export_data(filters=None):
    """
    Fetch export data from expor_publicacion table with optional filters.
    Returns a pandas DataFrame.
    Filters can be single values or lists for IN clauses.
    """
    query = """
        SELECT
            anio,
            mes,
            pcia_exportador,
            pais_destino,
            grupo_gral,
            tipo_grupo,
            variedad1,
            color,
            producto,
            rango_valor_fob,
            valor_fob,
            valor_fob_litros,
            litrosexp,
            cantidad_envases,
            cantidad_cajas,
            precio_por_caja,
            tipo_envio,
            tipo_envase
        FROM expor_publicacion
        WHERE 1=1
    """
    params = []

    if filters:
        if filters.get("anio"):
            values = filters["anio"]
            if isinstance(values, list):
                query += " AND anio IN %s"
                params.append(tuple(values))
            else:
                query += " AND anio = %s"
                params.append(values)

        if filters.get("mes"):
            values = filters["mes"]
            if isinstance(values, list):
                query += " AND mes IN %s"
                params.append(tuple(values))
            else:
                query += " AND mes = %s"
                params.append(values)

        if filters.get("pais_destino"):
            values = filters["pais_destino"]
            if isinstance(values, list):
                query += " AND pais_destino IN %s"
                params.append(tuple(values))
            else:
                query += " AND pais_destino = %s"
                params.append(values)

        if filters.get("pcia_exportador"):
            values = filters["pcia_exportador"]
            if isinstance(values, list):
                query += " AND pcia_exportador IN %s"
                params.append(tuple(values))
            else:
                query += " AND pcia_exportador = %s"
                params.append(values)

        if filters.get("grupo_gral"):
            values = filters["grupo_gral"]
            if isinstance(values, list):
                query += " AND grupo_gral IN %s"
                params.append(tuple(values))
            else:
                query += " AND grupo_gral = %s"
                params.append(values)

        if filters.get("tipo_grupo"):
            values = filters["tipo_grupo"]
            if isinstance(values, list):
                query += " AND tipo_grupo IN %s"
                params.append(tuple(values))
            else:
                query += " AND tipo_grupo = %s"
                params.append(values)

        if filters.get("color"):
            values = filters["color"]
            if isinstance(values, list):
                query += " AND color IN %s"
                params.append(tuple(values))
            else:
                query += " AND color = %s"
                params.append(values)

    query += " ORDER BY anio, mes LIMIT 100000"

    conn = get_db_connection()
    try:
        df = pd.read_sql_query(query, conn, params=params)
        return df
    finally:
        conn.close()


def get_unique_values(column):
    """Get unique values for a column (for filters)."""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(f"SELECT DISTINCT {column} FROM expor_publicacion WHERE {column} IS NOT NULL ORDER BY {column}")
        return [row[0] for row in cur.fetchall()]
    finally:
        conn.close()


def get_kpis(filters=None):
    """Calculate KPIs for the dashboard."""
    query = """
        SELECT
            COUNT(*) as total_records,
            SUM(litrosexp) as total_liters,
            SUM(valor_fob) as total_value,
            AVG(valor_fob / NULLIF(litrosexp, 0)) as avg_price_per_liter,
            COUNT(DISTINCT pais_destino) as countries_count,
            COUNT(DISTINCT pcia_exportador) as provinces_count,
            MIN(anio) as min_year,
            MAX(anio) as max_year
        FROM expor_publicacion
        WHERE litrosexp > 0
    """
    params = []

    if filters:
        if filters.get("anio"):
            values = filters["anio"]
            if isinstance(values, list):
                query += " AND anio IN %s"
                params.append(tuple(values))
            else:
                query += " AND anio = %s"
                params.append(values)

        if filters.get("pais_destino"):
            values = filters["pais_destino"]
            if isinstance(values, list):
                query += " AND pais_destino IN %s"
                params.append(tuple(values))
            else:
                query += " AND pais_destino = %s"
                params.append(values)

        if filters.get("grupo_gral"):
            values = filters["grupo_gral"]
            if isinstance(values, list):
                query += " AND grupo_gral IN %s"
                params.append(tuple(values))
            else:
                query += " AND grupo_gral = %s"
                params.append(values)

    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(query, params)
        row = cur.fetchone()
        return {
            "total_records": row[0],
            "total_liters": float(row[1]) if row[1] else 0,
            "total_value": float(row[2]) if row[2] else 0,
            "avg_price_per_liter": float(row[3]) if row[3] else 0,
            "countries_count": row[4],
            "provinces_count": row[5],
            "min_year": row[6],
            "max_year": row[7]
        }
    finally:
        conn.close()
