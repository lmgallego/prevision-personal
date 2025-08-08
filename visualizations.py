"""
Módulo de visualizaciones avanzadas con Plotly y componentes modernos
"""

import streamlit as st
import streamlit_shadcn_ui as ui
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Dict, Any
from config import CONFIG
from ui_components import ThemeManager

class ModernChartBuilder:
    """Constructor de gráficos modernos con tema consistente"""
    
    def __init__(self):
        self.theme = ThemeManager()
        self.colors = self.theme.get_chart_colors()
        self.color_scales = self.theme.get_color_scales()
    
    def get_modern_layout(self, title: str, height: int = CONFIG.chart_height) -> Dict:
        """Retorna layout moderno consistente para gráficos"""
        return {
            'title': {
                'text': title,
                'font': {'size': 20, 'family': 'Inter, sans-serif', 'color': '#1f2937'},
                'x': 0.5,
                'xanchor': 'center'
            },
            'height': height,
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'font': {'family': 'Inter, sans-serif', 'color': '#374151'},
            'margin': {'l': 60, 'r': 60, 't': 80, 'b': 60},
            'showlegend': True,
            'legend': {
                'orientation': 'h',
                'yanchor': 'bottom',
                'y': -0.2,
                'xanchor': 'center',
                'x': 0.5
            }
        }
    
    def create_hours_bar_chart(self, summary_df: pd.DataFrame) -> go.Figure:
        """Crea gráfico de barras moderno para horas abiertas"""
        
        fig = px.bar(
            summary_df,
            x="Bodega",
            y="Total horas abiertas semana",
            title="📊 Horas Abiertas por Bodega",
            color="Total horas abiertas semana",
            color_continuous_scale=self.color_scales["custom"],
            text="Total horas abiertas semana"
        )
        
        # Personalizar apariencia
        fig.update_traces(
            texttemplate='%{text:.1f}h',
            textposition='outside',
            marker_line_color='rgba(255,255,255,0.6)',
            marker_line_width=1,
            hovertemplate='<b>%{x}</b><br>Horas: %{y:.1f}h<extra></extra>'
        )
        
        fig.update_xaxes(
            tickangle=45,
            title_font_size=14,
            tickfont_size=12,
            showgrid=False
        )
        
        fig.update_yaxes(
            title="Horas Abiertas (h)",
            title_font_size=14,
            tickfont_size=12,
            showgrid=True,
            gridcolor='rgba(0,0,0,0.1)'
        )
        
        fig.update_layout(self.get_modern_layout("📊 Horas Abiertas por Bodega"))
        
        return fig
    
    def create_personnel_bar_chart(self, summary_df: pd.DataFrame) -> go.Figure:
        """Crea gráfico de barras para personal requerido"""
        
        fig = px.bar(
            summary_df,
            x="Bodega",
            y="Total personas semana",
            title="👥 Personal Requerido por Bodega",
            color="Total personas semana",
            color_continuous_scale=self.color_scales["plasma"],
            text="Total personas semana"
        )
        
        fig.update_traces(
            texttemplate='%{text}',
            textposition='outside',
            marker_line_color='rgba(255,255,255,0.6)',
            marker_line_width=1,
            hovertemplate='<b>%{x}</b><br>Personal: %{y}<extra></extra>'
        )
        
        fig.update_xaxes(
            tickangle=45,
            title_font_size=14,
            tickfont_size=12,
            showgrid=False
        )
        
        fig.update_yaxes(
            title="Personas Requeridas",
            title_font_size=14,
            tickfont_size=12,
            showgrid=True,
            gridcolor='rgba(0,0,0,0.1)'
        )
        
        fig.update_layout(self.get_modern_layout("👥 Personal Requerido por Bodega"))
        
        return fig
    
    def create_efficiency_scatter(self, summary_df: pd.DataFrame) -> go.Figure:
        """Crea gráfico de dispersión para análisis de eficiencia"""
        
        fig = px.scatter(
            summary_df,
            x="Total horas abiertas semana",
            y="Total personas semana",
            size="Promedio horas por persona",
            color="Promedio horas por persona",
            hover_name="Bodega",
            title="⚡ Análisis de Eficiencia: Horas vs Personal",
            color_continuous_scale=self.color_scales["viridis"],
            size_max=30
        )
        
        # Añadir línea de tendencia
        from scipy import stats
        x_vals = summary_df["Total horas abiertas semana"]
        y_vals = summary_df["Total personas semana"]
        slope, intercept, r_value, p_value, std_err = stats.linregress(x_vals, y_vals)
        
        trend_line = slope * x_vals + intercept
        fig.add_trace(
            go.Scatter(
                x=x_vals,
                y=trend_line,
                mode='lines',
                name=f'Tendencia (R²={r_value**2:.3f})',
                line=dict(color=self.colors["error"], width=2, dash='dash')
            )
        )
        
        fig.update_traces(
            hovertemplate='<b>%{hovertext}</b><br>' +
                         'Horas: %{x:.1f}h<br>' +
                         'Personal: %{y}<br>' +
                         'Horas/Persona: %{marker.size:.1f}h<extra></extra>'
        )
        
        fig.update_layout(self.get_modern_layout("⚡ Análisis de Eficiencia"))
        
        return fig
    
    def create_heatmap(self, calc_df: pd.DataFrame, day_cols: List[str]) -> go.Figure:
        """Crea mapa de calor avanzado para personal diario"""
        
        # Preparar datos para heatmap
        heatmap_data = []
        for _, row in calc_df.iterrows():
            bodega = row["Bodega"]
            for day in day_cols:
                personnel_col = f"{day} personas"
                hours_col = f"{day} horas"
                if personnel_col in calc_df.columns:
                    personnel = row[personnel_col]
                    hours = row.get(hours_col, 0)
                    heatmap_data.append({
                        "Bodega": bodega,
                        "Día": day,
                        "Personas": personnel,
                        "Horas": hours,
                        "Intensidad": personnel * hours  # Métrica combinada
                    })
        
        if not heatmap_data:
            return go.Figure()
        
        heatmap_df = pd.DataFrame(heatmap_data)
        heatmap_pivot = heatmap_df.pivot(index="Bodega", columns="Día", values="Personas")
        
        # Crear heatmap con anotaciones
        fig = go.Figure(data=go.Heatmap(
            z=heatmap_pivot.values,
            x=heatmap_pivot.columns,
            y=heatmap_pivot.index,
            colorscale=self.color_scales["custom"],
            showscale=True,
            colorbar=dict(
                title="Personal Requerido",
                tickmode="linear",
                tick0=0,
                dtick=1
            ),
            hoverongaps=False,
            hovertemplate='<b>%{y}</b><br>%{x}: %{z} personas<extra></extra>'
        ))
        
        # Añadir anotaciones de texto
        for i, bodega in enumerate(heatmap_pivot.index):
            for j, day in enumerate(heatmap_pivot.columns):
                value = heatmap_pivot.iloc[i, j]
                if not pd.isna(value):
                    fig.add_annotation(
                        x=j, y=i,
                        text=str(int(value)) if value > 0 else "",
                        showarrow=False,
                        font=dict(color="white" if value > heatmap_pivot.values.max()/2 else "black", size=12)
                    )
        
        fig.update_layout(
            self.get_modern_layout("🔥 Mapa de Calor - Personal Diario", CONFIG.heatmap_height)
        )
        
        fig.update_xaxes(title="Día de la Semana", side="bottom")
        fig.update_yaxes(title="Bodega")
        
        return fig
    
    def create_distribution_pie(self, calc_df: pd.DataFrame, day_cols: List[str]) -> go.Figure:
        """Crea gráfico de torta para distribución diaria"""
        
        daily_totals = []
        for day in day_cols:
            personnel_col = f"{day} personas"
            if personnel_col in calc_df.columns:
                total = calc_df[personnel_col].sum()
                if total > 0:
                    daily_totals.append({"Día": day, "Total Personas": total})
        
        if not daily_totals:
            return go.Figure()
        
        daily_df = pd.DataFrame(daily_totals)
        
        fig = go.Figure(data=[go.Pie(
            labels=daily_df["Día"],
            values=daily_df["Total Personas"],
            hole=0.4,  # Donut style
            marker_colors=self.color_scales["custom"],
            textinfo='label+percent+value',
            texttemplate='%{label}<br>%{value} personas<br>(%{percent})',
            hovertemplate='<b>%{label}</b><br>Personal: %{value}<br>Porcentaje: %{percent}<extra></extra>'
        )])
        
        # Añadir total en el centro
        total_personnel = daily_df["Total Personas"].sum()
        fig.add_annotation(
            text=f"<b>Total<br>{total_personnel}</b><br>personas",
            x=0.5, y=0.5,
            font_size=16,
            showarrow=False,
            font_color=self.colors["primary"]
        )
        
        fig.update_layout(
            self.get_modern_layout("🥧 Distribución de Personal por Día"),
            showlegend=True,
            legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.05)
        )
        
        return fig
    
    def create_workload_comparison(self, summary_df: pd.DataFrame) -> go.Figure:
        """Crea gráfico comparativo de carga de trabajo"""
        
        # Crear subplot con barras agrupadas
        fig = make_subplots(
            rows=1, cols=1,
            specs=[[{"secondary_y": True}]]
        )
        
        # Barras para horas
        fig.add_trace(
            go.Bar(
                name="Horas Abiertas",
                x=summary_df["Bodega"],
                y=summary_df["Total horas abiertas semana"],
                marker_color=self.colors["primary"],
                opacity=0.8,
                yaxis="y"
            )
        )
        
        # Línea para personal
        fig.add_trace(
            go.Scatter(
                name="Personal Requerido",
                x=summary_df["Bodega"],
                y=summary_df["Total personas semana"],
                mode="lines+markers",
                marker_color=self.colors["error"],
                line=dict(width=3),
                yaxis="y2"
            )
        )
        
        # Configurar ejes
        fig.update_xaxes(title_text="Bodega", tickangle=45)
        fig.update_yaxes(title_text="Horas Abiertas", secondary_y=False)
        fig.update_yaxes(title_text="Personal Requerido", secondary_y=True)
        
        fig.update_layout(
            self.get_modern_layout("📈 Comparativa: Horas vs Personal"),
            hovermode='x unified'
        )
        
        return fig

def render_modern_visualizations(summary_df: pd.DataFrame, calc_df: pd.DataFrame, day_cols: List[str]):
    """Renderiza todas las visualizaciones modernas"""
    
    chart_builder = ModernChartBuilder()
    
    st.markdown("## 📊 Análisis Visual")
    
    # Tabs para organizar visualizaciones
    viz_tabs = ui.tabs(
        options=["📊 Barras", "⚡ Eficiencia", "🔥 Mapa Calor", "🥧 Distribución", "📈 Comparativa"],
        default_value="📊 Barras",
        key="viz_tabs"
    )
    
    if viz_tabs == "📊 Barras":
        col1, col2 = st.columns(2)
        
        with col1:
            with ui.card(key="hours_chart_card"):
                fig_hours = chart_builder.create_hours_bar_chart(summary_df)
                st.plotly_chart(fig_hours, use_container_width=True, key="hours_chart")
        
        with col2:
            with ui.card(key="personnel_chart_card"):
                fig_personnel = chart_builder.create_personnel_bar_chart(summary_df)
                st.plotly_chart(fig_personnel, use_container_width=True, key="personnel_chart")
    
    elif viz_tabs == "⚡ Eficiencia":
        with ui.card(key="efficiency_chart_card"):
            fig_efficiency = chart_builder.create_efficiency_scatter(summary_df)
            st.plotly_chart(fig_efficiency, use_container_width=True, key="efficiency_chart")
            
            # Información adicional sobre eficiencia
            avg_efficiency = summary_df["Promedio horas por persona"].mean()
            if avg_efficiency > 7:
                st.success(f"✅ Eficiencia promedio excelente: {avg_efficiency:.1f} horas/persona")
            elif avg_efficiency > 5:
                st.info(f"ℹ️ Eficiencia promedio aceptable: {avg_efficiency:.1f} horas/persona")
            else:
                st.warning(f"⚠️ Eficiencia promedio baja: {avg_efficiency:.1f} horas/persona")
    
    elif viz_tabs == "🔥 Mapa Calor":
        with ui.card(key="heatmap_card"):
            fig_heatmap = chart_builder.create_heatmap(calc_df, day_cols)
            if fig_heatmap.data:
                st.plotly_chart(fig_heatmap, use_container_width=True, key="heatmap_chart")
            else:
                st.info("No hay suficientes datos para generar el mapa de calor.")
    
    elif viz_tabs == "🥧 Distribución":
        col1, col2 = st.columns([2, 1])
        
        with col1:
            with ui.card(key="pie_chart_card"):
                fig_pie = chart_builder.create_distribution_pie(calc_df, day_cols)
                if fig_pie.data:
                    st.plotly_chart(fig_pie, use_container_width=True, key="pie_chart")
                else:
                    st.info("No hay datos para la distribución por día.")
        
        with col2:
            # Estadísticas adicionales
            st.markdown("### 📈 Estadísticas")
            day_stats = []
            for day in day_cols:
                personnel_col = f"{day} personas"
                if personnel_col in calc_df.columns:
                    total = calc_df[personnel_col].sum()
                    day_stats.append({"Día": day, "Personal": total})
            
            if day_stats:
                stats_df = pd.DataFrame(day_stats)
                max_day = stats_df.loc[stats_df["Personal"].idxmax()]
                min_day = stats_df.loc[stats_df["Personal"].idxmin()]
                
                st.metric("Día con más personal", max_day["Día"], int(max_day["Personal"]))
                st.metric("Día con menos personal", min_day["Día"], int(min_day["Personal"]))
                st.metric("Diferencia", "", int(max_day["Personal"] - min_day["Personal"]))
    
    elif viz_tabs == "📈 Comparativa":
        with ui.card(key="comparison_chart_card"):
            fig_comparison = chart_builder.create_workload_comparison(summary_df)
            st.plotly_chart(fig_comparison, use_container_width=True, key="comparison_chart")
            
            # Análisis de correlación
            correlation = summary_df["Total horas abiertas semana"].corr(summary_df["Total personas semana"])
            st.markdown(f"**Correlación Horas-Personal:** {correlation:.3f}")
            
            if correlation > 0.8:
                st.success("✅ Correlación muy alta - Distribución eficiente")
            elif correlation > 0.6:
                st.info("ℹ️ Correlación moderada - Distribución aceptable")
            else:
                st.warning("⚠️ Correlación baja - Revisar distribución")

def create_advanced_analytics_dashboard(summary_df: pd.DataFrame, calc_df: pd.DataFrame):
    """Crea dashboard avanzado de analytics"""
    
    st.markdown("## 🎯 Analytics Avanzado")
    
    # KPIs principales en cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_efficiency = summary_df["Total horas abiertas semana"].sum() / summary_df["Total personas semana"].sum()
        ui.metric_card(
            title="Eficiencia Global",
            content=f"{total_efficiency:.1f}h/p",
            description="Horas por persona",
            key="efficiency_kpi"
        )
    
    with col2:
        peak_demand = summary_df["Total personas semana"].max()
        ui.metric_card(
            title="Demanda Pico",
            content=str(peak_demand),
            description="Máximo personal/bodega",
            key="peak_kpi"
        )
    
    with col3:
        coverage = len(summary_df[summary_df["Total personas semana"] > 0])
        ui.metric_card(
            title="Cobertura",
            content=f"{coverage}/{len(summary_df)}",
            description="Bodegas activas",
            key="coverage_kpi"
        )
    
    with col4:
        avg_utilization = summary_df["Promedio horas por persona"].mean()
        ui.metric_card(
            title="Utilización Media",
            content=f"{avg_utilization:.1f}h",
            description="Promedio horas/persona",
            key="utilization_kpi"
        )

def export_charts_to_html(summary_df: pd.DataFrame, calc_df: pd.DataFrame, day_cols: List[str]) -> str:
    """Exporta todos los gráficos a HTML para descarga"""
    
    chart_builder = ModernChartBuilder()
    
    # Crear todos los gráficos
    charts = {
        "hours": chart_builder.create_hours_bar_chart(summary_df),
        "personnel": chart_builder.create_personnel_bar_chart(summary_df),
        "efficiency": chart_builder.create_efficiency_scatter(summary_df),
        "heatmap": chart_builder.create_heatmap(calc_df, day_cols),
        "distribution": chart_builder.create_distribution_pie(calc_df, day_cols),
        "comparison": chart_builder.create_workload_comparison(summary_df)
    }
    
    # Combinar en HTML
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Reporte de Personal - Gráficos</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>
            body {{ font-family: Inter, sans-serif; margin: 20px; }}
            .chart-container {{ margin: 30px 0; page-break-inside: avoid; }}
            h1, h2 {{ color: #1f2937; }}
            .summary {{ background: #f8fafc; padding: 15px; border-radius: 8px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <h1>📊 Reporte de Personal por Bodega</h1>
        <div class="summary">
            <h3>Resumen Ejecutivo</h3>
            <p>Total de bodegas analizadas: {total_bodegas}</p>
            <p>Total de horas abiertas: {total_hours:.1f}h</p>
            <p>Total de personal requerido: {total_personnel}</p>
            <p>Eficiencia promedio: {avg_efficiency:.1f}h/persona</p>
        </div>
    """.format(
        total_bodegas=len(summary_df),
        total_hours=summary_df["Total horas abiertas semana"].sum(),
        total_personnel=summary_df["Total personas semana"].sum(),
        avg_efficiency=summary_df["Promedio horas por persona"].mean()
    )
    
    # Añadir cada gráfico
    for title, fig in charts.items():
        if fig.data:
            html_content += f'<div class="chart-container"><div id="{title}"></div></div>'
    
    html_content += """
        <script>
    """
    
    # Añadir scripts de los gráficos
    for title, fig in charts.items():
        if fig.data:
            try:
                # Usar el método to_json() de Plotly para serialización correcta
                fig_json = fig.to_json()
                html_content += f"var fig_{title} = {fig_json};\n"
                html_content += f"Plotly.newPlot('{title}', fig_{title}.data, fig_{title}.layout);\n"
            except Exception as e:
                print(f"Error al serializar gráfico {title}: {e}")
                continue
    
    html_content += """
        </script>
    </body>
    </html>
    """
    
    return html_content

def render_interactive_filters(summary_df: pd.DataFrame, calc_df: pd.DataFrame):
    """Renderiza filtros interactivos para las visualizaciones"""
    
    st.markdown("### 🔍 Filtros Interactivos")
    
    # Solo filtro por bodegas específicas
    selected_bodegas = st.multiselect(
        "Seleccionar bodegas",
        options=summary_df["Bodega"].tolist(),
        default=summary_df["Bodega"].tolist(),
        help="Selecciona las bodegas que deseas incluir en el análisis"
    )
    
    # Aplicar filtro solo por bodegas
    filtered_df = summary_df[
        summary_df["Bodega"].isin(selected_bodegas)
    ]
    
    # Mostrar información del filtro y totales
    if len(filtered_df) != len(summary_df):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.info(f"Mostrando {len(filtered_df)} de {len(summary_df)} bodegas")
        
        with col2:
            # Calcular total de personas para las bodegas filtradas
            total_personas_filtradas = filtered_df['Total personas semana'].sum()
            st.metric(
                label="👥 Total Personas (Filtrado)",
                value=f"{int(total_personas_filtradas)}",
                delta=f"{int(total_personas_filtradas - summary_df['Total personas semana'].sum())}"
            )
    
    return filtered_df

def create_trend_analysis(historical_data: pd.DataFrame = None):
    """Crea análisis de tendencias si hay datos históricos"""
    
    if historical_data is None:
        st.info("📈 Para análisis de tendencias, proporcione datos históricos de múltiples semanas")
        return
    
    st.markdown("### 📈 Análisis de Tendencias")
    
    # Placeholder para análisis de tendencias futuro
    # Esto se implementaría con datos de múltiples semanas
    with ui.card(key="trend_analysis_card"):
        st.markdown("""
        **Análisis de tendencias disponible con datos históricos:**
        - Evolución del personal requerido por semana
        - Patrones estacionales de demanda
        - Predicciones de necesidades futuras
        - Optimización de recursos a largo plazo
        """)

def render_benchmark_comparison():
    """Renderiza comparación con benchmarks de la industria"""
    
    st.markdown("### 🎯 Benchmarks de la Industria")
    
    # Benchmarks típicos de la industria vinícola
    industry_benchmarks = {
        "Horas promedio por persona": {"valor": 7.5, "rango": "7-8h"},
        "Personal por bodega pequeña": {"valor": 3, "rango": "2-4 personas"},
        "Personal por bodega mediana": {"valor": 8, "rango": "6-10 personas"},
        "Personal por bodega grande": {"valor": 15, "rango": "12-20 personas"},
        "Eficiencia óptima": {"valor": 7.2, "rango": "7-7.5h/persona"}
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        with ui.card(key="benchmarks_card"):
            st.markdown("**Benchmarks de Referencia:**")
            for metric, data in industry_benchmarks.items():
                st.metric(
                    label=metric,
                    value=data["valor"],
                    help=f"Rango típico: {data['rango']}"
                )
    
    with col2:
        st.markdown("**Interpretación:**")
        st.write("• **Verde**: Dentro del rango óptimo")
        st.write("• **Amarillo**: Ligeramente fuera del rango")
        st.write("• **Rojo**: Significativamente fuera del rango")
        st.write("• Los benchmarks son referenciales y pueden variar según el tipo de operación")

def create_executive_summary_chart(analysis: Dict[str, Any]) -> go.Figure:
    """Crea gráfico resumen ejecutivo"""
    
    # Crear gráfico de gauge para eficiencia
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = analysis["efficiency_ratio"],
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Eficiencia Global (h/persona)"},
        delta = {'reference': 7.5, 'increasing': {'color': "green"}, 'decreasing': {'color': "red"}},
        gauge = {
            'axis': {'range': [None, 10]},
            'bar': {'color': "#667eea"},
            'steps': [
                {'range': [0, 5], 'color': "#fecaca"},
                {'range': [5, 7], 'color': "#fed7aa"},
                {'range': [7, 8], 'color': "#d1fae5"},
                {'range': [8, 10], 'color': "#a7f3d0"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 7.5
            }
        }
    ))
    
    fig.update_layout(
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        font={'color': "#374151", 'family': "Inter, sans-serif"}
    )
    
    return fig