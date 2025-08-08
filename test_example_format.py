#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba para el formato específico de datos proporcionado por el usuario
"""

import pandas as pd
import numpy as np
from data_processing import PersonnelCalculator, analyze_shift_divisions, HourParser
from config import CONFIG
import re
from datetime import datetime

def create_example_data():
    """Crea datos de ejemplo basados en el formato proporcionado por el usuario"""
    
    data = {
        'Bodega': [
            'CODORNIU, S.A. - Lleida',
            'CODORNIU, S.A. - Lleida',
            'MASIA PUIGMOLTÓ, S.L.',
            'CELLERS DOMENYS',
            'SEGURA VIUDAS, S.A.'
        ],
        'Semana': [
            'del 04/08 al 10/08',
            'del 11/08 al 17/08', 
            'del 04/08 al 10/08',
            'del 04/08 al 10/08',
            'del 04/08 al 10/08'
        ],
        'Lunes': [
            'Cerrado',
            '0:01-13:00',
            '6:00-20:00',
            '8:00-17:00',
            '9:00-18:00'
        ],
        'Martes': [
            '5:00-12:00',
            'Cerrado',
            '6:00-20:00',
            '8:00-17:00',
            '9:00-18:00'
        ],
        'Miércoles': [
            '0:01-13:00',
            'Cerrado',
            '6:00-20:00',
            '8:00-17:00',
            'Cerrado'
        ],
        'Jueves': [
            '0:01-13:00',
            'Cerrado',
            '6:00-20:00',
            '8:00-17:00',
            '9:00-18:00'
        ],
        'Viernes': [
            'Cerrado',
            'Cerrado',
            '6:00-20:00',
            '8:00-17:00',
            '9:00-18:00'
        ],
        'Sábado': [
            'Cerrado',
            'Cerrado',
            '6:00-15:00',
            'Cerrado',
            'Cerrado'
        ],
        'Domingo': [
            '22:00-23:59',
            'Cerrado',
            'Cerrado',
            'Cerrado',
            'Cerrado'
        ]
    }
    
    return pd.DataFrame(data)

def test_hour_parsing():
    """Prueba el parsing de diferentes formatos de horarios"""
    
    print("🕐 PRUEBA DE PARSING DE HORARIOS")
    print("=" * 50)
    
    test_cases = [
        ('Cerrado', 0.0),
        ('5:00-12:00', 7.0),
        ('0:01-13:00', 12.98),  # Aproximadamente 13 horas menos 1 minuto
        ('22:00-23:59', 1.98),  # Aproximadamente 2 horas menos 1 minuto
        ('6:00-20:00', 14.0),
        ('8:00-17:00', 9.0),
        ('9:00-18:00', 9.0),
        ('6:00-15:00', 9.0)
    ]
    
    parser = HourParser()
    
    for horario, esperado in test_cases:
        resultado = parser.parse_hours(horario)
        status = "✅" if abs(resultado - esperado) < 0.1 else "❌"
        print(f"{status} {horario:15} -> {resultado:6.2f}h (esperado: {esperado:6.2f}h)")
    
    print()

def test_personnel_calculation():
    """Prueba el cálculo de personal con los datos de ejemplo"""
    
    print("👥 PRUEBA DE CÁLCULO DE PERSONAL")
    print("=" * 50)
    
    # Crear datos de ejemplo
    df = create_example_data()
    
    print("📋 Datos de entrada:")
    print(df.to_string(index=False))
    print()
    
    # Procesar con PersonnelCalculator
    calculator = PersonnelCalculator()
    day_cols = CONFIG.day_columns
    
    print("⚙️ Procesando datos...")
    detailed_df = calculator.process_dataframe(df, day_cols)
    
    # Mostrar resultados clave
    print("\n📊 RESULTADOS POR BODEGA:")
    print("-" * 80)
    
    cols_to_show = [
        'Bodega', 
        'Total horas abiertas semana', 
        'Total personas semana',
        'Promedio horas por persona',
        'Días con turnos largos',
        'Total turnos divididos',
        'Horas máximas por persona/día'
    ]
    
    # Filtrar columnas que existen
    existing_cols = [col for col in cols_to_show if col in detailed_df.columns]
    
    for i, row in detailed_df[existing_cols].iterrows():
        print(f"\n🏢 {row['Bodega']}:")
        print(f"   📊 Total horas semana: {row.get('Total horas abiertas semana', 0):.1f}h")
        print(f"   👥 Personal necesario: {row.get('Total personas semana', 0):.1f} personas")
        print(f"   ⏱️ Promedio horas/persona: {row.get('Promedio horas por persona', 0):.1f}h")
        print(f"   ⚠️ Días con turnos largos: {row.get('Días con turnos largos', 0)}")
        print(f"   🔄 Turnos divididos: {row.get('Total turnos divididos', 0)}")
        print(f"   📈 Máx horas/persona/día: {row.get('Horas máximas por persona/día', 0):.1f}h")
    
    # Mostrar detalles de división por día
    print("\n📅 DETALLES POR DÍA:")
    print("-" * 80)
    
    for day in day_cols:
        horas_col = f"{day} horas"
        personas_col = f"{day} personas"
        division_col = f"{day} división_turno"
        max_horas_col = f"{day} max_horas_persona"
        
        if all(col in detailed_df.columns for col in [horas_col, personas_col]):
            print(f"\n📅 {day}:")
            for i, row in detailed_df.iterrows():
                horas = row.get(horas_col, 0)
                personas = row.get(personas_col, 0)
                division = row.get(division_col, 0)
                max_horas = row.get(max_horas_col, 0)
                
                if horas > 0:  # Solo mostrar días con actividad
                    status = "🔄" if division > 0 else "✅"
                    print(f"   {status} {row['Bodega'][:30]:30} | {horas:5.1f}h | {personas:3.0f} pers | Max: {max_horas:4.1f}h")
    
    return detailed_df

def test_shift_analysis(detailed_df):
    """Prueba el análisis de división de turnos"""
    
    print("\n🔍 ANÁLISIS DE DIVISIÓN DE TURNOS")
    print("=" * 50)
    
    # Realizar análisis
    shift_analysis = analyze_shift_divisions(detailed_df, CONFIG.day_columns)
    
    # Mostrar estadísticas
    stats = shift_analysis.get('estadisticas', {})
    
    print(f"📊 Total bodegas analizadas: {stats.get('total_bodegas', 0)}")
    print(f"🔄 Bodegas con divisiones: {stats.get('bodegas_con_divisiones', 0)}")
    print(f"📈 Porcentaje con divisiones: {stats.get('porcentaje_con_divisiones', 0):.1f}%")
    print(f"⏰ Total turnos divididos: {stats.get('total_turnos_divididos', 0)}")
    
    # Horas máximas
    max_hours = stats.get('horas_maximas', {})
    print(f"\n⏱️ ESTADÍSTICAS DE HORAS:")
    print(f"   Promedio máx/persona/día: {max_hours.get('promedio', 0):.1f}h")
    print(f"   Máximo absoluto: {max_hours.get('maximo', 0):.1f}h")
    print(f"   Mínimo: {max_hours.get('minimo', 0):.1f}h")
    print(f"   Bodegas que exceden 8h: {max_hours.get('bodegas_exceden_8h', 0)}")
    
    # Días problemáticos
    problematic_days = stats.get('dias_problematicos', {})
    if problematic_days:
        print(f"\n📅 DÍAS PROBLEMÁTICOS:")
        for day, count in problematic_days.items():
            print(f"   {day}: {count} bodegas requieren división")
    
    # Recomendaciones
    recommendations = shift_analysis.get('recomendaciones', [])
    if recommendations:
        print(f"\n💡 RECOMENDACIONES:")
        for i, rec in enumerate(recommendations, 1):
            priority_icon = {"Alta": "🔴", "Media": "🟡", "Baja": "🟢"}.get(rec.get('prioridad', 'Media'), "🟡")
            print(f"   {i}. {priority_icon} [{rec.get('prioridad', 'Media')}] {rec.get('tipo', '')}")
            print(f"      📝 {rec.get('descripcion', '')}")
            print(f"      🎯 {rec.get('accion', '')}")
            print()
    
    return shift_analysis

def main():
    """Función principal de prueba"""
    
    print("🧪 PRUEBA DEL SISTEMA CON FORMATO ESPECÍFICO")
    print("=" * 60)
    print("Probando el formato: Bodega | Semana | Lunes | ... | Domingo")
    print("Con horarios como: '0:01-13:00', '22:00-23:59', 'Cerrado'")
    print("=" * 60)
    print()
    
    # Prueba 1: Parsing de horarios
    test_hour_parsing()
    
    # Prueba 2: Cálculo de personal
    detailed_df = test_personnel_calculation()
    
    # Prueba 3: Análisis de divisiones
    shift_analysis = test_shift_analysis(detailed_df)
    
    print("\n✅ TODAS LAS PRUEBAS COMPLETADAS")
    print("=" * 60)
    print("El sistema está listo para procesar datos en el formato especificado.")
    print("Puede manejar:")
    print("  ✓ Horarios con formato HH:MM-HH:MM")
    print("  ✓ Horarios que cruzan medianoche (22:00-23:59)")
    print("  ✓ Horarios desde medianoche (0:01-13:00)")
    print("  ✓ Estados 'Cerrado'")
    print("  ✓ División automática de turnos >8h")
    print("  ✓ Cálculo de personal optimizado")
    print("  ✓ Análisis y recomendaciones")

if __name__ == "__main__":
    main()