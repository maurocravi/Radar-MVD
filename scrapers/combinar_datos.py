import json
import random
import os

def combinar_bases_de_datos():
    lista_final = []
    
    # Rutas de los archivos "RICOS" (asegúrate de que tus scripts de detalles guarden con estos nombres)
    FILE_TICKANTEL = 'tickantel_full.json'  # Salida del scraper_tickantel_full
    FILE_REDTICKETS = 'redtickets_full.json' # Salida del scraper_redtickets_full
    
    # ---------------------------------------------------------
    # 1. CARGAR TICKANTEL
    # ---------------------------------------------------------
    if os.path.exists(FILE_TICKANTEL):
        with open(FILE_TICKANTEL, 'r', encoding='utf-8') as f:
            datos_t = json.load(f)
            print(f"✅ Tickantel: Se cargaron {len(datos_t)} eventos completos.")
            lista_final.extend(datos_t)
    else:
        print(f"⚠️ AVISO: No encontré '{FILE_TICKANTEL}'. Se usará la web sin datos de Tickantel.")

    # ---------------------------------------------------------
    # 2. CARGAR REDTICKETS
    # ---------------------------------------------------------
    if os.path.exists(FILE_REDTICKETS):
        with open(FILE_REDTICKETS, 'r', encoding='utf-8') as f:
            datos_r = json.load(f)
            print(f"✅ RedTickets: Se cargaron {len(datos_r)} eventos completos.")
            lista_final.extend(datos_r)
    else:
        print(f"⚠️ AVISO: No encontré '{FILE_REDTICKETS}'. Se usará la web sin datos de RedTickets.")

    # ---------------------------------------------------------
    # 3. MEZCLA Y VALIDACIÓN
    # ---------------------------------------------------------
    print(f"🔄 Mezclando {len(lista_final)} eventos...")
    random.shuffle(lista_final)

    # Limpieza final de seguridad (por si algún scraper falló en dejar un campo vacío)
    for evento in lista_final:
        # Aseguramos campos mínimos para que Astro no explote
        if 'descripcion_completa' not in evento or not evento['descripcion_completa']:
             # Si no hay descripción, usamos el título como fallback
            evento['descripcion_completa'] = f"Entradas para {evento['titulo']}. Más información en el sitio oficial."
        
        if 'lugar_detallado' not in evento:
            evento['lugar_detallado'] = "Montevideo"

    # ---------------------------------------------------------
    # 4. EXPORTAR A LA WEB
    # ---------------------------------------------------------
    # Ajusta esta ruta según tu estructura de carpetas nueva
    output_dir = '../mvdeo-app/src/data' 
    
    # Crear carpeta si no existe (por si borraste la web sin querer)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    output_file = os.path.join(output_dir, 'eventos.json')
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(lista_final, f, indent=4, ensure_ascii=False)

    print("-" * 50)
    print(f"🚀 ¡LISTO! Archivo maestro generado en: {output_file}")
    print(f"📊 Total eventos: {len(lista_final)}")
    print("-" * 50)

if __name__ == "__main__":
    combinar_bases_de_datos()