# Changelog — Wine Exports Dashboard

Documentación de todas las etapas del proyecto siguiendo metodología **Gentleman Programming (SDD)**.

---

## Etapa 1: Inicio del Proyecto

**Fecha**: 2026-04-22

### Proposal
Creado `proposal.md` — Dashboard inicial de exportaciones de vinos con Streamlit.

### Especificaciones
- Visualización de datos de exportaciones por año, país y tipo de vino
- Métricas: total litros, valor USD, precio promedio
- Gráficos: torta por tipo, líneas por año, barras por país
- Tabla detallada con pivot table

### Diseño
- `app.py` como entry point único
- Módulo `data/` para datos (EXPORTS_DATA)
- Filtros por año y país en sidebar/header

### Tasks
- [x] Configuración inicial de Streamlit
- [x] Carga y visualización de datos
- [x] Métricas principales
- [x] Gráficos interactivos con Plotly

**Estado**: ✅ Completado

---

## Etapa 2: Dark Mode + Logo INV

**Fecha**: 2026-04-23

### Proposal
Mejoras de UI: modo oscuro y logo oficial del INV (Instituto Nacional de Vitivinicultura).

### Especificaciones
- `specs/dark-mode.md`: Configuración de tema oscuro
- `specs/inv-logo.md`: Integración de logo oficial

### Diseño
- **Decisión**: Usar `.streamlit/config.toml` en lugar de CSS custom
- **Rationale**: Forma limpia y nativa de Streamlit

### Tasks
- [x] Crear `.streamlit/config.toml` con `base="dark"`
- [x] Descargar logo INV (fuente: argentina.gob.ar)
- [x] Guardar en `assets/inv_logo.png`
- [x] Integrar logo en header con `st.columns()`

**Archivos modificados**:
- `.streamlit/config.toml` (nuevo)
- `assets/inv_logo.png` (nuevo)
- `app.py` (header con logo)

**Estado**: ✅ Completado

---

## Etapa 3: Tab de Consultas IA con Mistral AI

**Fecha**: 2026-04-29

### Proposal
Agregar capacidad de consultas en lenguaje natural usando LLM (Mistral AI).

### Especificaciones
- `specs/ia-chat-tab.md`: Tab con interfaz tipo chat
- Capacidad de generar tablas y gráficos desde NL

### Diseño
- **Modelo**: `mistral-medium`
- **Integración**: Compatible con API de OpenAI (`base_url="https://api.mistral.ai/v1"`)
- **Credenciales**: Almacenadas en `.env` (no commitear)
- **Respuesta**: JSON con claves `response`, `table`, `chart`

### Tasks
- [x] Crear `.env` con `OPENAI_API_KEY` y `OPENAI_BASE_URL`
- [x] Actualizar `requirements.txt` (openai, python-dotenv)
- [x] Crear `.gitignore` para excluir `.env`
- [x] Implementar tab "🤖 Consultas IA" con `st.chat_message()`
- [x] Cliente OpenAI configurado para Mistral
- [x] Manejo de respuestas: texto, tablas (DataFrames), gráficos (Plotly)
- [x] Fix: `from_json_plotly` acepta string y dict

**Archivos modificados**:
- `app.py` (tab5 con chat interface)
- `.env` (nuevo, no commited)
- `.gitignore` (nuevo)
- `requirements.txt` (actualizado)

**Estado**: ✅ Completado

---

## Etapa 4: Integración Skill sql-queries

**Fecha**: 2026-05-04

### Proposal
Inyectar conocimiento SQL al LLM usando el skill `sql-queries` para mejorar calidad de consultas.

### Especificaciones
- Cargar skill una sola vez al inicio (module level)
- Inyectar contenido completo en `system_prompt`
- LLM puede usar CTEs, window functions, patrones SQL

### Diseño
- **Ubicación skill**: `/root/.agents/skills/sql-queries/SKILL.md`
- **Carga**: `open(sql_skill_path)` al importar módulo
- **Inyección**: Concatenar `sql_skill_content` en system_prompt

### Tasks
- [x] Cargar skill en variable global `sql_skill_content`
- [x] Inyectar en system_prompt del tab5
- [x] Actualizar instrucciones para formato Plotly válido

**Archivos modificados**:
- `app.py` (carga skill + system_prompt mejorado)

**Estado**: ✅ Completado

---

## Etapa 5: Bug Fixes (Plotly + NoneType)

**Fecha**: 2026-05-04

### Problemas Identificados
1. **Error Plotly**: LLM devolvía trace suelto en lugar de Figure completo
2. **Error NoneType**: `result["chart"]` o `result["table"]` eran `null`
3. **Eje X años**: Se mostraban como floats (2020.5) en lugar de categóricos

### Especificaciones
- `specs/plotly-fixes.md`: Manejo robusto de respuestas del LLM
- `specs/categorical-axis.md`: Forzar años como categóricos

### Diseño
- **Fix 1**: Verificar `is not None` antes de procesar
- **Fix 2**: Detectar trace suelto → envolver en `go.Figure(data=[trace])`
- **Fix 3**: Convertir `type: "line"` → `type: "scatter"` + `mode: "lines"`
- **Fix 4**: Forzar `xaxis.type = "category"` si valores parecen años

### Tasks
- [x] Fix NoneType en `chart` y `table`
- [x] Fix trace suelto vs Figure completo
- [x] Fix `type: "line"` inválido
- [x] Fix eje X categórico para años
- [x] Corregir indentación de try-except
- [x] Restaurar imports `pio` y `go`

**Archivos modificados**:
- `app.py` (sección de procesamiento de gráficos)

**Estado**: ✅ Completado

---

## Resumen de Artefactos SDD

| Artefacto | Archivo | Estado |
|-----------|---------|--------|
| Proposal | `proposal.md` | ✅ |
| Specs | `specs/empty-state-handling.md` | ✅ |
| Design | `design.md` | ✅ |
| Tasks | `tasks.md` | ✅ |

---

## Lecciones Aprendidas

1. **Configuración Streamlit**: `.streamlit/config.toml` es mejor que CSS inline
2. **LLM + Plotly**: El LLM no siempre devuelve JSON válido de Plotly → validación robusta necesaria
3. **System Prompt**: Cargar skills una sola vez mejora performance
4. **Ejes categóricos**: Plotly trata números como continuos por defecto → forzar `type="category"`
5. **Credenciales**: Usar `.env` + `.gitignore` para evitar commits accidentales

---

## Etapa 6: Migración a PostgreSQL (Base de Datos Real)

**Fecha**: 2026-05-04

### Proposal
Migrar desde datos estáticos en memoria (`EXPORTS_DATA`) a una base de datos PostgreSQL real (`demo.expor_publicacion`) con 829,954 registros reales.

### Especificaciones
- Conexión a PostgreSQL usando `psycopg2-binary`
- Tabla `expor_publicacion` con 17 columnas detalladas
- Filtros dinámicos basados en datos reales
- KPIs calculados con SQL (no en memoria)

### Diseño
- **Módulo `data/db.py`**: Funciones `get_export_data()`, `get_unique_values()`, `get_kpis()`
- **Filtros en sidebar**: Año, Mes, País, Provincia, Grupo, Tipo, Color
- **KPIs principales**: Total Litros, Valor FOB, Precio Promedio, Países, Provincias
- **Tabs actualizadas**: Evolución Temporal, Por Tipo/Color, Datos Detallados, Por País/Provincia, Consulta IA

### Tasks
- [x] Instalar `psycopg2-binary`
- [x] Crear `data/db.py` con funciones de acceso a datos
- [x] Actualizar `data/__init__.py` con nuevas funciones
- [x] Reescribir `app.py` para usar PostgreSQL
- [x] Agregar filtros especializados en sidebar
- [x] Agregar KPIs útiles para especialistas
- [x] Actualizar tabs con nuevas columnas
- [x] Actualizar system_prompt del LLM con nuevas columnas
- [x] Crear `.env.example` con variables de BD y API
- [x] Actualizar `requirements.txt`

**Archivos creados/modificados**:
- `data/db.py` (nuevo)
- `data/__init__.py` (actualizado)
- `app.py` (reescrito para PostgreSQL)
- `.env.example` (nuevo)
- `requirements.txt` (agregado psycopg2-binary)

**Columnas de la tabla `expor_publicacion`**:
- `anio`, `mes`, `pcia_exportador`, `pais_destino`
- `grupo_gral`, `tipo_grupo`, `variedad1`, `color`, `producto`
- `rango_valor_fob`, `valor_fob`, `valor_fob_litros`
- `litrosexp`, `cantidad_envases`, `cantidad_cajas`
- `precio_por_caja`, `tipo_envio`, `tipo_envase`

**Estado**: ✅ Completado

---

## Etapa 7: Prompts de Prueba para Consulta IA

**Fecha**: 2026-05-04

### Proposal
Crear 100 prompts de prueba para el tab "Consulta IA", diseñados desde la perspectiva de un especialista en exportaciones que busca determinar los mejores mercados.

### Especificaciones
- 100 prompts organizados en 5 niveles de complejidad
- Nivel 1 (1-20): Consultas básicas
- Nivel 2 (21-40): Análisis de mercados
- Nivel 3 (41-60): Por tipo de vino
- Nivel 4 (61-80): Métricas y KPIs
- Nivel 5 (81-100): Análisis avanzado y estratégico

### Tasks
- [x] Crear `docs/test-prompts-ia.md` con 100 prompts
- [x] Actualizar `README.md` con sección de Testing

**Archivos creados**:
- `docs/test-prompts-ia.md` (nuevo)

**Estado**: ✅ Completado

---

## Etapa 8: Corrección de Filtros Múltiples y Código Viejo

**Fecha**: 2026-05-04

### Problema Detectado
1. **KeyError: 'country'**: Código viejo usaba columnas inexistentes (`country`, `value_usd`)
2. **Filtros limitados**: Solo permitían seleccionar un valor a la vez

### Solución
- **Filtros multiselect**: Cambiados de `st.selectbox` a `st.multiselect` para permitir múltiples valores
- **SQL dinámico**: Actualizada `data/db.py` para usar `IN` en lugar de `=` cuando se pasan listas
- **Código limpio**: Eliminado código viejo que causaba el error

### Especificaciones
- `st.sidebar.multiselect()` para: Año, Mes, País, Provincia, Grupo, Tipo, Color
- `get_export_data()` acepta listas y genera cláusulas `IN (...)` en SQL
- `get_kpis()` también soporta listas en filtros

### Tasks
- [x] Cambiar todos los `selectbox` a `multiselect` en sidebar
- [x] Actualizar `data/db.py` para manejar listas (usar `IN` y tuplas)
- [x] Eliminar código viejo con columnas inexistentes
- [x] Probar filtros múltiples (ej: años [2023,2024] + países [Estados Unidos, Brasil])
- [x] Verificar que KPIs se calculen correctamente con filtros múltiples

**Resultado de prueba**:
```
Filtros: anio=[2023,2024], pais_destino=['estados unidos', 'brasil']
Registros: 50,941
KPIs calculados correctamente
```

**Archivos modificados**:
- `app.py` (filtros multiselect, eliminado código viejo)
- `data/db.py` (soporte para listas en filtros SQL)

**Estado**: ✅ Completado

---

**Metodología**: Gentleman Programming — Spec-Driven Development (SDD)
**Última actualización**: 2026-05-04
