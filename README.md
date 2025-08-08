### Alertas Automáticas

- **Alta carga**: Bodegas en percentil 75+ de demanda
- **Baja eficiencia**: Ratio < 6.0 horas/persona
- **Inconsistencias**: Horarios mal formateados o datos faltantes
- **Sobrecarga**: Personal requerido > límites configurados

## 🎨 Personalización de la Interfaz

### Temas Disponibles
- **Moderno**: Diseño actual con gradientes y sombras
- **Clásico**: Estilo tradicional y conservador
- **Minimalista**: Enfoque en funcionalidad

### Componentes shadcn-ui Utilizados
- `ui.card()`: Tarjetas contenedoras
- `ui.tabs()`: Navegación por pestañas
- `ui.table()`: Tablas de datos mejoradas
- `ui.metric_card()`: Métricas destacadas
- `ui.badges()`: Etiquetas informativas
- `ui.slider()`: Controles deslizantes
- `ui.input()`: Campos de entrada
- `st.info/warning/error/success()`: Alertas y notificaciones
- `st.expander()`: Paneles expandibles

## 🔍 Funcionalidades Avanzadas

### Análisis de Tendencias
```python
# Para análisis histórico (con datos de múltiples semanas)
- Evolución del personal requerido
- Patrones estacionales
- Predicciones futuras
- Optimización a largo plazo
```

### Filtros Interactivos
- Rango de horas abiertas
- Rango de personal requerido
- Selección de bodegas específicas
- Filtros por eficiencia

### Benchmarking
- Comparación con estándares de la industria
- KPIs de referencia
- Alertas de desviación
- Sugerencias de mejora

## 🧪 Testing

### Ejecutar Tests
```bash
# Tests unitarios
python -m pytest tests/ -v

# Tests con cobertura
python -m pytest tests/ --cov=. --cov-report=html

# Tests específicos
python -m pytest tests/test_data_processing.py -v
```

### Estructura de Tests
```
tests/
├── test_data_processing.py    # Tests de procesamiento
├── test_visualizations.py     # Tests de gráficos
├── test_utils.py              # Tests de utilidades
├── fixtures/                  # Datos de prueba
│   ├── sample_data.xlsx
│   └── invalid_data.xlsx
└── conftest.py               # Configuración de pytest
```

## 🐛 Debugging y Troubleshooting

### Problemas Comunes

1. **Error de carga de archivo**
   ```
   Solución: Verificar formato Excel, tamaño < 10MB
   ```

2. **Columnas faltantes**
   ```
   Solución: Asegurar columnas 'Bodega' y 'Semana'
   ```

3. **Horarios mal formateados**
   ```
   Solución: Usar formato HH:MM-HH:MM o 'Cerrado'
   ```

4. **Problemas de rendimiento**
   ```
   Solución: Activar caché, reducir tamaño de datos
   ```

### Logs y Debugging

```bash
# Habilitar logs detallados
export LOG_LEVEL=DEBUG

# Ver logs en tiempo real
tail -f logs/app.log

# Información de debug en la UI
Sidebar > Configuración Avanzada > Mostrar debug info
```

### Información del Sistema
La aplicación incluye un panel de debug que muestra:
- Versión de Python y librerías
- Uso de memoria y caché
- Información de la plataforma
- Detalles de errores con traceback

## 🚀 Despliegue

### Streamlit Cloud
1. Conectar repositorio a Streamlit Cloud
2. Configurar `requirements.txt`
3. Desplegar automáticamente

### Docker
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8501

CMD ["streamlit", "run", "main.py"]
```

### Heroku
```bash
# Crear Procfile
echo "web: streamlit run main.py --server.port=$PORT --server.address=0.0.0.0" > Procfile

# Desplegar
git push heroku main
```

## 🔧 Desarrollo

### Configurar Entorno de Desarrollo
```bash
# Instalar dependencias de desarrollo
pip install -r requirements.txt
pip install black flake8 pytest

# Pre-commit hooks
pip install pre-commit
pre-commit install
```

### Estructura del Código
- **main.py**: Punto de entrada y lógica principal
- **config.py**: Configuración centralizada
- **data_processing.py**: Clases para procesamiento de datos
- **ui_components.py**: Componentes de interfaz
- **visualizations.py**: Gráficos y charts
- **utils.py**: Funciones auxiliares

### Estándares de Código
- **Formatting**: Black
- **Linting**: Flake8
- **Type hints**: Preferidos pero no obligatorios
- **Docstrings**: Google style

### Contribuir
1. Fork del repositorio
2. Crear rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📚 API Reference

### Clases Principales

#### `PersonnelCalculator`
```python
calculator = PersonnelCalculator(max_hours_per_day=8.0)
calc_df = calculator.process_dataframe(df, day_columns)
```

#### `DataProcessor`
```python
processor = DataProcessor()
sheets = processor.load_excel_sheets(file)
prepared_df = processor.prepare_dataframe(raw_df, header_row)
```

#### `ModernChartBuilder`
```python
chart_builder = ModernChartBuilder()
fig = chart_builder.create_hours_bar_chart(summary_df)
```

### Funciones Utilitarias

#### `analyze_workload_distribution()`
```python
analysis = analyze_workload_distribution(summary_df)
# Retorna: Dict con métricas de distribución
```

#### `generate_recommendations()`
```python
recommendations = generate_recommendations(analysis)
# Retorna: List[str] con sugerencias
```

## 🔐 Seguridad

### Validaciones Implementadas
- **Tamaño de archivo**: Límite configurable
- **Tipos de archivo**: Solo Excel (.xlsx, .xls)
- **Estructura de datos**: Validación # 📊 Previsión de Personal para Bodegas

Una aplicación moderna desarrollada en Streamlit para calcular y analizar las necesidades de personal en bodegas basándose en horarios de operación.

## ✨ Características Principales

### 🎯 Funcionalidades Core
- **Carga de archivos Excel** con validación automática
- **Cálculo inteligente de personal** basado en horas de operación
- **Análisis por semanas** con filtrado dinámico
- **Visualizaciones interactivas** usando Plotly
- **Exportación múltiple** (CSV, Excel, HTML, JSON)
- **Interfaz moderna** con componentes shadcn-ui

### 📈 Analytics Avanzados
- **Dashboard ejecutivo** con métricas clave
- **Análisis de eficiencia** y distribución de carga
- **Recomendaciones automáticas** basadas en algoritmos
- **Benchmarking** con estándares de la industria
- **Mapas de calor** para visualización de patrones

### 🔧 Características Técnicas
- **Arquitectura modular** con separación de responsabilidades
- **Caché inteligente** para optimización de rendimiento
- **Validación robusta** de datos y archivos
- **Logging comprehensivo** para debugging
- **Configuración flexible** via YAML

## 🚀 Instalación Rápida

### Prerrequisitos
- Python 3.8 o superior
- pip o conda

### Pasos de Instalación

1. **Clonar el repositorio**
```bash
git clone https://github.com/tu-usuario/prevision-personal-bodegas.git
cd prevision-personal-bodegas
```

2. **Crear entorno virtual**
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Ejecutar la aplicación**
```bash
streamlit run main.py
```

La aplicación estará disponible en `http://localhost:8501`

## 📁 Estructura del Proyecto

```
prevision-personal-bodegas/
├── main.py                 # Aplicación principal
├── config.py              # Configuración centralizada
├── data_processing.py     # Lógica de procesamiento de datos
├── ui_components.py       # Componentes de interfaz con shadcn-ui
├── visualizations.py      # Gráficos y visualizaciones
├── utils.py               # Utilidades y funciones auxiliares
├── requirements.txt       # Dependencias del proyecto
├── config.yaml           # Archivo de configuración
├── README.md             # Este archivo
├── logs/                 # Directorio de logs
└── tests/                # Tests unitarios
```

## 📊 Formato de Datos

### Estructura del Excel Requerida

El archivo Excel debe contener una hoja llamada `HorariosEntrada` (configurable) con la siguiente estructura:

| Bodega | Semana | Lunes | Martes | Miércoles | Jueves | Viernes | Sábado | Domingo |
|--------|--------|-------|--------|-----------|--------|---------|--------|---------|
| Bodega A | 2024-W01 | 09:00-17:00 | 09:00-17:00 | 09:00-17:00 | 09:00-17:00 | 09:00-15:00 | 10:00-14:00 | Cerrado |
| Bodega B | 2024-W01 | 08:30-16:30 | 08:30-16:30 | 08:30-16:30 | 08:30-16:30 | 08:30-14:00 | Cerrado | Cerrado |

### Formatos de Horario Soportados
- `HH:MM-HH:MM` (ej: 09:00-17:30)
- `HH-HH` (ej: 9-17)
- `Cerrado` o `Closed` para días sin operación

## 🎛️ Configuración

### Configuración Básica (config.yaml)

```yaml
# Parámetros de negocio
default_max_hours_per_day: 8.0
min_hours_per_day: 1.0
max_hours_per_day: 12.0

# Archivos
max_file_size_mb: 10
default_sheet_name: "HorariosEntrada"

# Visual
theme_colors:
  primary: "#3b82f6"
  secondary: "#64748b"
  success: "#10b981"
```

### Variables de Entorno

```bash
# Opcional: Configurar logging
export LOG_LEVEL=INFO
export LOG_FILE=logs/app.log

# Opcional: Configurar caché
export CACHE_TTL=3600
export CACHE_MAX_SIZE=100
```

## 🔧 Uso Detallado

### 1. Cargar Archivo
- Sube tu archivo Excel usando el botón de carga
- La aplicación validará automáticamente el formato y tamaño
- Se mostrará una vista previa de los datos

### 2. Configurar Parámetros
- **Horas máximas por persona**: Límite diario de trabajo (default: 8h)
- **Nombre de hoja**: Si difiere de "HorariosEntrada"
- **Fila de encabezado**: Posición de los nombres de columnas

### 3. Seleccionar Semana
- Elige la semana a analizar del dropdown
- Los datos se filtrarán automáticamente

### 4. Revisar Resultados
- **Métricas principales**: Total de bodegas, horas, personal
- **Tabla resumen**: Vista consolidada por bodega
- **Tabla detallada**: Información diaria completa
- **Visualizaciones**: Gráficos interactivos y mapas de calor

### 5. Exportar Datos
- **CSV**: Resumen y detalle por separado
- **Excel**: Archivo completo con múltiples hojas formateadas
- **HTML**: Reporte con gráficos interactivos
- **JSON**: Datos del análisis para integración

## 📈 Interpretación de Resultados

### Métricas Clave

1. **Eficiencia Global**: Horas promedio por persona
   - ✅ > 7.5h: Excelente
   - ⚠️ 6.0-7.5h: Aceptable  
   - ❌ < 6.0h: Deficiente

2. **Distribución de Carga**: 
   - Identifica bodegas con alta/baja demanda
   - Sugiere redistribución de recursos

3. **Patrones Semanales**:
   - Días con mayor/menor requerimiento
   - Oportunidades de optimización

### Alertas Automáticas

- **Alta carga**: Bodegas en percentil 75+ de demanda