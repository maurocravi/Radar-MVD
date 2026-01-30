#!/bin/bash

echo "📡 Iniciando actualización de Radar MVD..."

# 1. Entrar a la carpeta de scrapers
cd scrapers

# 2. Activar entorno virtual (Si usas uno, descomenta la siguiente línea)
source venv/bin/activate 

# ---------------------------------------------------------
# FASE 1: TICKANTEL
# ---------------------------------------------------------
echo "🔵 [1/5] Obteniendo lista de Tickantel..."
python3 tickantel_raw.py

echo "🔵 [2/5] Enriqueciendo detalles de Tickantel..."
python3 tickantel_full.py

# ---------------------------------------------------------
# FASE 2: REDTICKETS
# ---------------------------------------------------------
echo "🔴 [3/5] Obteniendo lista de RedTickets (Paginado)..."
python3 redtickets_raw.py

echo "🔴 [4/5] Enriqueciendo detalles de RedTickets..."
python3 redtickets_full.py

# ---------------------------------------------------------
# FASE 3: FUSIÓN
# ---------------------------------------------------------
echo "🟣 [5/5] Combinando datos y exportando a la web..."
python3 combinar_datos.py

# ---------------------------------------------------------
# FASE 4: WEB
# ---------------------------------------------------------
echo "✅ Datos actualizados en 'src/data/eventos.json'."

# Volver a la raíz y entrar a la carpeta de la app
cd ../mvdeo-app

# Opcional: Si quieres que se abra el servidor de desarrollo automáticamente
# echo "🚀 Levantando servidor Astro..."
# npm run dev

echo "🏆 ¡Proceso finalizado con éxito!"