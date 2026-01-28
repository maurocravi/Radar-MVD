import asyncio
from playwright.async_api import async_playwright
import json
import re

def limpiar_html(texto):
    """Limpia tags HTML y entidades de un texto"""
    if not texto:
        return ""
    # Remover tags HTML
    texto = re.sub(r'<[^>]+>', ' ', texto)
    # Reemplazar entidades HTML comunes
    texto = texto.replace('&nbsp;', ' ')
    texto = texto.replace('&amp;', '&')
    texto = texto.replace('&lt;', '<')
    texto = texto.replace('&gt;', '>')
    texto = texto.replace('&quot;', '"')
    # Limpiar espacios múltiples
    texto = re.sub(r'\s+', ' ', texto)
    return texto.strip()
async def enriquecer_redtickets():
    # 1. Cargar la lista preliminar
    try:
        with open('redtickets_raw.json', 'r', encoding='utf-8') as f:
            eventos = json.load(f)
    except FileNotFoundError:
        print("❌ No encontré 'redtickets_raw.json'. Corre el scraper de lista primero.")
        return

    print(f"📂 Se cargaron {len(eventos)} eventos de RedTickets.")

    # ⚠️ MODO PRUEBA deshabilitado - procesando todos los eventos
    # cola_de_trabajo = eventos[:10]
    
    eventos_completos = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        for i, evento in enumerate(eventos):
            url = evento['url']
            print(f"[{i+1}/{len(eventos)}] 🕵️‍♀️ RedTickets: {evento['titulo']}...")

            try:
                await page.goto(url, timeout=20000)
                await page.wait_for_load_state("domcontentloaded")
                await page.wait_for_timeout(2000)

                # --- EXTRACCIÓN DE DETALLES ---
                datos_extra = await page.evaluate('''() => {
                    const datos = {
                        fecha: "",
                        lugar: "",
                        descripcion: ""
                    };

                    // 1. Fecha - buscar en span.EventInfo o en la tabla de info
                    const fechaSpan = document.querySelector('span.EventInfo.Level2EventInfo, span.EventInfo');
                    if (fechaSpan) {
                        datos.fecha = fechaSpan.innerText.trim();
                    }
                    
                    // También buscar en la tabla si existe
                    const tableInfo = document.querySelector('.TableEventInfo');
                    if (tableInfo) {
                        // Buscar campos por label
                        const labels = tableInfo.querySelectorAll('label');
                        labels.forEach(label => {
                            const labelText = label.innerText.toLowerCase();
                            const valueContainer = label.closest('.form-group');
                            if (valueContainer) {
                                const value = valueContainer.querySelector('.form-control-static span, textarea, input');
                                if (value) {
                                    const valueText = value.innerText || value.value || "";
                                    if (labelText.includes('fecha')) {
                                        datos.fecha = valueText.trim();
                                    } else if (labelText.includes('lugar') || labelText.includes('location')) {
                                        datos.lugar = valueText.trim();
                                    }
                                }
                            }
                        });
                    }

                    // 2. Lugar - buscar en el segundo span.EventInfo o en elementos de ubicación
                    const infoSpans = document.querySelectorAll('span.EventInfo');
                    if (infoSpans.length > 1) {
                        datos.lugar = infoSpans[1].innerText.trim();
                    }
                    
                    // Buscar también en elementos de mapa/ubicación
                    const locationEl = document.querySelector('.location, .venue, .place, [class*="location"], [class*="venue"]');
                    if (locationEl && !datos.lugar) {
                        datos.lugar = locationEl.innerText.trim();
                    }



                    // 4. Descripción - buscar en div.col-xs-12.RowPadding que contiene los párrafos
                    const rowPadding = document.querySelector('div.col-xs-12.RowPadding');
                    if (rowPadding) {
                        // Extraer todo el texto de los p y ul dentro
                        const parrafos = rowPadding.querySelectorAll('p');
                        const listas = rowPadding.querySelectorAll('ul');
                        let textoCompleto = "";
                        
                        parrafos.forEach(p => {
                            const texto = p.innerText.trim();
                            if (texto && texto.length > 1) {
                                textoCompleto += texto + " ";
                            }
                        });
                        
                        listas.forEach(ul => {
                            const items = ul.querySelectorAll('li');
                            items.forEach(li => {
                                textoCompleto += "- " + li.innerText.trim() + " ";
                            });
                        });
                        
                        datos.descripcion = textoCompleto.trim();
                    }
                    
                    // Fallback 1: Buscar en meta tag og:description (más confiable)
                    if (!datos.descripcion) {
                        const ogDesc = document.querySelector('meta[property="og:description"]');
                        if (ogDesc && ogDesc.content) {
                            datos.descripcion = ogDesc.content.trim();
                        }
                    }
                    
                    // Fallback 2: buscar el párrafo más largo si no hay nada
                    if (!datos.descripcion) {
                        const paragraphs = document.querySelectorAll('p');
                        let maxP = "";
                        paragraphs.forEach(p => {
                            const text = p.innerText.trim();
                            if (text.length > maxP.length && text.length > 50) {
                                maxP = text;
                            }
                        });
                        datos.descripcion = maxP;
                    }



                    return datos;
                }''')

                # Agregamos los datos nuevos al objeto evento
                evento['fecha_detalle'] = datos_extra['fecha'] if datos_extra['fecha'] else evento.get('fecha', '')
                evento['lugar_detallado'] = datos_extra['lugar'] if datos_extra['lugar'] else evento.get('lugar_detallado', '')
                evento['descripcion_completa'] = limpiar_html(datos_extra['descripcion'])
                
                eventos_completos.append(evento)
                
            except Exception as e:
                print(f"⚠️ Error leyendo {url}: {e}")
                # Guardamos lo que tenemos para no perder el evento
                eventos_completos.append(evento)

        await browser.close()

    # Guardamos el resultado enriquecido
    with open('redtickets_full.json', 'w', encoding='utf-8') as f:
        json.dump(eventos_completos, f, indent=4, ensure_ascii=False)
    
    print(f"✅ ¡RedTickets Enriquecido! {len(eventos_completos)} eventos guardados en 'redtickets_full.json'")

if __name__ == "__main__":
    asyncio.run(enriquecer_redtickets())