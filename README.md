# Wine Exports Dashboard

Dashboard de visualizaciones de exportaciones de vinos argentinos a diferentes países, con capacidades de consulta en lenguaje natural usando IA (Mistral AI).

## Requisitos

- Python 3.9+
- pip
- API Key de Mistral AI

## Instalación

```bash
pip install -r requirements.txt
```

## Configuración

1. Crear archivo `.env` en la raíz del proyecto:
```bash
OPENAI_API_KEY=tu_api_key_de_mistral
OPENAI_BASE_URL=https://api.mistral.ai/v1
```

2. (Opcional) Configurar tema oscuro: ya incluido en `.streamlit/config.toml`

## Ejecución

```bash
streamlit run app.py
```

## Funcionalidades

- **Filtros**: Por año y país
- **Métricas**: Total litros, valor USD, precio promedio
- **Gráficos**: Tortas por tipo, evolución anual, barras por país
- **Tabla detallada**: Pivot table con datos completos
- **Consultas IA**: Tab con interfaz chat para consultas en lenguaje natural (genera tablas y gráficos vía Mistral AI)

## Estructura del Proyecto

```
wine_exports/
├── app.py                    # Aplicación principal de Streamlit
├── data/
│   ├── __init__.py           # Módulo de datos
│   └── exports.py            # Datos de exportaciones
├── assets/
│   └── inv_logo.png         # Logo oficial INV
├── docs/
│   └── CHANGELOG.md          # Historial completo de etapas (SDD)
├── specs/                    # Especificaciones SDD
│   └── empty-state-handling.md
├── .streamlit/
│   └── config.toml          # Configuración tema oscuro
├── .env                      # Credenciales (no commitear)
├── .gitignore                # Excluye .env y archivos sensibles
├── requirements.txt          # Dependencias
├── proposal.md               # Propuesta SDD
├── design.md                 # Diseño técnico
├── tasks.md                  # Tareas SDD
└── README.md                 # Este archivo
```

## Metodología

Este proyecto sigue **Gentleman Programming** con **Spec-Driven Development (SDD)**:
- Proposal → Specs → Design → Tasks → Apply → Verify → Archive
- Documentación completa en `docs/CHANGELOG.md`

## AI Skills Integrados

- **sql-queries**: Conocimiento SQL inyectado al LLM para consultas en lenguaje natural

## Testing

Encontrá 100 prompts de prueba organizados por nivel de complejidad en `docs/test-prompts-ia.md`. Los prompts están diseñados desde la perspectiva de un especialista en exportaciones que busca determinar los mejores mercados para exportar vino argentino.