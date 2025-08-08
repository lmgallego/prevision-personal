#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba para verificar el análisis de división de turnos
"""

import pandas as pd
import numpy as np
from data_processing import PersonnelCalculator, analyze_shift_divisions
from config import CONFIG
import re
from datetime import datetime

def clean_and_prepare_data(df):
    """Limpia y prepara los datos del Excel para el análisis"""
    
    # Eliminar filas de encabezado (primeras 4 filas que contienen metadatos)
    df_clean = df.iloc[4:].copy()
    
    # Resetear índice
    df_clean = df_clean.reset_index(drop=True)
    
    # Eliminar filas completamente vacías
    df_clean = df_clean.dropna(how='all')
    
    # Renombrar columnas para que coincidan con CONFIG.day_columns
    # Asumiendo que las columnas de días están en posiciones específicas
    if len(df_clean.columns) >= 8:
        new_columns = ['Bodega'] + CONFIG.day_columns + ['Extra']
        # Ajustar si hay más o menos columnas
        while len(new_columns) < len(df_clean.columns):
            new_columns.append(f'Extra_{len(new_columns)}')
        df_clean.columns = new_columns[:len(df_clean.columns)]
    
    # Limpiar datos de horarios - convertir a string y limpiar
    for col in CONFIG.day_columns:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].astype(str).replace('nan', '')
    
    return df_clean

def test_shift_analysis():
    """Prueba el análisis de división de turnos con el archivo Excel"""
    
    try:
        # Leer el archivo Excel
        print("📁 Leyendo archivo Excel...")
        df = pd.read_excel("HorariosEntrada_08_08_25.xlsx")
        print(f"✅ Archivo leído: {len(df)} filas, {len(df.columns)} columnas")
        
        # Mostrar estructura original
        print("\n📋 Estructura original:")
        print(df.head(10))
        print(f"\nColumnas: {list(df.columns)}")
        
        # Limpiar y preparar datos
        print("\n🧹 Limpiando y preparando datos...")
        df_clean = clean_and_prepare_data(df)
        print(f"✅ Datos preparados: {len(df_clean)} filas")
        
        # Mostrar datos limpios
        print("\n📋 Datos limpios (primeras 5 filas):")
        print(df_clean.head())
        print(f"\nColumnas limpias: {list(df_clean.columns)}")
        
        # Verificar que tenemos datos de horarios
        time_pattern = r'\d{1,2}:\d{2}-\d{1,2}:\d{2}'
        horarios_encontrados = 0
        
        for col in CONFIG.day_columns:
            if col in df_clean.columns:
                for value in df_clean[col]:
                    if isinstance(value, str) and re.search(time_pattern, value):
                        horarios_encontrados += 1
        
        print(f"\n⏰ Horarios encontrados: {horarios_encontrados}")
        
        if horarios_encontrados == 0:
            print("⚠️ No se encontraron horarios válidos. Creando datos de ejemplo...")
            
            # Crear algunos datos de ejemplo para probar
            df_example = pd.DataFrame({
                'Bodega': ['CODORNIU, S.A. - Lleida', 'MASIA PUIGMOLTÓ, S.L.', 'CELLERS DOMENYS'],
                'Lunes': ['8:00-17:00', '6:00-20:00', '9:00-18:00'],
                'Martes': ['8:00-17:00', '6:00-20:00', '9:00-18:00'],
                'Miércoles': ['8:00-17:00', '6:00-20:00', '9:00-18:00'],
                'Jueves': ['8:00-17:00', '6:00-20:00', '9:00-18:00'],
                'Viernes': ['8:00-17:00', '6:00-20:00', '9:00-18:00'],
                'Sábado': ['', '6:00-15:00', ''],
                'Domingo': ['', '', '']
            })
            
            df_clean = df_example
            print("✅ Datos de ejemplo creados")
            print(df_clean)
        
        # Procesar con PersonnelCalculator
        print("\n⚙️ Procesando con PersonnelCalculator...")
        calculator = PersonnelCalculator()
        
        # Usar las columnas de días de CONFIG
        day_cols = CONFIG.day_columns
        print(f"📅 Columnas de días: {day_cols}")
        
        # Procesar DataFrame
        detailed_df = calculator.process_dataframe(df_clean, day_cols)
        print(f"✅ DataFrame procesado: {len(detailed_df)} filas")
        
        # Mostrar columnas generadas
        print("\n📊 Columnas generadas:")
        for col in detailed_df.columns:
            if any(keyword in col.lower() for keyword in ['división', 'horas', 'persona', 'turno']):
                print(f"  - {col}")
        
        # Mostrar algunas filas con datos interesantes
        print("\n📋 Datos procesados (primeras 3 filas):")
        cols_to_show = [detailed_df.columns[0], 'Total horas abiertas semana', 'Total personas semana', 
                       'Días con turnos largos', 'Total turnos divididos', 'Horas máximas por persona/día']
        cols_to_show = [col for col in cols_to_show if col in detailed_df.columns]
        print(detailed_df[cols_to_show].head(3))
        
        # Realizar análisis de divisiones
        print("\n🔍 Realizando análisis de divisiones...")
        shift_analysis = analyze_shift_divisions(detailed_df, day_cols)
        
        # Mostrar resultados
        print("\n📈 Resultados del análisis:")
        stats = shift_analysis.get('estadisticas', {})
        
        print(f"  📊 Total bodegas: {stats.get('total_bodegas', 0)}")
        print(f"  🔄 Bodegas con divisiones: {stats.get('bodegas_con_divisiones', 0)}")
        print(f"  📊 Porcentaje con divisiones: {stats.get('porcentaje_con_divisiones', 0)}%")
        print(f"  ⏰ Total turnos divididos: {stats.get('total_turnos_divididos', 0)}")
        
        # Horas máximas
        max_hours = stats.get('horas_maximas', {})
        print(f"  ⏱️ Horas máximas promedio: {max_hours.get('promedio', 0)}h")
        print(f"  ⏱️ Horas máximas máximo: {max_hours.get('maximo', 0)}h")
        print(f"  ⚠️ Bodegas que exceden 8h: {max_hours.get('bodegas_exceden_8h', 0)}")
        
        # Días problemáticos
        problematic_days = stats.get('dias_problematicos', {})
        if problematic_days:
            print("\n📅 Días problemáticos:")
            for day, count in problematic_days.items():
                print(f"  - {day}: {count} divisiones")
        else:
            print("\n✅ No hay días problemáticos detectados")
        
        # Recomendaciones
        recommendations = shift_analysis.get('recomendaciones', [])
        if recommendations:
            print("\n💡 Recomendaciones:")
            for i, rec in enumerate(recommendations, 1):
                print(f"  {i}. [{rec.get('prioridad', 'Media')}] {rec.get('tipo', '')}")
                print(f"     {rec.get('descripcion', '')}")
                print(f"     Acción: {rec.get('accion', '')}")
                print()
        else:
            print("\n✅ No se generaron recomendaciones específicas")
        
        # Top bodegas con divisiones
        top_bodegas = shift_analysis.get('top_bodegas_divisiones', [])
        if top_bodegas and len(top_bodegas) > 0:
            print("\n🏢 Top bodegas con más divisiones:")
            for bodega in top_bodegas[:5]:
                bodega_name = bodega.get(list(bodega.keys())[0], 'N/A')  # Primera columna
                print(f"  - {bodega_name}: {bodega.get('Total turnos divididos', 0)} divisiones, {bodega.get('Días con turnos largos', 0)} días")
        else:
            print("\n✅ No hay bodegas con divisiones significativas")
        
        print("\n✅ Análisis completado exitosamente!")
        
    except Exception as e:
        print(f"❌ Error durante el análisis: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_shift_analysis()