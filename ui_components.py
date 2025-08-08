"""
Componentes de interfaz de usuario usando streamlit-shadcn-ui
"""

import streamlit as st
import streamlit_shadcn_ui as ui
import pandas as pd
from typing import List, Dict, Any, Optional
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io
from config import CONFIG

def setup_page_config():
    """Configura la página con tema moderno"""
    st.set_page_config(
        page_title=CONFIG.page_title,
        page_icon=CONFIG.page_icon,
        layout="wide",
        initial_sidebar_state="expanded"
    )

def render_header():
    """Renderiza el header principal con badges"""
    st.title(f"{CONFIG.page_icon} {CONFIG.page_title}")
    
    # Badges informativos
    ui.badges(
        badge_list=[
            ("Excel", "default"), 
            ("to", "secondary"), 
            ("Personal Analytics", "destructive")
        ], 
        class_name="flex gap-2", 
        key="header_badges"
    )
    
    st.caption("Sube el archivo Excel con la hoja 'HorariosEntrada', selecciona la semana, y obtén el cálculo de personal requerido.")
    st.markdown("---")

def render_sidebar_controls():
    """Renderiza controles en la sidebar con componentes modernos"""
    st.sidebar.header("⚙️ Configuración")
    
    # Control de horas máximas con slider moderno
    max_hours = ui.slider(
        default_value=[CONFIG.default_max_hours_per_day],
        min_value=CONFIG.min_hours_per_day,
        max_value=CONFIG.max_hours_per_day,
        step=CONFIG.hours_step,
        label="Horas máximas por persona/día",
        key="max_hours_slider"
    )[0]  # ui.slider returns a list
    
    # Input para nombre de hoja
    sheet_name = ui.input(
        default_value=CONFIG.default_sheet_name,
        placeholder="Nombre de la hoja Excel",
        key="sheet_name_input"
    )
    
    # Input para fila de encabezado
    header_row = st.sidebar.number_input(
        "Fila del encabezado (0-index)",
        min_value=0,
        max_value=20,
        value=CONFIG.default_header_row_index,
        step=1,
        help="Fila que contiene los nombres de las columnas"
    )
    
    return max_hours, sheet_name, header_row

def render_file_uploader():
    """Renderiza el cargador de archivos con validación"""
    with ui.card(key="file_upload_card"):
        st.subheader("📂 Cargar Archivo")
        
        uploaded_file = st.file_uploader(
            "Sube tu archivo Excel de horarios",
            type=CONFIG.allowed_file_types,
            help=f"Archivos soportados: {', '.join(CONFIG.allowed_file_types)}. Máximo {CONFIG.max_file_size_mb}MB"
        )
        
        if uploaded_file is None:
            st.info("ℹ️ **Información**: Sube un archivo Excel para comenzar. La hoja debe llamarse 'HorariosEntrada' o ajusta el nombre en la barra lateral.")
            
            # Mostrar formato esperado
            with st.expander("📋 Formato esperado del archivo"):
                st.write("**Estructura requerida:**")
                st.write("- Fila de encabezado en la posición que indiques (por defecto, 3 → 4ª fila en Excel)")
                st.write("- **Columnas obligatorias:** Bodega, Semana")
                st.write("- **Columnas de días:** Lunes, Martes, Miércoles, Jueves, Viernes, Sábado, Domingo")
                st.write("- **Formato de horarios:** 'HH:MM-HH:MM' o 'Cerrado'")
                
                # Ejemplo visual
                example_data = {
                    "Bodega": ["Bodega A", "Bodega B"],
                    "Semana": ["2024-W01", "2024-W01"],
                    "Lunes": ["09:00-17:00", "08:30-16:30"],
                    "Martes": ["09:00-17:00", "Cerrado"],
                    "Miércoles": ["09:00-17:00", "09:00-18:00"]
                }
                st.dataframe(pd.DataFrame(example_data), use_container_width=True)
        
        return uploaded_file

def render_metrics_cards(analysis: Dict[str, Any]):
    """Renderiza tarjetas de métricas principales"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        ui.metric_card(
            title="Total Bodegas",
            content=str(analysis["total_bodegas"]),
            description="Bodegas analizadas",
            key="metric_bodegas"
        )
    
    with col2:
        ui.metric_card(
            title="Horas Totales",
            content=f"{analysis['total_hours']:,.1f}h",
            description="Horas abiertas/semana",
            key="metric_hours"
        )
    
    with col3:
        ui.metric_card(
            title="Personal Total",
            content=str(analysis["total_personnel"]),
            description="Personas requeridas",
            key="metric_personnel"
        )
    
    with col4:
        ui.metric_card(
            title="Eficiencia",
            content=f"{analysis['efficiency_ratio']:.1f}h/p",
            description="Horas por persona",
            key="metric_efficiency"
        )

def render_week_selector(weeks: List[str]) -> str:
    """Renderiza selector de semana con diseño moderno"""
    if not weeks:
        st.warning("⚠️ **Advertencia**: No se encontraron valores en la columna 'Semana'.")
        st.stop()
    
    # Usar selectbox nativo de Streamlit ya que shadcn-ui no tiene un componente equivalente directo
    selected_week = st.selectbox(
        "📅 Selecciona la semana",
        weeks,
        index=0,
        help="Elige la semana para analizar"
    )
    
    return selected_week

def render_data_preview(df: pd.DataFrame, title: str, description: str):
    """Renderiza vista previa de datos en una tarjeta"""
    with ui.card(key=f"preview_{title.lower().replace(' ', '_')}"):
        st.subheader(title)
        st.caption(description)
        
        # Mostrar info básica
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Filas", len(df))
        with col2:
            st.metric("Columnas", len(df.columns))
        with col3:
            st.metric("Memoria", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")
        
        # Tabla con scroll
        st.dataframe(df.head(10), use_container_width=True, height=300)

def render_summary_table(summary_df: pd.DataFrame, table_key: str = "summary_table"):
    """Renderiza tabla resumen con componentes modernos"""
    st.markdown("## 📋 Resumen Semanal de Personal")
    
    # Calcular y mostrar total de personas necesarias para la semana
    total_personas_semana = summary_df['Total personas semana'].sum()
    total_horas_semana = summary_df['Total horas abiertas semana'].sum()
    
    # Mostrar métricas importantes antes de la tabla
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="👥 Total Personas Necesarias",
            value=f"{int(total_personas_semana)}",
            help="Total de personas requeridas para todas las bodegas en la semana"
        )
    
    with col2:
        st.metric(
            label="🕒 Total Horas Semanales",
            value=f"{total_horas_semana:.1f}h",
            help="Total de horas de apertura de todas las bodegas"
        )
    
    with col3:
        promedio_horas_persona = total_horas_semana / total_personas_semana if total_personas_semana > 0 else 0
        st.metric(
            label="⏱️ Promedio Horas/Persona",
            value=f"{promedio_horas_persona:.1f}h",
            help="Promedio de horas de trabajo por persona"
        )
    
    # Separador visual
    st.markdown("---")
    
    with ui.card(key=f"{table_key}_card"):
        # Usar el componente table de shadcn-ui
        ui.table(
            data=summary_df,
            maxHeight=400,
            key=table_key
        )

def render_detailed_table(detailed_df: pd.DataFrame):
    """Renderiza tabla detallada con componentes modernos"""
    st.markdown("## 📅 Vista Detallada Diaria")
    
    with ui.card(key="detailed_table_card"):
        # Tabs para organizar la información
        tab_options = ['Todas las columnas', 'Solo horas', 'Solo personal', 'Solo horas/persona']
        selected_tab = ui.tabs(
            options=tab_options,
            default_value='Todas las columnas',
            key="detailed_tabs"
        )
        
        # Filtrar columnas según la tab seleccionada
        if selected_tab == 'Solo horas':
            filtered_df = detailed_df.filter(regex='Bodega|horas$')
        elif selected_tab == 'Solo personal':
            filtered_df = detailed_df.filter(regex='Bodega|personas$')
        elif selected_tab == 'Solo horas/persona':
            filtered_df = detailed_df.filter(regex='Bodega|horas_por_persona$')
        else:
            filtered_df = detailed_df
        
        ui.table(
            data=filtered_df,
            maxHeight=500,
            key="detailed_table"
        )

def render_total_summary(summary_df: pd.DataFrame):
    """Renderiza resumen total con el número de personas necesarias por semana"""
    st.markdown("## 📊 Resumen Total Semanal")
    
    with ui.card(key="total_summary_card"):
        # Calcular totales por semana
        total_hours = summary_df['Total horas abiertas semana'].sum()
        total_people = summary_df['Total personas semana'].sum()
        avg_hours_per_person = total_hours / total_people if total_people > 0 else 0
        
        # Mostrar métricas principales
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label="🕒 Total Horas Semanales",
                value=f"{total_hours:.1f}h"
            )
        
        with col2:
            st.metric(
                label="👥 Total Personas Necesarias",
                value=f"{int(total_people)}"
            )
        
        with col3:
            st.metric(
                label="⏱️ Promedio Horas/Persona",
                value=f"{avg_hours_per_person:.1f}h"
            )
        
        # Información adicional
        st.markdown("---")
        st.markdown("**📋 Detalles del Cálculo:**")
        st.markdown(f"• Cada persona puede trabajar máximo 8 horas diarias")
        st.markdown(f"• Total de bodegas analizadas: {len(summary_df)}")
        st.markdown(f"• Eficiencia promedio: {avg_hours_per_person:.1f} horas por persona")

def render_general_summary(summary_df: pd.DataFrame):
    """Renderiza resumen general con personas necesarias por bodega para toda la semana"""
    st.markdown("## 🏢 Resumen General por Bodega")
    
    with ui.card(key="general_summary_card"):
        # Crear tabla resumen con información clave
        general_summary = summary_df[[
            'Bodega', 
            'Total horas abiertas semana', 
            'Total personas semana',
            'Promedio horas por persona'
        ]].copy()
        
        # Añadir columna de horario recomendado
        general_summary['Horario Recomendado'] = general_summary.apply(
            lambda row: f"8h/día x {int(row['Total personas semana'])} persona(s)" 
            if row['Total personas semana'] <= 1 
            else f"8h/día distribuidas entre {int(row['Total personas semana'])} personas",
            axis=1
        )
        
        # Renombrar columnas para mejor presentación
        general_summary.columns = [
            'Bodega',
            'Horas Totales',
            'Personas Necesarias',
            'Horas/Persona',
            'Horario Recomendado'
        ]
        
        # Mostrar tabla
        ui.table(
            data=general_summary,
            maxHeight=400,
            key="general_summary_table"
        )
        
        # Estadísticas adicionales
        st.markdown("---")
        st.markdown("**📈 Estadísticas Generales:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            max_people_bodega = general_summary.loc[general_summary['Personas Necesarias'].idxmax()]
            st.markdown(f"**Bodega con más personal:** {max_people_bodega['Bodega']} ({int(max_people_bodega['Personas Necesarias'])} personas)")
            
        with col2:
            min_people_bodega = general_summary.loc[general_summary['Personas Necesarias'].idxmin()]
            st.markdown(f"**Bodega con menos personal:** {min_people_bodega['Bodega']} ({int(min_people_bodega['Personas Necesarias'])} personas)")

def render_recommendations(recommendations: List[str]):
    """Renderiza recomendaciones con alertas"""
    if not recommendations:
        return
    
    st.markdown("## 💡 Recomendaciones")
    
    for i, rec in enumerate(recommendations):
        if "⚠️" in rec:
            alert_type = "warning"
        elif "✅" in rec:
            alert_type = "success"
        else:
            alert_type = "info"
        
        # Usar expander para organizar recomendaciones
        with st.expander(f"Recomendación {i+1}"):
            st.write(rec)

def render_shift_division_analysis(shift_analysis: Dict[str, any]):
    """Renderiza el análisis de divisiones de turnos"""
    if not shift_analysis:
        return
    
    st.subheader("⏰ Análisis de División de Turnos")
    
    # Estadísticas principales
    stats = shift_analysis.get("estadisticas", {})
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Bodegas con Divisiones",
            f"{stats.get('bodegas_con_divisiones', 0)}/{stats.get('total_bodegas', 0)}",
            f"{stats.get('porcentaje_con_divisiones', 0)}%"
        )
    
    with col2:
        st.metric(
            "Total Turnos Divididos",
            stats.get('total_turnos_divididos', 0)
        )
    
    with col3:
        max_hours = stats.get('horas_maximas', {})
        st.metric(
            "Horas Máx. Promedio",
            f"{max_hours.get('promedio', 0)}h",
            f"Máx: {max_hours.get('maximo', 0)}h"
        )
    
    with col4:
        st.metric(
            "Bodegas >8h",
            max_hours.get('bodegas_exceden_8h', 0),
            "⚠️" if max_hours.get('bodegas_exceden_8h', 0) > 0 else "✅"
        )
    
    # Días problemáticos
    problematic_days = stats.get('dias_problematicos', {})
    if problematic_days:
        st.subheader("📅 Días con Más Divisiones")
        
        # Crear gráfico de barras simple
        days_df = pd.DataFrame([
            {"Día": day, "Divisiones": count} 
            for day, count in problematic_days.items()
        ])
        
        st.bar_chart(days_df.set_index("Día"))
    
    # Top bodegas con divisiones
    top_bodegas = shift_analysis.get("top_bodegas_divisiones", [])
    if top_bodegas:
        st.subheader("🏢 Bodegas con Más Divisiones")
        
        top_df = pd.DataFrame(top_bodegas)
        if not top_df.empty:
            st.dataframe(
                top_df,
                use_container_width=True,
                hide_index=True
            )
    
    # Recomendaciones específicas
    recommendations = shift_analysis.get("recomendaciones", [])
    if recommendations:
        st.subheader("💡 Recomendaciones de División de Turnos")
        
        for rec in recommendations:
            priority_color = {
                "Alta": "🔴",
                "Media": "🟡",
                "Baja": "🟢"
            }.get(rec.get("prioridad", "Media"), "🟡")
            
            with st.expander(f"{priority_color} {rec.get('tipo', 'Recomendación')}"):
                st.write(f"**Descripción:** {rec.get('descripcion', '')}")
                st.write(f"**Acción recomendada:** {rec.get('accion', '')}")
                st.write(f"**Prioridad:** {rec.get('prioridad', 'Media')}")

def render_download_section(summary_df: pd.DataFrame, detailed_df: pd.DataFrame, selected_week: str):
    """Renderiza sección de descarga con botones modernos"""
    st.markdown("## 💾 Descargar Resultados")
    
    # Crear archivos Excel en memoria
    def create_excel_file(dataframes_dict: dict) -> bytes:
        """Crea archivo Excel con múltiples hojas"""
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
            for sheet_name, df in dataframes_dict.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)
                
                # Formatear Excel
                workbook = writer.book
                worksheet = writer.sheets[sheet_name]
                
                # Formato para encabezados
                header_format = workbook.add_format({
                    'bold': True,
                    'text_wrap': True,
                    'valign': 'top',
                    'fg_color': '#667eea',
                    'font_color': 'white',
                    'border': 1
                })
                
                # Aplicar formato a encabezados
                for col_num, value in enumerate(df.columns.values):
                    worksheet.write(0, col_num, value, header_format)
                    
                # Ajustar ancho de columnas
                for i, col in enumerate(df.columns):
                    max_length = max(
                        df[col].astype(str).map(len).max(),
                        len(str(col))
                    ) + 2
                    worksheet.set_column(i, i, min(max_length, 50))
        
        return excel_buffer.getvalue()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Excel con resumen solamente
        excel_summary = create_excel_file({"Resumen": summary_df})
        st.download_button(
            label="📊 Descargar Resumen Excel",
            data=excel_summary,
            file_name=f"resumen_personal_{selected_week.replace('/', '_').replace(' ', '_')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    
    with col2:
        # Excel con detalle solamente
        excel_detailed = create_excel_file({"Detalle": detailed_df})
        st.download_button(
            label="📋 Descargar Detalle Excel",
            data=excel_detailed,
            file_name=f"detalle_personal_{selected_week.replace('/', '_').replace(' ', '_')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    
    with col3:
        # Excel completo con ambas hojas
        excel_complete = create_excel_file({
            "Resumen": summary_df,
            "Detalle": detailed_df
        })
        st.download_button(
            label="📦 Descargar Completo Excel",
            data=excel_complete,
            file_name=f"reporte_completo_{selected_week.replace('/', '_').replace(' ', '_')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

def render_loading_state(message: str = "Procesando datos..."):
    """Renderiza estado de carga"""
    with st.spinner(message):
        # Placeholder para animación de carga
        progress_bar = st.progress(0)
        for i in range(100):
            progress_bar.progress(i + 1)
        progress_bar.empty()

def render_error_state(error_message: str, suggestions: List[str] = None):
    """Renderiza estado de error con sugerencias"""
    st.error(f"❌ **Error**: {error_message}")
    
    if suggestions:
        st.markdown("**Posibles soluciones:**")
        for suggestion in suggestions:
            st.write(f"• {suggestion}")

def render_success_state(message: str):
    """Renderiza estado de éxito"""
    st.success(f"✅ **Éxito**: {message}")

def render_info_panels():
    """Renderiza paneles informativos laterales"""
    with st.sidebar:
        st.markdown("---")
        
        # Panel de ayuda
        with st.expander("❓ Ayuda"):
            st.markdown("""
            **Pasos para usar la aplicación:**
            
            1. 📂 Sube tu archivo Excel
            2. ⚙️ Ajusta configuración si es necesario  
            3. 📅 Selecciona la semana a analizar
            4. 📊 Revisa métricas y gráficos
            5. 💾 Descarga los resultados
            
            **Formatos de horario soportados:**
            - `09:00-17:30` (hora completa)
            - `9-17` (hora simple)
            - `Cerrado` (sin horario)
            """)
        
        # Panel de configuración avanzada
        with st.expander("🔧 Configuración Avanzada"):
            show_debug = st.checkbox("Mostrar información de debug", False)
            auto_refresh = st.checkbox("Auto-actualizar gráficos", True)
            
            if show_debug:
                st.write("Debug habilitado")
            
            return {"show_debug": show_debug, "auto_refresh": auto_refresh}
    
    return {"show_debug": False, "auto_refresh": True}

def apply_custom_css():
    """Aplica CSS personalizado para mejorar la apariencia"""
    st.markdown("""
    <style>
    /* Mejorar apariencia de métricas */
    .metric-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 1rem;
        color: white;
        margin: 0.5rem 0;
    }
    
    /* Estilo para tablas */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
    }
    
    /* Mejorar botones de descarga */
    .stDownloadButton > button {
        width: 100%;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
        background: linear-gradient(to bottom, #ffffff, #f9fafb);
        transition: all 0.2s;
    }
    
    .stDownloadButton > button:hover {
        background: linear-gradient(to bottom, #f9fafb, #f3f4f6);
        border-color: #d1d5db;
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    /* Estilo para alertas */
    .alert-success {
        background-color: #ecfdf5;
        border-color: #d1fae5;
        color: #065f46;
    }
    
    .alert-warning {
        background-color: #fffbeb;
        border-color: #fed7aa;
        color: #92400e;
    }
    
    .alert-error {
        background-color: #fef2f2;
        border-color: #fecaca;
        color: #991b1b;
    }
    
    /* Animaciones suaves */
    .stCard {
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .stCard:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
    }
    
    /* Mejorar sidebar */
    .css-1d391kg {
        background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
    }
    
    /* Estilo para progress bars */
    .stProgress .st-bo {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    </style>
    """, unsafe_allow_html=True)

class ThemeManager:
    """Gestor de temas para la aplicación"""
    
    @staticmethod
    def get_chart_colors():
        """Retorna colores consistentes para gráficos"""
        return {
            "primary": "#667eea",
            "secondary": "#764ba2", 
            "accent": "#f093fb",
            "success": "#4ade80",
            "warning": "#fbbf24",
            "error": "#f87171",
            "info": "#60a5fa"
        }
    
    @staticmethod
    def get_color_scales():
        """Retorna escalas de colores para visualizaciones"""
        return {
            "viridis": ["#440154", "#31688e", "#35b779", "#fde725"],
            "plasma": ["#0d0887", "#7e03a8", "#cc4778", "#f89441", "#f0f921"],
            "custom": ["#667eea", "#764ba2", "#f093fb", "#4ade80"]
        }

def render_floating_help():
    """Renderiza botón de ayuda flotante"""
    help_html = """
    <div style="
        position: fixed;
        bottom: 20px;
        right: 20px;
        z-index: 999;
        background: #667eea;
        color: white;
        border-radius: 50%;
        width: 60px;
        height: 60px;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        font-size: 24px;
        transition: all 0.3s ease;
    " onclick="document.getElementById('help-dialog').style.display='block'">
        ❓
    </div>
    
    <div id="help-dialog" style="
        display: none;
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.5);
        z-index: 1000;
    " onclick="this.style.display='none'">
        <div style="
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: white;
            padding: 2rem;
            border-radius: 12px;
            max-width: 500px;
            width: 90%;
        " onclick="event.stopPropagation()">
            <h3>🔍 Guía Rápida</h3>
            <p><strong>1. Cargar archivo:</strong> Sube tu Excel con horarios de bodegas</p>
            <p><strong>2. Configurar:</strong> Ajusta horas máximas por persona</p>
            <p><strong>3. Seleccionar:</strong> Elige la semana a analizar</p>
            <p><strong>4. Analizar:</strong> Revisa métricas y recomendaciones</p>
            <p><strong>5. Exportar:</strong> Descarga los resultados</p>
            <button onclick="document.getElementById('help-dialog').style.display='none'" 
                    style="margin-top: 1rem; padding: 0.5rem 1rem; background: #667eea; color: white; border: none; border-radius: 6px; cursor: pointer;">
                Cerrar
            </button>
        </div>
    </div>
    """
    
    st.markdown(help_html, unsafe_allow_html=True)