"""
Utilidades y funciones auxiliares para la aplicación
"""

import logging
import os
import json
import hashlib
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
import pandas as pd
import streamlit as st
from pathlib import Path

# Configuración de logging
def setup_logging(log_level: str = "INFO", log_file: str = "logs/app.log"):
    """Configura el sistema de logging"""
    
    # Crear directorio de logs si no existe
    log_dir = Path(log_file).parent
    log_dir.mkdir(exist_ok=True)
    
    # Configurar formato
    log_format = "%(asctime)s | %(levelname)s | %(message)s"
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

logger = setup_logging()

# Utilidades de cache
class CacheManager:
    """Gestor de caché para optimizar rendimiento"""
    
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self._cache = {}
        self._access_times = {}
    
    def _generate_key(self, data: Any) -> str:
        """Genera clave única para los datos"""
        if isinstance(data, pd.DataFrame):
            # Hash basado en shape y primeras/últimas filas
            content = f"{data.shape}_{data.head(2).to_string()}_{data.tail(2).to_string()}"
        else:
            content = str(data)
        
        return hashlib.md5(content.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Obtiene valor del caché"""
        if key in self._cache:
            self._access_times[key] = datetime.now()
            logger.debug(f"Cache hit for key: {key[:10]}...")
            return self._cache[key]
        
        logger.debug(f"Cache miss for key: {key[:10]}...")
        return None
    
    def set(self, key: str, value: Any):
        """Establece valor en el caché"""
        # Limpiar caché si está lleno
        if len(self._cache) >= self.max_size:
            self._evict_oldest()
        
        self._cache[key] = value
        self._access_times[key] = datetime.now()
        logger.debug(f"Cached value for key: {key[:10]}...")
    
    def _evict_oldest(self):
        """Elimina el elemento más antiguo del caché"""
        if not self._access_times:
            return
        
        oldest_key = min(self._access_times.keys(), key=lambda k: self._access_times[k])
        del self._cache[oldest_key]
        del self._access_times[oldest_key]
        logger.debug(f"Evicted oldest cache entry: {oldest_key[:10]}...")
    
    def clear(self):
        """Limpia todo el caché"""
        self._cache.clear()
        self._access_times.clear()
        logger.info("Cache cleared")

# Instancia global del gestor de caché
cache_manager = CacheManager()

# Decorador para cachear funciones
def cached_function(func):
    """Decorador para cachear resultados de funciones"""
    def wrapper(*args, **kwargs):
        # Generar clave basada en argumentos
        key_data = f"{func.__name__}_{str(args)}_{str(kwargs)}"
        cache_key = hashlib.md5(key_data.encode()).hexdigest()
        
        # Intentar obtener del caché
        cached_result = cache_manager.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        # Ejecutar función y cachear resultado
        result = func(*args, **kwargs)
        cache_manager.set(cache_key, result)
        
        return result
    
    return wrapper

# Utilidades de validación
class DataValidationUtils:
    """Utilidades para validación de datos"""
    
    @staticmethod
    def is_valid_time_format(time_str: str) -> bool:
        """Valida si una cadena tiene formato de hora válido"""
        if not isinstance(time_str, str):
            return False
        
        import re
        patterns = [
            r'^\d{1,2}:\d{2}-\d{1,2}:\d{2}$',  # HH:MM-HH:MM
            r'^\d{1,2}-\d{1,2}$',              # HH-HH
            r'^cerrado$',                       # Cerrado
            r'^closed$'                         # Closed
        ]
        
        return any(re.match(pattern, time_str.lower().strip()) for pattern in patterns)
    
    @staticmethod
    def validate_dataframe_structure(df: pd.DataFrame, required_cols: List[str]) -> Dict[str, Any]:
        """Valida la estructura de un DataFrame"""
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "info": {}
        }
        
        # Verificar columnas requeridas
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            validation_result["is_valid"] = False
            validation_result["errors"].append(f"Faltan columnas requeridas: {missing_cols}")
        
        # Verificar datos vacíos
        empty_rows = df.isnull().all(axis=1).sum()
        if empty_rows > 0:
            validation_result["warnings"].append(f"Se encontraron {empty_rows} filas completamente vacías")
        
        # Información general
        validation_result["info"] = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "memory_usage_kb": df.memory_usage(deep=True).sum() / 1024,
            "duplicate_rows": df.duplicated().sum()
        }
        
        return validation_result
    
    @staticmethod
    def sanitize_column_names(df: pd.DataFrame) -> pd.DataFrame:
        """Limpia y estandariza nombres de columnas"""
        cleaned_df = df.copy()
        
        # Limpiar nombres de columnas
        cleaned_df.columns = [
            str(col).strip()                    # Quitar espacios
            .replace('\n', ' ')                 # Reemplazar saltos de línea
            .replace('\t', ' ')                 # Reemplazar tabs
            .replace('  ', ' ')                 # Espacios dobles a simple
            for col in cleaned_df.columns
        ]
        
        return cleaned_df

# Utilidades de exportación
class ExportUtils:
    """Utilidades para exportación de datos"""
    
    @staticmethod
    def create_excel_with_formatting(dataframes: Dict[str, pd.DataFrame], filename: str) -> bytes:
        """Crea archivo Excel con formato profesional"""
        from io import BytesIO
        import xlsxwriter
        
        output = BytesIO()
        
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            workbook = writer.book
            
            # Formatos
            header_format = workbook.add_format({
                'bold': True,
                'text_wrap': True,
                'valign': 'top',
                'fg_color': '#667eea',
                'font_color': 'white',
                'border': 1
            })
            
            data_format = workbook.add_format({
                'border': 1,
                'align': 'center'
            })
            
            number_format = workbook.add_format({
                'border': 1,
                'align': 'center',
                'num_format': '0.00'
            })
            
            # Escribir cada DataFrame
            for sheet_name, df in dataframes.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)
                worksheet = writer.sheets[sheet_name]
                
                # Aplicar formato a encabezados
                for col_num, value in enumerate(df.columns.values):
                    worksheet.write(0, col_num, value, header_format)
                
                # Ajustar ancho de columnas
                for i, col in enumerate(df.columns):
                    column_width = max(df[col].astype(str).str.len().max(), len(col)) + 2
                    worksheet.set_column(i, i, min(column_width, 50))
                
                # Aplicar formato a datos numéricos
                for row_num in range(1, len(df) + 1):
                    for col_num, value in enumerate(df.iloc[row_num - 1]):
                        if isinstance(value, (int, float)) and not pd.isna(value):
                            worksheet.write(row_num, col_num, value, number_format)
                        else:
                            worksheet.write(row_num, col_num, value, data_format)
        
        return output.getvalue()
    
    @staticmethod
    def create_summary_report(analysis: Dict[str, Any], summary_df: pd.DataFrame) -> str:
        """Crea reporte de resumen en texto"""
        report = f"""
# REPORTE DE PREVISIÓN DE PERSONAL
Generado el: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## RESUMEN EJECUTIVO
- Total de bodegas analizadas: {analysis['total_bodegas']}
- Total de horas abiertas por semana: {analysis['total_hours']:.1f}h
- Total de personal requerido: {analysis['total_personnel']} personas
- Eficiencia promedio: {analysis['efficiency_ratio']:.1f} horas/persona

## ANÁLISIS DE DISTRIBUCIÓN
- Promedio de horas por bodega: {analysis['avg_hours_per_bodega']:.1f}h
- Promedio de personal por bodega: {analysis['avg_personnel_per_bodega']:.1f} personas
- Bodega con más horas: {analysis['max_hours_bodega']}
- Bodega con menos horas: {analysis['min_hours_bodega']}

## RECOMENDACIONES
"""
        
        if analysis['efficiency_ratio'] > 7.5:
            report += "✅ Excelente distribución de personal. Mantener estrategia actual.\n"
        elif analysis['efficiency_ratio'] > 6.0:
            report += "⚠️ Distribución aceptable con margen de mejora. Considerar optimizaciones.\n"
        else:
            report += "❌ Distribución ineficiente. Se requiere reestructuración urgente.\n"
        
        if len(analysis['high_workload_bodegas']) > 0:
            report += f"\n🔴 Bodegas con alta carga: {', '.join(analysis['high_workload_bodegas'])}\n"
        
        if len(analysis['low_workload_bodegas']) > 0:
            report += f"\n🟡 Bodegas con baja carga: {', '.join(analysis['low_workload_bodegas'])}\n"
        
        return report

# Utilidades de fecha y tiempo
class DateTimeUtils:
    """Utilidades para manejo de fechas y tiempo"""
    
    @staticmethod
    def parse_week_string(week_str: str) -> Optional[datetime]:
        """Parsea cadena de semana a fecha"""
        try:
            # Formatos comunes: "2024-W01", "W01-2024", "Semana 1 2024"
            import re
            
            # Patrón: YYYY-WXX
            match = re.match(r'(\d{4})-W(\d{1,2})', week_str)
            if match:
                year, week = match.groups()
                return datetime.strptime(f"{year}-W{week.zfill(2)}-1", "%Y-W%W-%w")
            
            # Otros patrones se pueden agregar aquí
            return None
            
        except Exception:
            return None
    
    @staticmethod
    def get_week_range(week_str: str) -> Optional[tuple]:
        """Obtiene rango de fechas para una semana"""
        start_date = DateTimeUtils.parse_week_string(week_str)
        if start_date:
            end_date = start_date + timedelta(days=6)
            return (start_date, end_date)
        return None
    
    @staticmethod
    def format_duration(hours: float) -> str:
        """Formatea duración en horas a texto legible"""
        if hours == 0:
            return "Cerrado"
        elif hours < 1:
            minutes = int(hours * 60)
            return f"{minutes}min"
        elif hours == int(hours):
            return f"{int(hours)}h"
        else:
            return f"{hours:.1f}h"

# Utilidades de UI
class UIUtils:
    """Utilidades para componentes de interfaz"""
    
    @staticmethod
    def create_status_badge(value: float, thresholds: Dict[str, float]) -> Dict[str, str]:
        """Crea badge de estado basado en umbrales"""
        if value >= thresholds.get('excellent', 8.0):
            return {"color": "success", "text": "Excelente", "icon": "✅"}
        elif value >= thresholds.get('good', 6.5):
            return {"color": "info", "text": "Bueno", "icon": "ℹ️"}
        elif value >= thresholds.get('warning', 5.0):
            return {"color": "warning", "text": "Regular", "icon": "⚠️"}
        else:
            return {"color": "error", "text": "Deficiente", "icon": "❌"}
    
    @staticmethod
    def format_metric_display(value: Union[int, float], metric_type: str) -> str:
        """Formatea valores para mostrar en métricas"""
        if metric_type == "hours":
            return f"{value:.1f}h"
        elif metric_type == "percentage":
            return f"{value:.1f}%"
        elif metric_type == "currency":
            return f"${value:,.2f}"
        elif metric_type == "count":
            return f"{int(value):,}"
        else:
            return str(value)
    
    @staticmethod
    def create_progress_indicator(current: int, total: int) -> Dict[str, Any]:
        """Crea indicador de progreso"""
        percentage = (current / total) * 100 if total > 0 else 0
        
        return {
            "percentage": percentage,
            "current": current,
            "total": total,
            "text": f"{current}/{total} ({percentage:.1f}%)",
            "color": "success" if percentage == 100 else "info"
        }

# Utilidades de debugging
class DebugUtils:
    """Utilidades para debugging y desarrollo"""
    
    @staticmethod
    def profile_function(func):
        """Decorador para medir tiempo de ejecución"""
        import time
        
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            execution_time = end_time - start_time
            logger.info(f"Function {func.__name__} executed in {execution_time:.4f} seconds")
            
            return result
        return wrapper
    
    @staticmethod
    def log_dataframe_info(df: pd.DataFrame, name: str = "DataFrame"):
        """Registra información detallada de un DataFrame"""
        logger.info(f"{name} Info:")
        logger.info(f"  Shape: {df.shape}")
        logger.info(f"  Columns: {list(df.columns)}")
        logger.info(f"  Memory usage: {df.memory_usage(deep=True).sum() / 1024:.1f} KB")
        logger.info(f"  Null values: {df.isnull().sum().sum()}")
    
    @staticmethod
    def create_debug_info() -> Dict[str, Any]:
        """Crea información de debug del sistema"""
        import sys
        import platform
        
        return {
            "python_version": sys.version,
            "platform": platform.platform(),
            "streamlit_version": st.__version__,
            "pandas_version": pd.__version__,
            "timestamp": datetime.now().isoformat(),
            "cache_size": len(cache_manager._cache),
            "memory_usage": "N/A"  # Se puede implementar con psutil
        }

# Funciones de configuración
def load_user_preferences() -> Dict[str, Any]:
    """Carga preferencias del usuario desde session state"""
    defaults = {
        "theme": "modern",
        "chart_animations": True,
        "auto_refresh": True,
        "compact_mode": False,
        "show_debug": False
    }
    
    # Cargar desde session state o usar defaults
    prefs = {}
    for key, default_value in defaults.items():
        prefs[key] = st.session_state.get(f"pref_{key}", default_value)
    
    return prefs

def save_user_preferences(preferences: Dict[str, Any]):
    """Guarda preferencias del usuario en session state"""
    for key, value in preferences.items():
        st.session_state[f"pref_{key}"] = value

# Utilidades de error handling
class ErrorHandler:
    """Manejador centralizado de errores"""
    
    @staticmethod
    def handle_file_error(error: Exception, file_name: str = "archivo") -> str:
        """Maneja errores relacionados con archivos"""
        error_type = type(error).__name__
        
        if "PermissionError" in error_type:
            return f"No tienes permisos para acceder al {file_name}. Verifica que no esté abierto en otra aplicación."
        elif "FileNotFoundError" in error_type:
            return f"No se pudo encontrar el {file_name}. Verifica que la ruta sea correcta."
        elif "ValueError" in error_type:
            return f"El formato del {file_name} no es válido. Asegúrate de usar un archivo Excel válido."
        else:
            return f"Error inesperado al procesar el {file_name}: {str(error)}"
    
    @staticmethod
    def handle_data_error(error: Exception, context: str = "datos") -> str:
        """Maneja errores relacionados con datos"""
        error_type = type(error).__name__
        
        if "KeyError" in error_type:
            return f"Falta una columna requerida en los {context}. Verifica la estructura del archivo."
        elif "ValueError" in error_type:
            return f"Formato de datos incorrecto en {context}. Revisa los tipos de datos."
        elif "IndexError" in error_type:
            return f"Error de índice en {context}. Puede que falten datos."
        else:
            return f"Error inesperado al procesar {context}: {str(error)}"

# Exportar utilidades principales
__all__ = [
    'logger',
    'cached_function',
    'cache_manager',
    'DataValidationUtils',
    'ExportUtils', 
    'DateTimeUtils',
    'UIUtils',
    'DebugUtils',
    'ErrorHandler',
    'load_user_preferences',
    'save_user_preferences'
]