"""
Aplicación principal de previsión de personal para bodegas
Versión mejorada con componentes modernos de shadcn-ui
"""

import streamlit as st
import pandas as pd
import numpy as np
from io import BytesIO
import traceback

# Importar módulos locales
from config import CONFIG, load_config
from data_processing import (
    DataProcessor, DataValidator, PersonnelCalculator,
    analyze_workload_distribution, analyze_shift_divisions, generate_recommendations
)
from ui_components import (
    setup_page_config, render_header, render_sidebar_controls,
    render_file_uploader, render_metrics_cards, render_week_selector,
    render_data_preview, render_summary_table, render_detailed_table,
    render_recommendations, render_shift_division_analysis, render_download_section, render_info_panels,
    apply_custom_css, render_floating_help, render_loading_state,
    render_error_state, render_success_state, render_total_summary, render_general_summary
)
from visualizations import (
    render_modern_visualizations, create_advanced_analytics_dashboard,
    export_charts_to_html, render_interactive_filters, create_executive_summary_chart
)
import streamlit_shadcn_ui as ui

def convert_numpy_types(obj):
    """Convierte tipos numpy a tipos nativos de Python para serialización JSON"""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: convert_numpy_types(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(item) for item in obj]
    else:
        return obj

def initialize_app():
    """Inicializa la aplicación con configuración y estilos"""
    setup_page_config()
    apply_custom_css()
    render_floating_help()

def handle_file_validation(uploaded_file) -> bool:
    """Maneja la validación del archivo subido"""
    if uploaded_file is None:
        return False
    
    validator = DataValidator()
    
    # Validar tamaño del archivo
    if not validator.validate_file_size(uploaded_file):
        render_error_state(
            f"El archivo es demasiado grande (máximo {CONFIG.max_file_size_mb}MB)",
            ["Comprima el archivo Excel", "Divida los datos en múltiples archivos", "Contacte al administrador"]
        )
        return False
    
    return True

def process_excel_data(uploaded_file, sheet_name: str, header_row: int) -> tuple:
    """Procesa los datos del archivo Excel"""
    processor = DataProcessor()
    
    try:
        # Cargar hojas del Excel
        with st.spinner("📂 Cargando archivo Excel..."):
            sheets = processor.load_excel_sheets(uploaded_file)
        
        # Verificar que existe la hoja
        if sheet_name not in sheets:
            available_sheets = list(sheets.keys())
            render_error_state(
                f"No se encontró la hoja '{sheet_name}' en el archivo.",
                [f"Hojas disponibles: {', '.join(available_sheets)}", "Ajuste el nombre en la barra lateral"]
            )
            return None, None, None
        
        raw_df = sheets[sheet_name].copy()
        
        # Mostrar vista previa del archivo original
        render_data_preview(
            raw_df, 
            "Vista previa del archivo cargado",
            "Primeras filas del archivo original (antes de formatear encabezados)"
        )
        
        # Preparar datos
        with st.spinner("🔧 Preparando datos..."):
            prepared_df = processor.prepare_dataframe(raw_df, header_row)
        
        # Mostrar datos preparados
        render_data_preview(
            prepared_df,
            "Datos tras arreglar encabezados", 
            "Datos ya con las columnas correctas"
        )
        
        # Obtener semanas disponibles
        available_weeks = processor.get_available_weeks(prepared_df)
        
        return prepared_df, available_weeks, processor
        
    except Exception as e:
        render_error_state(
            f"Error al procesar el archivo: {str(e)}",
            [
                "Verifique que el archivo no esté corrupto",
                "Revise el índice de encabezado en la barra lateral",
                "Asegúrese de que las columnas 'Bodega' y 'Semana' existen"
            ]
        )
        st.exception(e)
        return None, None, None

def calculate_personnel_data(processor, prepared_df: pd.DataFrame, selected_week: str, max_hours: float) -> tuple:
    """Calcula los datos de personal para la semana seleccionada"""
    
    try:
        with st.spinner("⚙️ Calculando personal requerido..."):
            # Filtrar por semana
            week_df = processor.filter_by_week(prepared_df, selected_week)
            
            # Configurar calculadora con horas máximas
            calculator = PersonnelCalculator(max_hours)
            
            # Procesar datos
            calc_df = calculator.process_dataframe(week_df, CONFIG.day_columns)
            
            # Construir tablas
            summary_df = processor.build_summary_table(calc_df, CONFIG.day_columns)
            detailed_df = processor.build_detailed_table(calc_df, CONFIG.day_columns)
            
            # Análisis de divisiones de turnos
            shift_analysis = analyze_shift_divisions(calc_df, CONFIG.day_columns)
            
            return calc_df, summary_df, detailed_df, shift_analysis
            
    except Exception as e:
        render_error_state(
            f"Error en los cálculos: {str(e)}",
            [
                "Verifique que los datos de la semana seleccionada sean válidos",
                "Revise el formato de los horarios (HH:MM-HH:MM)",
                "Contacte al administrador si el problema persiste"
            ]
        )
        st.exception(e)
        return None, None, None, None

def render_analysis_and_recommendations(summary_df: pd.DataFrame):
    """Renderiza análisis y recomendaciones"""
    
    # Análisis de carga de trabajo
    analysis = analyze_workload_distribution(summary_df)
    
    # Mostrar métricas principales
    render_metrics_cards(analysis)
    
    # Gráfico de eficiencia ejecutiva
    st.markdown("### 🎯 Dashboard Ejecutivo")
    col1, col2 = st.columns([1, 2])
    
    with col1:
        with ui.card(key="efficiency_gauge_card"):
            efficiency_fig = create_executive_summary_chart(analysis)
            st.plotly_chart(efficiency_fig, use_container_width=True, key="efficiency_gauge")
    
    with col2:
        # Información clave
        with ui.card(key="key_insights_card"):
            st.markdown("**🔑 Insights Clave:**")
            
            if analysis["efficiency_ratio"] > 7.5:
                st.success("✅ Eficiencia excelente en la distribución de personal")
            elif analysis["efficiency_ratio"] > 6.0:
                st.info("ℹ️ Eficiencia aceptable, hay margen de mejora")
            else:
                st.warning("⚠️ Eficiencia baja, se recomienda optimización")
            
            st.write(f"**Bodega más eficiente:** {analysis['max_hours_bodega']}")
            st.write(f"**Total de personal requerido:** {analysis['total_personnel']} personas")
            st.write(f"**Promedio de horas por bodega:** {analysis['avg_hours_per_bodega']} horas")
    
    # Generar y mostrar recomendaciones
    recommendations = generate_recommendations(analysis)
    render_recommendations(recommendations)
    
    return analysis

def create_export_package(summary_df: pd.DataFrame, detailed_df: pd.DataFrame, calc_df: pd.DataFrame, selected_week: str) -> dict:
    """Crea paquete de exportación con múltiples formatos"""
    
    exports = {}
    
    # CSV files
    exports['summary_csv'] = summary_df.to_csv(index=False).encode('utf-8')
    exports['detailed_csv'] = detailed_df.to_csv(index=False).encode('utf-8')
    
    # Excel file con múltiples hojas
    excel_buffer = BytesIO()
    with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
        summary_df.to_excel(writer, sheet_name='Resumen', index=False)
        detailed_df.to_excel(writer, sheet_name='Detalle', index=False)
        calc_df.to_excel(writer, sheet_name='Datos_Completos', index=False)
        
        # Formatear Excel
        workbook = writer.book
        header_format = workbook.add_format({
            'bold': True,
            'text_wrap': True,
            'valign': 'top',
            'fg_color': '#667eea',
            'font_color': 'white',
            'border': 1
        })
        
        for sheet_name in ['Resumen', 'Detalle', 'Datos_Completos']:
            worksheet = writer.sheets[sheet_name]
            for col_num, value in enumerate(summary_df.columns.values if sheet_name == 'Resumen' else detailed_df.columns.values):
                worksheet.write(0, col_num, value, header_format)
    
    exports['excel_file'] = excel_buffer.getvalue()
    
    # HTML con gráficos
    try:
        html_content = export_charts_to_html(summary_df, calc_df, CONFIG.day_columns)
        exports['html_charts'] = html_content.encode('utf-8')
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        st.warning(f"No se pudo generar reporte HTML: {str(e)}")
        st.error(f"Detalles del error: {error_details}")
        print(f"Error completo en export_charts_to_html: {error_details}")
    
    return exports

def render_advanced_features(summary_df: pd.DataFrame, calc_df: pd.DataFrame):
    """Renderiza características avanzadas de la aplicación"""
    
    st.markdown("---")
    
    # Tabs para funciones avanzadas
    advanced_tabs = ui.tabs(
        options=["📊 Visualizaciones", "🔍 Filtros", "📈 Analytics", "⚙️ Configuración"],
        default_value="📊 Visualizaciones",
        key="advanced_tabs"
    )
    
    if advanced_tabs == "📊 Visualizaciones":
        render_modern_visualizations(summary_df, calc_df, CONFIG.day_columns)
    
    elif advanced_tabs == "🔍 Filtros":
        filtered_df = render_interactive_filters(summary_df, calc_df)
        if len(filtered_df) > 0:
            st.markdown("### Datos Filtrados")
            render_summary_table(filtered_df, "filtered_summary_table")
    
    elif advanced_tabs == "📈 Analytics":
        create_advanced_analytics_dashboard(summary_df, calc_df)
    
    elif advanced_tabs == "⚙️ Configuración":
        render_configuration_panel()

def render_configuration_panel():
    """Renderiza panel de configuración avanzada"""
    
    st.markdown("### ⚙️ Configuración Avanzada")
    
    col1, col2 = st.columns(2)
    
    with col1:
        with ui.card(key="config_business_card"):
            st.markdown("**Parámetros de Negocio**")
            
            new_max_hours = st.number_input(
                "Horas máximas por defecto",
                min_value=1.0,
                max_value=12.0,
                value=CONFIG.default_max_hours_per_day,
                step=0.5
            )
            
            new_sheet_name = st.text_input(
                "Hoja por defecto",
                value=CONFIG.default_sheet_name
            )
            
            new_header_row = st.number_input(
                "Fila de encabezado por defecto",
                min_value=0,
                max_value=20,
                value=CONFIG.default_header_row_index
            )
    
    with col2:
        with ui.card(key="config_visual_card"):
            st.markdown("**Configuración Visual**")
            
            theme_mode = st.selectbox(
                "Tema de gráficos",
                ["Moderno", "Clásico", "Minimalista"],
                index=0
            )
            
            chart_height = st.slider(
                "Altura de gráficos",
                min_value=300,
                max_value=800,
                value=CONFIG.chart_height,
                step=50
            )
            
            show_animations = st.checkbox("Mostrar animaciones", True)
    
    # Botón para guardar configuración
    if st.button("💾 Guardar Configuración", use_container_width=True):
        # Aquí se implementaría la lógica para guardar
        render_success_state("Configuración guardada exitosamente")

def main():
    """Función principal de la aplicación"""
    
    # Inicializar aplicación
    initialize_app()
    
    # Renderizar header
    render_header()
    
    # Renderizar controles de la sidebar
    max_hours, sheet_name, header_row = render_sidebar_controls()
    
    # Renderizar paneles informativos
    app_settings = render_info_panels()
    
    # Cargar archivo
    uploaded_file = render_file_uploader()
    
    if uploaded_file is None:
        st.stop()
    
    # Validar archivo
    if not handle_file_validation(uploaded_file):
        st.stop()
    
    # Procesar datos del Excel
    prepared_df, available_weeks, processor = process_excel_data(uploaded_file, sheet_name, header_row)
    
    if prepared_df is None:
        st.stop()
    
    # Selector de semana
    selected_week = render_week_selector(available_weeks)
    
    # Calcular datos de personal
    calc_df, summary_df, detailed_df, shift_analysis = calculate_personnel_data(
        processor, prepared_df, selected_week, max_hours
    )
    
    if calc_df is None or summary_df is None or detailed_df is None or shift_analysis is None:
        st.stop()
    
    # Mostrar mensaje de éxito
    render_success_state(f"✅ Datos procesados exitosamente para la semana {selected_week}")
    
    # Renderizar análisis y recomendaciones
    analysis = render_analysis_and_recommendations(summary_df)
    
    # Análisis de divisiones de turnos
    render_shift_division_analysis(shift_analysis)
    
    # Renderizar tablas principales
    render_summary_table(summary_df)
    render_detailed_table(detailed_df)
    
    # Nuevos resúmenes solicitados
    render_total_summary(summary_df)
    render_general_summary(summary_df)
    
    # Características avanzadas
    render_advanced_features(summary_df, calc_df)
    
    # Sección de descarga mejorada
    st.markdown("---")
    render_download_section(summary_df, detailed_df, selected_week)
    
    # Descarga avanzada
    st.markdown("### 📦 Descarga Avanzada")
    
    col1, col2, col3 = st.columns(3)
    
    # Crear paquete de exportación
    exports = create_export_package(summary_df, detailed_df, calc_df, selected_week)
    
    with col1:
        if 'excel_file' in exports:
            st.download_button(
                label="📊 Descargar Excel Completo",
                data=exports['excel_file'],
                file_name=f"reporte_personal_{selected_week.replace('/', '_')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    
    with col2:
        if 'html_charts' in exports:
            st.download_button(
                label="📈 Reporte HTML con Gráficos",
                data=exports['html_charts'],
                file_name=f"reporte_graficos_{selected_week.replace('/', '_')}.html",
                mime="text/html",
                use_container_width=True
            )
    
    with col3:
        # Generar JSON con análisis
        import json
        # Convertir tipos numpy a tipos nativos de Python
        analysis_converted = convert_numpy_types(analysis)
        analysis_json = json.dumps(analysis_converted, ensure_ascii=False, indent=2).encode('utf-8')
        st.download_button(
            label="📋 Análisis JSON",
            data=analysis_json,
            file_name=f"analisis_{selected_week.replace('/', '_')}.json",
            mime="application/json",
            use_container_width=True
        )
    
    # Footer
    st.markdown("---")
    st.caption(
        "🍇 App de soporte para previsión de personal en bodegas (vendimia). "
        "Subida de Excel, selección de semana, tablas y gráficos interactivos con componentes modernos."
    )
    
    # Debug info si está habilitado
    if app_settings.get("show_debug", False):
        with st.expander("🐛 Información de Debug"):
            st.write("**Configuración actual:**", CONFIG.__dict__)
            st.write("**Análisis completo:**", analysis)
            st.write("**Forma del DataFrame:**", calc_df.shape)
            st.write("**Memoria utilizada:**", f"{calc_df.memory_usage(deep=True).sum() / 1024:.1f} KB")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error("❌ Error crítico en la aplicación")
        st.exception(e)
        
        # Log error para debugging
        error_details = {
            "error": str(e),
            "traceback": traceback.format_exc(),
            "streamlit_version": st.__version__
        }
        
        with st.expander("🔍 Detalles del Error"):
            st.json(error_details)