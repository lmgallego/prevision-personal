"""
Configuración centralizada para la aplicación de previsión de personal
"""

import os
from dataclasses import dataclass
from typing import List, Dict, Any
import yaml

@dataclass
class AppConfig:
    """Configuración principal de la aplicación"""
    
    # Configuración de negocio
    default_max_hours_per_day: float = 8.0
    min_hours_per_day: float = 1.0
    max_hours_per_day: float = 12.0
    hours_step: float = 0.5
    
    # Configuración de archivos
    allowed_file_types: List[str] = None
    max_file_size_mb: int = 10
    default_sheet_name: str = "HorariosEntrada"
    default_header_row_index: int = 3
    
    # Columnas requeridas
    required_columns: List[str] = None
    day_columns: List[str] = None
    
    # Configuración visual
    theme_colors: Dict[str, str] = None
    chart_height: int = 400
    heatmap_height: int = 600
    
    # Textos y etiquetas
    page_title: str = "Previsión Personal Bodegas"
    page_icon: str = "📊"
    
    def __post_init__(self):
        if self.allowed_file_types is None:
            self.allowed_file_types = ["xlsx", "xls"]
        
        if self.required_columns is None:
            self.required_columns = ["Bodega", "Semana"]
        
        if self.day_columns is None:
            self.day_columns = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
        
        if self.theme_colors is None:
            self.theme_colors = {
                "primary": "#3b82f6",
                "secondary": "#64748b", 
                "success": "#10b981",
                "warning": "#f59e0b",
                "danger": "#ef4444",
                "info": "#06b6d4"
            }

def load_config(config_path: str = "config.yaml") -> AppConfig:
    """Carga configuración desde archivo YAML si existe, sino usa valores por defecto"""
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as file:
                config_data = yaml.safe_load(file)
                # Filtrar solo los parámetros que están definidos en AppConfig
                valid_params = {
                    k: v for k, v in config_data.items() 
                    if k in ['default_max_hours_per_day', 'min_hours_per_day', 'max_hours_per_day', 
                            'hours_step', 'allowed_file_types', 'max_file_size_mb', 
                            'default_sheet_name', 'default_header_row_index', 'required_columns',
                            'day_columns', 'theme_colors', 'chart_height', 'heatmap_height',
                            'page_title', 'page_icon']
                }
                return AppConfig(**valid_params)
        except Exception as e:
            print(f"Error loading config: {e}. Using defaults.")
    
    return AppConfig()

def save_config(config: AppConfig, config_path: str = "config.yaml"):
    """Guarda configuración en archivo YAML"""
    try:
        config_dict = {
            key: value for key, value in config.__dict__.items()
            if not key.startswith('_')
        }
        
        with open(config_path, 'w', encoding='utf-8') as file:
            yaml.dump(config_dict, file, default_flow_style=False, allow_unicode=True)
    except Exception as e:
        print(f"Error saving config: {e}")

# Instancia global de configuración
CONFIG = load_config()

# Configuración de formato de horarios
HOUR_FORMATS = {
    "closed_keywords": ["cerrado", "closed", "cerrada", "cerradas"],
    "time_patterns": [
        r"(\d{1,2}):(\d{2})-(\d{1,2}):(\d{2})",  # 09:00-17:30
        r"(\d{1,2})-(\d{1,2})",                   # 9-17
        r"(\d{1,2}):(\d{2})-(\d{1,2})",          # 09:00-17
        r"(\d{1,2})-(\d{1,2}):(\d{2})"           # 9-17:30
    ]
}

# Configuración de validación
VALIDATION_RULES = {
    "max_file_size_bytes": CONFIG.max_file_size_mb * 1024 * 1024,
    "min_hours_threshold": 0.1,
    "max_hours_threshold": 24.0,
    "max_people_per_day": 50
}