import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import openai
import json
import os
from dotenv import load_dotenv

load_dotenv()

from data import get_export_data, get_unique_values, get_kpis, get_db_connection

# Load SQL skill content once at startup
SQL_SKILL_PATH = "/root/.agents/skills/sql-queries/SKILL.md"
sql_skill_content = ""
if os.path.exists(SQL_SKILL_PATH):
    with open(SQL_SKILL_PATH, "r") as f:
        sql_skill_content = f.read()


def main():
    st.set_page_config(
        page_title="Exportaciones de Vinos",
        page_icon="🍷",
        layout="wide",
    )

    st.title("🍷 Dashboard de Exportaciones de Vinos")
    st.markdown("---")

    # Filters in sidebar for specialist use
    st.sidebar.header("Filtros Especializados")

    # Get unique values for filters
    years = get_unique_values("anio")
    countries = get_unique_values("pais_destino")
    provinces = get_unique_values("pcia_exportador")
    groups = get_unique_values("grupo_gral")
    types = get_unique_values("tipo_grupo")
    colors = get_unique_values("color")

    # Filters with multiselect
    year_filter = st.sidebar.multiselect("Año", options=sorted(years, reverse=True))
    month_filter = st.sidebar.multiselect("Mes", options=list(range(1, 13)))
    country_filter = st.sidebar.multiselect("País Destino", options=sorted(countries))
    province_filter = st.sidebar.multiselect("Provincia Exportadora", options=sorted(provinces))
    group_filter = st.sidebar.multiselect("Grupo General", options=sorted(groups))
    type_filter = st.sidebar.multiselect("Tipo de Grupo", options=sorted(types))
    color_filter = st.sidebar.multiselect("Color", options=sorted(colors))

    # Build filters dict
    filters = {}
    if year_filter:
        filters["anio"] = year_filter
    if month_filter:
        filters["mes"] = month_filter
    if country_filter:
        filters["pais_destino"] = country_filter
    if province_filter:
        filters["pcia_exportador"] = province_filter
    if group_filter:
        filters["grupo_gral"] = group_filter
    if type_filter:
        filters["tipo_grupo"] = type_filter
    if color_filter:
        filters["color"] = color_filter

    # Load data
    df = get_export_data(filters)

    if df.empty:
        st.warning("No hay datos que coincidan con los filtros seleccionados.")
        st.stop()

    # KPIs for specialists
    kpis = get_kpis(filters)

    st.subheader("KPIs Principales")
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total Litros", f"{kpis['total_liters']:,.0f}")
    with col2:
        st.metric("Valor FOB Total (USD)", f"${kpis['total_value']:,.0f}")
    with col3:
        st.metric("Precio Promedio/Litro", f"${kpis['avg_price_per_liter']:.2f}")
    with col4:
        st.metric("Países Destino", f"{kpis['countries_count']}")
    with col5:
        st.metric("Provincias Exportadoras", f"{kpis['provinces_count']}")

    st.markdown("---")

    # Create tabs with new data structure
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Evolución Temporal",
        "🥧 Por Tipo y Color",
        "📋 Datos Detallados",
        "🌍 Por País y Provincia",
        "🤖 Consulta IA"
    ])

    with tab1:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Evolución de Valor FOB por Año")
            df_year = df.groupby("anio")["valor_fob"].sum().reset_index()
            fig_line = px.line(
                df_year,
                x="anio",
                y="valor_fob",
                title="Valor FOB Total por Año",
                markers=True,
                color_discrete_sequence=["#722F37"]
            )
            fig_line.update_layout(xaxis_title="Año", yaxis_title="Valor FOB (USD)")
            fig_line.update_xaxes(type="category")
            st.plotly_chart(fig_line, use_container_width=True)

        with col2:
            st.subheader("Evolución de Litros por Año")
            df_liters = df.groupby("anio")["litrosexp"].sum().reset_index()
            fig_liters = px.bar(
                df_liters,
                x="anio",
                y="litrosexp",
                title="Volumen Total por Año",
                color="litrosexp",
                color_continuous_scale="Reds"
            )
            fig_liters.update_layout(xaxis_title="Año", yaxis_title="Litros")
            fig_liters.update_xaxes(type="category")
            st.plotly_chart(fig_liters, use_container_width=True)

    with tab2:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Distribución por Grupo General")
            df_group = df.groupby("grupo_gral")["valor_fob"].sum().reset_index()
            fig_pie1 = px.pie(
                df_group,
                values="valor_fob",
                names="grupo_gral",
                title="Valor FOB por Grupo",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            st.plotly_chart(fig_pie1, use_container_width=True)

        with col2:
            st.subheader("Distribución por Color")
            df_color = df.groupby("color")["valor_fob"].sum().reset_index()
            fig_pie2 = px.pie(
                df_color,
                values="valor_fob",
                names="color",
                title="Valor FOB por Color",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig_pie2, use_container_width=True)

    with tab3:
        st.subheader("Datos Detallados de Exportaciones")

        # Show relevant columns for specialists
        display_cols = ["anio", "mes", "pais_destino", "pcia_exportador",
                       "grupo_gral", "tipo_grupo", "color", "litrosexp", "valor_fob"]
        st.dataframe(
            df[display_cols].head(1000),
            use_container_width=True
        )
        st.caption(f"Mostrando 1000 de {len(df):,} registros totales")

    with tab4:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Valor FOB por País Destino")
            df_country = df.groupby("pais_destino")["valor_fob"].sum().reset_index()
            df_country = df_country.sort_values("valor_fob", ascending=False).head(20)
            fig_bar = px.bar(
                df_country,
                x="pais_destino",
                y="valor_fob",
                title="Top 20 Países por Valor FOB",
                color="valor_fob",
                color_continuous_scale="Reds"
            )
            fig_bar.update_layout(xaxis_title="País", yaxis_title="Valor FOB (USD)")
            st.plotly_chart(fig_bar, use_container_width=True)

        with col2:
            st.subheader("Valor FOB por Provincia Exportadora")
            df_prov = df.groupby("pcia_exportador")["valor_fob"].sum().reset_index()
            df_prov = df_prov.sort_values("valor_fob", ascending=False)
            fig_prov = px.bar(
                df_prov,
                x="pcia_exportador",
                y="valor_fob",
                title="Exportaciones por Provincia",
                color="valor_fob",
                color_continuous_scale="Blues"
            )
            fig_prov.update_layout(xaxis_title="Provincia", yaxis_title="Valor FOB (USD)")
            st.plotly_chart(fig_prov, use_container_width=True)

    with tab5:
        st.subheader("🤖 Consultas IA")

        if not os.getenv("OPENAI_API_KEY"):
            st.warning("⚠️ Configurá OPENAI_API_KEY en el archivo .env")
            st.stop()

        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Display previous messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

                # Show SQL query if available (for assistant messages)
                if message["role"] == "assistant" and "sql_query" in message and message["sql_query"] is not None:
                    st.code(message["sql_query"], language="sql")

                if "figure" in message and message["figure"] is not None:
                    st.plotly_chart(message["figure"], use_container_width=True)
                if "table" in message and message["table"] is not None:
                    st.dataframe(message["table"], use_container_width=True)

        if prompt := st.chat_input("Consultá los datos en lenguaje natural..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                try:
                    client = openai.OpenAI(
                        api_key=os.getenv("OPENAI_API_KEY"),
                        base_url=os.getenv("OPENAI_BASE_URL", "https://api.mistral.ai/v1")
                    )

                    # Get sample data for context
                    sample_df = df.head(50) if len(df) > 50 else df

                    # Build active filters string
                    active_filters = []
                    if year_filter:
                        active_filters.append(f"años: {year_filter}")
                    if month_filter:
                        active_filters.append(f"meses: {month_filter}")
                    if country_filter:
                        active_filters.append(f"países: {country_filter}")
                    if province_filter:
                        active_filters.append(f"provincias: {province_filter}")
                    if group_filter:
                        active_filters.append(f"grupos: {group_filter}")
                    if type_filter:
                        active_filters.append(f"tipos: {type_filter}")
                    if color_filter:
                        active_filters.append(f"colores: {color_filter}")

                    filters_str = ", ".join(active_filters) if active_filters else "ninguno (se muestran todos los datos)"

                    # Calculate REAL KPIs from filtered data
                    real_kpis = {
                        "total_records": len(df),
                        "total_liters": float(df["litrosexp"].sum()),
                        "total_value_usd": float(df["valor_fob"].sum()),
                        "avg_price_per_liter": float(df["valor_fob"].sum() / df["litrosexp"].sum()) if df["litrosexp"].sum() > 0 else 0,
                        "countries_count": df["pais_destino"].nunique(),
                        "provinces_count": df["pcia_exportador"].nunique(),
                    }

                    # Build system prompt as regular string to avoid brace issues
                    system_prompt = (
                        "Sos un analista experto en exportaciones de vinos argentinos.\n"
                        "Tu trabajo es ayudar a especialistas a determinar los mejores mercados para exportar.\n\n"
                        "BASE DE DATOS: PostgreSQL 16\n"
                        "Tabla: expor_publicacion\n"
                        "Columnas: anio, mes, pcia_exportador, pais_destino, grupo_gral, tipo_grupo, "
                        "variedad1, color, producto, rango_valor_fob, valor_fob, valor_fob_litros, "
                        "litrosexp, cantidad_envases, cantidad_cajas, precio_por_caja, tipo_envio, tipo_envase.\n\n"
                        f"FILTROS ACTIVOS EN LA UI: {filters_str}\n"
                        f"KPIs REALES CALCULADOS (usá estos valores, NUNCA inventes): {json.dumps(real_kpis, indent=2)}\n\n"
                        "Cuando generes SQL, incluí los filtros activos en el WHERE.\n"
                        "NUNCA inventes números, usá los KPIs reales de arriba.\n\n"
                        "DATOS DE MUESTRA (primeros 50 registros de los datos filtrados):\n"
                        + sample_df.to_json(orient="records") + "\n\n"
                        "--- REFERENCIA SQL PARA POSTGRESQL ---\n"
                        + sql_skill_content + "\n"
                        "--- FIN REFERENCIA SQL ---\n\n"
                        "REGLAS CRITICAS (SEGUÍ EXACTAMENTE):\n"
                        "1. Respondé SOLO con un JSON válido (SIN bloques de código markdown, SIN comillas triples).\n"
                        "2. Estructura OBLIGATORIA (usá comillas dobles):\n"
                        '{"response": "texto explicativo", "sql_query": "SELECT completo que usaste", "table": null, "chart": null}\n'
                        "3. NUNCA dejes \"sql_query\" como null si generaste datos. SIEMPRE incluí el SQL exacto.\n"
                        "4. Si generás una tabla: \"table\" debe ser: {\"data\": [lista de dicts]}\n"
                        "5. Si generás un gráfico: \"chart\" debe ser el resultado de fig.to_dict() (dict con 'data' y 'layout').\n"
                        "6. NO uses 'type': 'line' → usá 'type': 'scatter' con 'mode': 'lines'.\n"
                        "7. Forzá eje X categórico si son años: fig.update_xaxes(type='category').\n"
                        "8. Usá SQL válido para PostgreSQL 16.\n"
                        "9. IMPORTANTE: Usá los FILTROS ACTIVOS en tu SQL y los KPIs REALES.\n\n"
                        "EJEMPLO de respuesta JSON VÁLIDA:\n"
                        '{"response": "Estados Unidos es el mercado principal con $X", '
                        '"sql_query": "SELECT pais_destino, SUM(valor_fob) as total FROM expor_publicacion WHERE anio=2023 GROUP BY pais_destino ORDER BY total DESC LIMIT 5;", '
                        '"table": null, "chart": null}\n\n'
                        "Recordá: Sos un asistente para especialistas en exportaciones."
                    )

                    response = client.chat.completions.create(
                        model="mistral-medium",
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": prompt}
                        ],
                        response_format={"type": "json_object"}
                    )

                    result = json.loads(response.choices[0].message.content)
                    st.markdown(result.get("response", "Consulta procesada"))

                    # Process chart and table first
                    fig = None
                    table_data = None
                    executed_sql = None

                    # If LLM provided SQL, execute it against PostgreSQL
                    if "sql_query" in result and result["sql_query"] is not None:
                        sql = result["sql_query"]
                        executed_sql = sql
                        try:
                            conn = get_db_connection()
                            # Execute the SQL query
                            df_result = pd.read_sql_query(sql, conn)
                            conn.close()

                            if not df_result.empty:
                                # Check if result looks like chart data (has numeric columns)
                                numeric_cols = df_result.select_dtypes(include=['number']).columns.tolist()
                                if len(numeric_cols) >= 1:
                                    # Try to create a chart automatically
                                    if len(df_result.columns) >= 2:
                                        x_col = df_result.columns[0]
                                        y_col = numeric_cols[0]
                                        fig = px.bar(
                                            df_result,
                                            x=x_col,
                                            y=y_col,
                                            title="Resultado de la consulta SQL"
                                        )
                                        fig.update_xaxes(type="category")

                                # Always show as table too
                                table_data = df_result
                        except Exception as e:
                            st.error(f"Error ejecutando SQL: {str(e)}")
                            # Fallback: use LLM's chart/table if SQL fails
                            if "chart" in result and result["chart"] is not None:
                                import plotly.io as pio
                                chart_data = result["chart"]
                                try:
                                    if isinstance(chart_data, str):
                                        fig = pio.from_json(chart_data)
                                    elif isinstance(chart_data, dict):
                                        if "data" in chart_data:
                                            fig = go.Figure(chart_data)
                                        else:
                                            if chart_data.get("type") == "line":
                                                chart_data["type"] = "scatter"
                                                chart_data["mode"] = "lines"
                                            fig = go.Figure(data=[chart_data])
                                except:
                                    fig = None

                            if "table" in result and result["table"] is not None:
                                table_dict = result["table"]
                                if "data" in table_dict and table_dict["data"]:
                                    table_data = pd.DataFrame(table_dict["data"])

                    # Fallback: if no SQL, use LLM's chart/table
                    else:
                        if "chart" in result and result["chart"] is not None:
                            import plotly.io as pio
                            chart_data = result["chart"]
                            try:
                                if isinstance(chart_data, str):
                                    fig = pio.from_json(chart_data)
                                elif isinstance(chart_data, dict):
                                    if "data" in chart_data:
                                        fig = go.Figure(chart_data)
                                    else:
                                        if chart_data.get("type") == "line":
                                            chart_data["type"] = "scatter"
                                            chart_data["mode"] = "lines"
                                        fig = go.Figure(data=[chart_data])
                                    if fig:
                                        for trace in fig.data:
                                            if trace.x is not None and all(isinstance(v, (int, float)) and 2000 < v < 2050 for v in trace.x):
                                                fig.update_xaxes(type="category")
                                                break
                            except Exception as e:
                                st.error(f"Error al procesar gráfico: {str(e)}")
                                fig = None

                        if "table" in result and result["table"] is not None:
                            table_dict = result["table"]
                            if "data" in table_dict and table_dict["data"]:
                                table_data = pd.DataFrame(table_dict["data"])

                    # Display in two columns: result (left) and SQL query (right)
                    col_result, col_sql = st.columns([3, 2])

                    with col_result:
                        if fig:
                            st.plotly_chart(fig, use_container_width=True)
                        if table_data is not None:
                            st.dataframe(table_data, use_container_width=True)
                        if fig is None and table_data is None:
                            st.info("No se generó gráfico ni tabla")

                    with col_sql:
                        if executed_sql is not None:
                            st.subheader("SQL Ejecutado")
                            st.code(executed_sql, language="sql")
                        elif "sql_query" in result and result["sql_query"] is not None:
                            st.subheader("SQL Query (no ejecutado)")
                            st.code(result["sql_query"], language="sql")
                        else:
                            st.info("No se generó SQL query")

                    # Save message with sql_query
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result.get("response", ""),
                        "sql_query": executed_sql or result.get("sql_query"),
                        "figure": fig,
                        "table": table_data
                    })

                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"Error procesando consulta: {str(e)}"
                    })


if __name__ == "__main__":
    main()
