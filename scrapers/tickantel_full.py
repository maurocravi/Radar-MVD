import asyncio
from playwright.async_api import async_playwright
import json

async def enriquecer_eventos():
    # 1. Cargamos la lista que ya conseguiste
    try:
        with open('tickantel_raw.json', 'r', encoding='utf-8') as f:
            eventos = json.load(f)
    except FileNotFoundError:
        print("❌ No encontré 'tickantel_raw.json'. Corre el script anterior primero.")
        return

    print(f"📂 Se cargaron {len(eventos)} eventos para procesar.")

    # ⚠️ MODO PRUEBA: Solo hacemos los primeros 5 para ver si funciona
    # Cuando valides que los selectores están bien, borra esta línea:
    #cola_de_trabajo = eventos[:5] 
    
    # Lista final enriquecida
    eventos_completos = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True) # Pon headless=False si quieres ver cómo navega
        page = await browser.new_page()

        for i, evento in enumerate(eventos):
            url = evento['url']
            print(f"[{i+1}/{len(eventos)}] 🕵️‍♀️ Analizando: {evento['titulo']}...")

            try:
                # Navegar con un timeout seguro (por si la página se cuelga)
                await page.goto(url, timeout=15000)
                
                # --- AQUÍ OCURRE LA MAGIA DEL DETALLE ---
                
                # Extraemos toda la info estructurada usando un solo evaluate para ser más eficientes
                datos_extra = await page.evaluate('''() => {
                    const datos = {
                        fecha: "",
                        lugar: ""
                    };

                    // Helper para buscar texto basado en el label (strong)
                    const buscarPorLabel = (textoLabel) => {
                        const strongs = Array.from(document.querySelectorAll('strong'));
                        const target = strongs.find(s => s.innerText.includes(textoLabel));
                        return target ? target : null;
                    };

                    // 1. Fecha
                    const labelFecha = buscarPorLabel("Fecha");
                    if (labelFecha) {
                        // La estructura es <li><strong>Fecha</strong><span>...</span></li>
                        // A veces el span está al lado
                         const container = labelFecha.closest('li');
                         if (container) {
                             datos.fecha = container.innerText.replace("Fecha", "").trim();
                         }
                    }

                    // 2. Lugar
                    // Estructura: <li><ul class="list-inline"><strong>Lugar</strong><li class="list-inline-item"><span>Teatro Solís</span>...
                    const labelLugar = buscarPorLabel("Lugar");
                    if (labelLugar) {
                         const container = labelLugar.closest('ul'); // El strong está dentro de un ul list-inline
                         if (container) {
                             const itemLugar = container.querySelector('.list-inline-item span');
                             if (itemLugar) datos.lugar = itemLugar.innerText.trim();
                         }
                    }



                    // 5. Condiciones Especiales
                    // Estructura: <li class="list-condiciones"> ... <strong>Condiciones especiales</strong> ... </li>
                    const itemCondiciones = document.querySelector('li.list-condiciones');
                    if (itemCondiciones) {
                        // Limpiamos el texto "Condiciones especiales" si aparece
                        let texto = itemCondiciones.innerText.trim();
                        texto = texto.replace("Condiciones especiales", "").trim();
                        datos.condiciones = texto;
                    }

                    return datos;
                }''')

                # Agregamos los datos nuevos al objeto evento
                evento['fecha_detalle'] = datos_extra['fecha']
                evento['lugar_detallado'] = datos_extra['lugar'] if datos_extra['lugar'] else evento.get('lugar', '')
                evento['condiciones_especiales'] = datos_extra.get('condiciones', '')
                
                # Un pequeño descanso para no saturar
                eventos_completos.append(evento)
                
            except Exception as e:
                print(f"⚠️ Error en {url}: {e}")
                # Guardamos el evento igual, aunque sea sin detalles extra
                eventos_completos.append(evento)

        await browser.close()

    # Guardamos el resultado FINAL
    with open('tickantel_full.json', 'w', encoding='utf-8') as f:
        json.dump(eventos_completos, f, indent=4, ensure_ascii=False)
    
    print("✅ ¡Proceso terminado! Revisa 'tickantel_full.json'")

if __name__ == "__main__":
    asyncio.run(enriquecer_eventos())