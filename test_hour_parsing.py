#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba específico para el parsing de horarios
"""

import re
from data_processing import HourParser
from config import HOUR_FORMATS

def test_individual_parsing():
    """Prueba el parsing individual de horarios"""
    
    print("🔍 PRUEBA DETALLADA DE PARSING DE HORARIOS")
    print("=" * 60)
    
    test_cases = [
        'Cerrado',
        '5:00-12:00',
        '0:01-13:00',
        '22:00-23:59',
        '6:00-20:00',
        '8:00-17:00',
        '9:00-18:00',
        '6:00-15:00'
    ]
    
    parser = HourParser()
    
    print("📋 Patrones configurados:")
    for i, pattern in enumerate(HOUR_FORMATS["time_patterns"], 1):
        print(f"   {i}. {pattern}")
    
    print(f"\n🚫 Palabras clave de cerrado: {HOUR_FORMATS['closed_keywords']}")
    print()
    
    for horario in test_cases:
        print(f"\n🕐 Probando: '{horario}'")
        
        # Verificar si es palabra clave de cerrado
        s = str(horario).strip().lower()
        is_closed = any(keyword in s for keyword in HOUR_FORMATS["closed_keywords"])
        print(f"   ❓ ¿Es cerrado? {is_closed}")
        
        if not is_closed:
            # Probar cada patrón
            for i, pattern in enumerate(HOUR_FORMATS["time_patterns"], 1):
                match = re.match(pattern, s)
                if match:
                    print(f"   ✅ Coincide con patrón {i}: {pattern}")
                    print(f"   📊 Grupos capturados: {match.groups()}")
                    break
            else:
                print(f"   ❌ No coincide con ningún patrón")
        
        # Resultado final
        resultado = parser.parse_hours(horario)
        print(f"   🎯 Resultado final: {resultado:.2f} horas")
        print("-" * 40)

def test_manual_parsing():
    """Prueba manual del parsing paso a paso"""
    
    print("\n🛠️ PRUEBA MANUAL PASO A PASO")
    print("=" * 60)
    
    test_horario = "0:01-13:00"
    print(f"🕐 Analizando: '{test_horario}'")
    
    s = str(test_horario).strip().lower()
    print(f"📝 String procesado: '{s}'")
    
    # Probar el patrón principal
    pattern = r"(\d{1,2}):(\d{2})-(\d{1,2}):(\d{2})"
    match = re.match(pattern, s)
    
    if match:
        print(f"✅ Coincide con patrón: {pattern}")
        groups = match.groups()
        print(f"📊 Grupos: {groups}")
        
        start_h, start_m, end_h, end_m = groups
        print(f"🕐 Hora inicio: {start_h}:{start_m}")
        print(f"🕐 Hora fin: {end_h}:{end_m}")
        
        start_minutes = int(start_h) * 60 + int(start_m)
        end_minutes = int(end_h) * 60 + int(end_m)
        
        print(f"⏱️ Minutos inicio: {start_minutes}")
        print(f"⏱️ Minutos fin: {end_minutes}")
        
        # Verificar si cruza medianoche
        if end_minutes < start_minutes:
            print("🌙 Horario cruza medianoche, ajustando...")
            end_minutes += 24 * 60
            print(f"⏱️ Minutos fin ajustados: {end_minutes}")
        
        duration_minutes = max(0, end_minutes - start_minutes)
        hours = round(duration_minutes / 60.0, 2)
        
        print(f"⏰ Duración en minutos: {duration_minutes}")
        print(f"🎯 Duración en horas: {hours}")
    else:
        print(f"❌ No coincide con el patrón")

def main():
    """Función principal"""
    test_individual_parsing()
    test_manual_parsing()
    
    print("\n✅ PRUEBA DE PARSING COMPLETADA")
    print("=" * 60)

if __name__ == "__main__":
    main()