import pandas as pd
import re
from datetime import datetime, timedelta

try:
    # Leer el archivo Excel
    df = pd.read_excel('HorariosEntrada_08_08_25.xlsx')
    
    print('=== ANÁLISIS DETALLADO DEL ARCHIVO EXCEL ===')
    print(f'Dimensiones: {df.shape[0]} filas x {df.shape[1]} columnas')
    
    # Mostrar todas las filas para entender la estructura
    print('\n=== CONTENIDO COMPLETO ===')
    for i, row in df.iterrows():
        print(f'Fila {i}: {row.tolist()}')
        if i > 20:  # Limitar para no saturar
            print('... (más filas)')
            break
    
    print('\n=== ANÁLISIS DE HORARIOS ===')
    # Buscar patrones de horarios en todas las columnas
    time_pattern = r'\d{1,2}:\d{2}-\d{1,2}:\d{2}'  # Patrón HH:MM-HH:MM
    
    horarios_encontrados = []
    for col in df.columns:
        for i, value in enumerate(df[col]):
            if pd.notna(value) and isinstance(value, str):
                matches = re.findall(time_pattern, value)
                if matches:
                    for match in matches:
                        horarios_encontrados.append({
                            'fila': i,
                            'columna': col,
                            'horario': match,
                            'valor_completo': value
                        })
    
    print(f'\nHorarios encontrados ({len(horarios_encontrados)}):')    
    for h in horarios_encontrados[:20]:  # Mostrar primeros 20
        print(f"  Fila {h['fila']}, Col '{h['columna']}': {h['horario']} ('{h['valor_completo']}')")    
    
    # Analizar duración de turnos
    print('\n=== ANÁLISIS DE DURACIÓN DE TURNOS ===')
    turnos_largos = []
    
    for h in horarios_encontrados:
        horario = h['horario']
        try:
            inicio_str, fin_str = horario.split('-')
            inicio = datetime.strptime(inicio_str, '%H:%M')
            fin = datetime.strptime(fin_str, '%H:%M')
            
            # Manejar turnos que cruzan medianoche
            if fin < inicio:
                fin += timedelta(days=1)
            
            duracion = fin - inicio
            horas = duracion.total_seconds() / 3600
            
            if horas > 8:
                turnos_largos.append({
                    'horario': horario,
                    'horas': horas,
                    'fila': h['fila'],
                    'columna': h['columna'],
                    'valor_completo': h['valor_completo']
                })
        except:
            continue
    
    print(f'\nTurnos de más de 8 horas encontrados ({len(turnos_largos)}):')    
    for turno in turnos_largos:
        print(f"  {turno['horario']} = {turno['horas']:.1f} horas (Fila {turno['fila']}, '{turno['valor_completo']}')")    
    
    # Buscar información de empresas/establecimientos
    print('\n=== EMPRESAS/ESTABLECIMIENTOS ===')
    empresas = df.iloc[:, 0].dropna().unique()
    print(f'Empresas encontradas ({len(empresas)}):')
    for empresa in empresas[:10]:
        if isinstance(empresa, str) and len(empresa) > 5:
            print(f'  - {empresa}')
            
except Exception as e:
    print(f'Error al leer el archivo: {e}')
    import traceback
    traceback.print_exc()