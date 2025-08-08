"""
Módulo para procesamiento y análisis de datos de personal de bodegas
"""

import pandas as pd
import numpy as np
import re
from math import ceil
from typing import Dict, List, Tuple, Optional, Union
import streamlit as st
from config import CONFIG, HOUR_FORMATS, VALIDATION_RULES

class DataValidator:
    """Validador de datos para archivos Excel"""
    
    @staticmethod
    def validate_file_size(file) -> bool:
        """Valida el tamaño del archivo"""
        if hasattr(file, 'size'):
            return file.size <= VALIDATION_RULES["max_file_size_bytes"]
        return True
    
    @staticmethod
    def validate_dataframe(df: pd.DataFrame, required_cols: List[str]) -> Tuple[bool, List[str]]:
        """Valida que el DataFrame tenga las columnas necesarias"""
        missing_cols = [col for col in required_cols if col not in df.columns]
        return len(missing_cols) == 0, missing_cols
    
    @staticmethod
    def validate_hours_range(hours: float) -> bool:
        """Valida que las horas estén en un rango válido"""
        return VALIDATION_RULES["min_hours_threshold"] <= hours <= VALIDATION_RULES["max_hours_threshold"]

class HourParser:
    """Parser mejorado para horarios"""
    
    @staticmethod
    def parse_hours(val: Union[str, float, int]) -> float:
        """
        Convierte diferentes formatos de horarios a horas decimales
        
        Formatos soportados:
        - "09:00-17:30" -> 8.5
        - "9-17" -> 8.0
        - "Cerrado" -> 0.0
        - None/NaN -> 0.0
        """
        if pd.isna(val):
            return 0.0
        
        s = str(val).strip().lower()
        
        # Verificar palabras clave para cerrado
        if any(keyword in s for keyword in HOUR_FORMATS["closed_keywords"]):
            return 0.0
        
        # Intentar parsear con diferentes patrones
        for pattern in HOUR_FORMATS["time_patterns"]:
            match = re.match(pattern, s)
            if match:
                try:
                    groups = match.groups()
                    if len(groups) == 4:  # HH:MM-HH:MM
                        start_h, start_m, end_h, end_m = groups
                        start_minutes = int(start_h) * 60 + int(start_m)
                        end_minutes = int(end_h) * 60 + int(end_m)
                    elif len(groups) == 2:  # HH-HH
                        start_h, end_h = groups
                        start_minutes = int(start_h) * 60
                        end_minutes = int(end_h) * 60
                    elif len(groups) == 3:  # HH:MM-HH o HH-HH:MM
                        if ':' in groups[0]:  # HH:MM-HH
                            start_h, start_m, end_h = groups
                            start_minutes = int(start_h) * 60 + int(start_m)
                            end_minutes = int(end_h) * 60
                        else:  # HH-HH:MM
                            start_h, end_h, end_m = groups
                            start_minutes = int(start_h) * 60
                            end_minutes = int(end_h) * 60 + int(end_m)
                    else:
                        continue
                    
                    # Manejar horarios que cruzan medianoche
                    if end_minutes < start_minutes:
                        end_minutes += 24 * 60
                    
                    duration_minutes = max(0, end_minutes - start_minutes)
                    hours = round(duration_minutes / 60.0, 2)
                    
                    # Validar rango
                    if DataValidator.validate_hours_range(hours):
                        return hours
                        
                except (ValueError, IndexError):
                    continue
        
        return 0.0

class PersonnelCalculator:
    """Calculadora de personal requerido con optimización de turnos"""
    
    def __init__(self, max_hours_per_day: float = CONFIG.default_max_hours_per_day):
        self.max_hours_per_day = max_hours_per_day
        self.hour_parser = HourParser()
    
    def analyze_shift_division(self, hours_open: float) -> Dict[str, any]:
        """Analiza si un turno necesita ser dividido y propone la división óptima"""
        if hours_open <= 0:
            return {
                "needs_division": False,
                "personnel_needed": 0,
                "shifts": [],
                "total_hours": 0,
                "max_hours_per_person": 0
            }
        
        personnel_needed = int(ceil(hours_open / self.max_hours_per_day))
        
        # Si solo necesita 1 persona y no excede las horas máximas
        if personnel_needed == 1 and hours_open <= self.max_hours_per_day:
            return {
                "needs_division": False,
                "personnel_needed": 1,
                "shifts": [{"person": 1, "hours": hours_open}],
                "total_hours": hours_open,
                "max_hours_per_person": hours_open
            }
        
        # División de turnos para múltiples personas
        shifts = []
        remaining_hours = hours_open
        
        for person in range(1, personnel_needed + 1):
            if person == personnel_needed:
                # Última persona toma las horas restantes
                person_hours = remaining_hours
            else:
                # Distribuir equitativamente, pero no más del máximo
                person_hours = min(self.max_hours_per_day, remaining_hours / (personnel_needed - person + 1))
                person_hours = round(person_hours, 2)
            
            shifts.append({
                "person": person,
                "hours": person_hours
            })
            remaining_hours -= person_hours
        
        max_hours_per_person = max(shift["hours"] for shift in shifts)
        
        return {
            "needs_division": personnel_needed > 1 or hours_open > self.max_hours_per_day,
            "personnel_needed": personnel_needed,
            "shifts": shifts,
            "total_hours": hours_open,
            "max_hours_per_person": max_hours_per_person,
            "division_reason": f"Turno de {hours_open}h excede el máximo de {self.max_hours_per_day}h por persona" if hours_open > self.max_hours_per_day else None
        }
    
    def calculate_personnel_needed(self, hours_open: float) -> int:
        """Calcula el número de personas necesarias para cubrir las horas abiertas (uso diario)"""
        if hours_open <= 0:
            return 0
        
        personnel_needed = int(ceil(hours_open / self.max_hours_per_day))
        
        # Validación de seguridad
        if personnel_needed > VALIDATION_RULES["max_people_per_day"]:
            st.warning(f"⚠️ Personal calculado ({personnel_needed}) excede el límite razonable")
        
        return personnel_needed
    
    def calculate_weekly_personnel_needed(self, total_weekly_hours: float) -> int:
        """Calcula el número de personas necesarias para cubrir las horas totales semanales"""
        if total_weekly_hours <= 0:
            return 0
        
        # Calcular horas máximas por persona por semana (5 días laborables)
        max_weekly_hours_per_person = self.max_hours_per_day * 5  # 8h/día * 5 días = 40h/semana
        
        personnel_needed = int(ceil(total_weekly_hours / max_weekly_hours_per_person))
        
        # Validación de seguridad
        if personnel_needed > VALIDATION_RULES["max_people_per_day"] * 2:  # Más flexible para cálculos semanales
            st.warning(f"⚠️ Personal semanal calculado ({personnel_needed}) excede el límite razonable")
        
        return personnel_needed
    
    def calculate_hours_per_person(self, hours_open: float, personnel_count: int) -> float:
        """Calcula las horas por persona distribuyendo equitativamente"""
        if hours_open <= 0 or personnel_count <= 0:
            return 0.0
        
        return round(hours_open / personnel_count, 2)
    
    def process_dataframe(self, df: pd.DataFrame, day_cols: List[str]) -> pd.DataFrame:
        """Procesa el DataFrame completo calculando personal y horas con análisis de división de turnos"""
        calc_df = df.copy()
        
        # Procesar cada día
        for day in day_cols:
            if day in calc_df.columns:
                hours_col = f"{day} horas"
                personnel_col = f"{day} personas"
                hours_per_person_col = f"{day} horas_por_persona"
                division_col = f"{day} división_turno"
                max_hours_col = f"{day} max_horas_persona"
                
                # Calcular horas abiertas
                calc_df[hours_col] = calc_df[day].apply(self.hour_parser.parse_hours)
                
                # Analizar división de turnos
                shift_analysis = calc_df[hours_col].apply(self.analyze_shift_division)
                
                # Extraer información del análisis
                calc_df[personnel_col] = shift_analysis.apply(lambda x: x['personnel_needed'])
                calc_df[hours_per_person_col] = shift_analysis.apply(lambda x: x['max_hours_per_person'])
                calc_df[division_col] = shift_analysis.apply(lambda x: x['needs_division'])
                calc_df[max_hours_col] = shift_analysis.apply(lambda x: x['max_hours_per_person'])
                
                # Crear columna de detalles de división para turnos largos
                calc_df[f"{day} detalle_división"] = shift_analysis.apply(
                    lambda x: self._format_shift_details(x) if x['needs_division'] else "No requiere división"
                )
        
        # Calcular totales semanales
        self._calculate_weekly_totals(calc_df, day_cols)
        
        # Agregar análisis semanal de turnos largos
        self._analyze_weekly_long_shifts(calc_df, day_cols)
        
        return calc_df
    
    def _format_shift_details(self, shift_analysis: Dict[str, any]) -> str:
        """Formatea los detalles de división de turnos para mostrar"""
        if not shift_analysis['needs_division']:
            return "No requiere división"
        
        details = []
        for i, shift in enumerate(shift_analysis['shifts'], 1):
            details.append(f"Persona {i}: {shift['hours']}h")
        
        reason = shift_analysis.get('division_reason', '')
        result = " | ".join(details)
        
        if reason:
            result += f" ({reason})"
        
        return result
    
    def _analyze_weekly_long_shifts(self, df: pd.DataFrame, day_cols: List[str]):
        """Analiza turnos largos a nivel semanal"""
        df["Días con turnos largos"] = 0
        df["Total turnos divididos"] = 0
        df["Horas máximas por persona/día"] = 0.0
        
        for day in day_cols:
            division_col = f"{day} división_turno"
            max_hours_col = f"{day} max_horas_persona"
            
            if division_col in df.columns:
                # Contar días con turnos largos
                df["Días con turnos largos"] += df[division_col].astype(int)
                
                # Contar total de turnos divididos (personas adicionales)
                personnel_col = f"{day} personas"
                if personnel_col in df.columns:
                    df["Total turnos divididos"] += (df[personnel_col] - 1).clip(lower=0)
            
            if max_hours_col in df.columns:
                # Calcular máximo de horas por persona en la semana
                df["Horas máximas por persona/día"] = df[["Horas máximas por persona/día", max_hours_col]].max(axis=1)
    
    def _calculate_weekly_totals(self, df: pd.DataFrame, day_cols: List[str]):
        """Calcula totales semanales"""
        df["Total horas abiertas semana"] = 0.0
        df["Total personas semana"] = 0
        df["Promedio horas por persona"] = 0.0
        
        # Calcular total de horas abiertas en la semana
        for day in day_cols:
            hours_col = f"{day} horas"
            if hours_col in df.columns:
                df["Total horas abiertas semana"] += df[hours_col]
        
        # Calcular personal total basado en horas totales de la semana
        # Una persona puede trabajar múltiples días, no necesariamente una persona diferente por día
        df["Total personas semana"] = df["Total horas abiertas semana"].apply(
            lambda total_hours: self.calculate_weekly_personnel_needed(total_hours)
        )
        
        # Calcular promedio de horas por persona
        df["Promedio horas por persona"] = df.apply(
            lambda row: round(
                row["Total horas abiertas semana"] / row["Total personas semana"]
                if row["Total personas semana"] > 0 else 0.0, 2
            ), axis=1
        )

class DataProcessor:
    """Procesador principal de datos"""
    
    def __init__(self):
        self.validator = DataValidator()
        self.calculator = PersonnelCalculator()
    
    @st.cache_data
    def load_excel_sheets(_self, file) -> Dict[str, pd.DataFrame]:
        """Carga todas las hojas de un archivo Excel"""
        try:
            xls = pd.ExcelFile(file)
            sheets = {}
            for sheet_name in xls.sheet_names:
                sheets[sheet_name] = pd.read_excel(file, sheet_name=sheet_name)
            return sheets
        except Exception as e:
            st.error(f"Error al leer el archivo Excel: {str(e)}")
            return {}
    
    def prepare_dataframe(self, raw_df: pd.DataFrame, header_row_index: int) -> pd.DataFrame:
        """Prepara el DataFrame ajustando encabezados y limpiando datos"""
        try:
            # Fijar encabezados
            fixed_df = raw_df.copy()
            fixed_df.columns = fixed_df.iloc[header_row_index]
            fixed_df = fixed_df.iloc[header_row_index + 1:].reset_index(drop=True)
            
            # Limpiar nombres de columnas
            fixed_df.columns = [str(c).strip() for c in fixed_df.columns]
            
            # Filtrar columnas existentes
            all_required_cols = CONFIG.required_columns + CONFIG.day_columns
            existing_cols = [col for col in all_required_cols if col in fixed_df.columns]
            
            # Validar columnas mínimas
            is_valid, missing_cols = self.validator.validate_dataframe(
                fixed_df, CONFIG.required_columns
            )
            
            if not is_valid:
                raise ValueError(f"Faltan columnas obligatorias: {missing_cols}")
            
            return fixed_df[existing_cols].copy()
            
        except Exception as e:
            raise ValueError(f"Error al preparar datos: {str(e)}")
    
    def filter_by_week(self, df: pd.DataFrame, selected_week: str) -> pd.DataFrame:
        """Filtra el DataFrame por semana seleccionada"""
        filtered_df = df[
            df["Semana"].astype(str).str.strip() == str(selected_week).strip()
        ].copy()
        
        if filtered_df.empty:
            raise ValueError(f"No se encontraron datos para la semana: {selected_week}")
        
        return filtered_df
    
    def get_available_weeks(self, df: pd.DataFrame) -> List[str]:
        """Obtiene la lista de semanas disponibles"""
        if "Semana" not in df.columns:
            return []
        
        weeks = df["Semana"].dropna().astype(str).str.strip().unique()
        return sorted(list(weeks))
    
    def build_summary_table(self, calc_df: pd.DataFrame, day_cols: List[str]) -> pd.DataFrame:
        """Construye tabla resumen con totales semanales"""
        summary_cols = [
            "Bodega", 
            "Total horas abiertas semana", 
            "Total personas semana",
            "Promedio horas por persona"
        ]
        
        # Agregar columnas de personal por día
        for day in day_cols:
            personnel_col = f"{day} personas"
            if personnel_col in calc_df.columns:
                summary_cols.append(personnel_col)
        
        return calc_df[summary_cols].copy()
    
    def build_detailed_table(self, calc_df: pd.DataFrame, day_cols: List[str]) -> pd.DataFrame:
        """Construye tabla detallada con información diaria"""
        detailed_cols = ["Bodega"]
        
        for day in day_cols:
            for suffix in [" horas", " personas", " horas_por_persona"]:
                col = day + suffix
                if col in calc_df.columns:
                    detailed_cols.append(col)
        
        return calc_df[detailed_cols].copy()

# Funciones auxiliares para análisis avanzado
def analyze_workload_distribution(summary_df: pd.DataFrame) -> Dict[str, any]:
    """Analiza la distribución de carga de trabajo"""
    
    analysis = {
        "total_bodegas": len(summary_df),
        "total_hours": summary_df["Total horas abiertas semana"].sum(),
        "total_personnel": summary_df["Total personas semana"].sum(),
        "avg_hours_per_bodega": round(summary_df["Total horas abiertas semana"].mean(), 2),
        "avg_personnel_per_bodega": round(summary_df["Total personas semana"].mean(), 2),
        "max_hours_bodega": summary_df.loc[summary_df["Total horas abiertas semana"].idxmax(), "Bodega"],
        "min_hours_bodega": summary_df.loc[summary_df["Total horas abiertas semana"].idxmin(), "Bodega"],
        "efficiency_ratio": round(
            summary_df["Total horas abiertas semana"].sum() / 
            summary_df["Total personas semana"].sum() if summary_df["Total personas semana"].sum() > 0 else 0, 2
        )
    }
    
    # Identificar bodegas con alta/baja carga
    q75 = summary_df["Total personas semana"].quantile(0.75)
    q25 = summary_df["Total personas semana"].quantile(0.25)
    
    analysis["high_workload_bodegas"] = summary_df[
        summary_df["Total personas semana"] > q75
    ]["Bodega"].tolist()
    
    analysis["low_workload_bodegas"] = summary_df[
        summary_df["Total personas semana"] < q25
    ]["Bodega"].tolist()
    
    return analysis

def analyze_shift_divisions(detailed_df: pd.DataFrame, day_cols: List[str]) -> Dict[str, any]:
    """Analiza las divisiones de turnos y genera recomendaciones"""
    
    # Contar bodegas con turnos largos
    bodegas_with_long_shifts = detailed_df[detailed_df["Días con turnos largos"] > 0]
    
    # Estadísticas generales
    total_bodegas = len(detailed_df)
    bodegas_with_divisions = len(bodegas_with_long_shifts)
    total_divided_shifts = detailed_df["Total turnos divididos"].sum()
    
    # Identificar los días más problemáticos
    problematic_days = {}
    for day in day_cols:
        division_col = f"{day} división_turno"
        if division_col in detailed_df.columns:
            count = detailed_df[division_col].sum()
            if count > 0:
                problematic_days[day] = count
    
    # Bodegas con más turnos divididos
    # Usar la primera columna como identificador de bodega
    first_col = detailed_df.columns[0]
    cols_to_select = [first_col, "Total turnos divididos", "Días con turnos largos"]
    # Verificar que las columnas existan
    existing_cols = [col for col in cols_to_select if col in detailed_df.columns]
    if len(existing_cols) >= 2:  # Al menos la primera columna y una de las otras
        top_division_bodegas = detailed_df.nlargest(5, "Total turnos divididos")[existing_cols]
    else:
        top_division_bodegas = pd.DataFrame()  # DataFrame vacío si no hay columnas suficientes
    
    # Análisis de horas máximas por persona
    max_hours_stats = {
        "promedio": round(detailed_df["Horas máximas por persona/día"].mean(), 2),
        "maximo": round(detailed_df["Horas máximas por persona/día"].max(), 2),
        "minimo": round(detailed_df["Horas máximas por persona/día"].min(), 2),
        "bodegas_exceden_8h": len(detailed_df[detailed_df["Horas máximas por persona/día"] > 8])
    }
    
    # Generar recomendaciones
    recommendations = []
    
    if bodegas_with_divisions > 0:
        recommendations.append({
            "tipo": "División de Turnos",
            "descripcion": f"{bodegas_with_divisions} de {total_bodegas} bodegas requieren división de turnos",
            "accion": "Considerar contratar personal adicional o redistribuir horarios",
            "prioridad": "Alta" if bodegas_with_divisions / total_bodegas > 0.3 else "Media"
        })
    
    if max_hours_stats["bodegas_exceden_8h"] > 0:
        recommendations.append({
            "tipo": "Horas Excesivas",
            "descripcion": f"{max_hours_stats['bodegas_exceden_8h']} bodegas tienen personas trabajando más de 8 horas",
            "accion": "Revisar la distribución de turnos para cumplir con límites laborales",
            "prioridad": "Alta"
        })
    
    if problematic_days:
        worst_day = max(problematic_days, key=problematic_days.get)
        recommendations.append({
            "tipo": "Día Problemático",
            "descripcion": f"{worst_day} es el día con más turnos divididos ({problematic_days[worst_day]} bodegas)",
            "accion": f"Enfocar esfuerzos de optimización en {worst_day}",
            "prioridad": "Media"
        })
    
    return {
        "estadisticas": {
            "total_bodegas": total_bodegas,
            "bodegas_con_divisiones": bodegas_with_divisions,
            "porcentaje_con_divisiones": round((bodegas_with_divisions / total_bodegas) * 100, 1) if total_bodegas > 0 else 0,
            "total_turnos_divididos": int(total_divided_shifts),
            "dias_problematicos": problematic_days,
            "horas_maximas": max_hours_stats
        },
        "top_bodegas_divisiones": top_division_bodegas.to_dict('records'),
        "recomendaciones": recommendations
    }

def generate_recommendations(analysis: Dict[str, any]) -> List[str]:
    """Genera recomendaciones basadas en el análisis"""
    recommendations = []
    
    if analysis["efficiency_ratio"] < 6.0:
        recommendations.append(
            "⚠️ Eficiencia baja detectada. Considere optimizar horarios o redistribuir personal."
        )
    
    if len(analysis["high_workload_bodegas"]) > 0:
        recommendations.append(
            f"📈 Bodegas con alta carga de trabajo: {', '.join(analysis['high_workload_bodegas'][:3])}... "
            "Considere asignar personal adicional."
        )
    
    if len(analysis["low_workload_bodegas"]) > 0:
        recommendations.append(
            f"📉 Bodegas con baja carga: {', '.join(analysis['low_workload_bodegas'][:3])}... "
            "Personal podría reasignarse a otras ubicaciones."
        )
    
    if analysis["efficiency_ratio"] > 8.0:
        recommendations.append(
            "✅ Excelente eficiencia en la distribución de personal."
        )
    
    return recommendations