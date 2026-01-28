import asyncio
from playwright.async_api import async_playwright
import json
from bs4 import BeautifulSoup

async def obtener_redtickets():
    # URLs BASE de categorías
    urls_categorias = [
        ("https://redtickets.uy/categoria/3/M%C3%BAsica", "Música"),
        ("https://redtickets.uy/categoria/10/Carnaval", "Carnaval"),
        ("https://redtickets.uy/categoria/6/Teatro", "Teatro"),
        ("https://redtickets.uy/categoria/32/Turismo", "Turismo"),
        ("https://redtickets.uy/categoria/7/Especiales", "Especiales"),
        ("https://redtickets.uy/categoria/2/Deportes", "Deportes"),
        ("https://redtickets.uy/categoria/9/Fiestas", "Fiestas"),
        ("https://redtickets.uy/categoria/1/Familiares", "Familiares"),
        ("https://redtickets.uy/categoria/5/Conferencias", "Conferencias"),
        ("https://redtickets.uy/categoria/28/Afiliados", "Afiliados"),
        ("https://redtickets.uy/categoria/30/Festivales", "Festivales"),
        ("https://redtickets.uy/categoria/4/Cursos", "Cursos"),
        ("https://redtickets.uy/categoria/8/F%C3%BAtbol", "Futbol"),
        ("https://redtickets.uy/categoria/13/Empresarial", "Empresarial"),
        ("https://redtickets.uy/categoria/12/Giras", "Giras"),
    ]
    
    todos_los_eventos = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        for url_base, nombre_categoria in urls_categorias:
            print(f"📡 Analizando categoría: {nombre_categoria} ...")
            
            # --- FASE 1: Procesar la Página 1 (URL Base) ---
            paginas_a_visitar = [url_base]
            
            # --- FASE 2: Generar las siguientes páginas (Índices 1 al 10 por seguridad) ---
            # Asumimos que no habrá más de 10 páginas por categoría, pero puedes subirlo.
            # El índice 1 corresponde a la Página 2 visualmente.
            for i in range(1, 11): 
                paginas_a_visitar.append(f"{url_base}/{i}")

            hay_eventos_en_categoria = True
            
            for current_url in paginas_a_visitar:
                if not hay_eventos_en_categoria:
                    break

                # Mostrar visualmente qué página es (si tiene número o es la base)
                es_pagina_1 = current_url == url_base
                etiqueta_pag = "Página 1" if es_pagina_1 else f"Página {current_url.split('/')[-1].strip()}" # Muestra "Página 1", "Página 2"...
                
                print(f"   ➡️  Visitando {etiqueta_pag} ({current_url})...")
                
                try:
                    await page.goto(current_url, timeout=30000)
                    await page.wait_for_timeout(1000) 

                    content = await page.content()
                    soup = BeautifulSoup(content, 'html.parser')
                    
                    tarjetas = soup.select('div.card-inner')

                    # SI NO HAY TARJETAS -> FIN DE LA CATEGORÍA
                    if not tarjetas:
                        print(f"   ⛔ {etiqueta_pag} vacía. Fin de {nombre_categoria}.")
                        hay_eventos_en_categoria = False
                        break 
                    
                    eventos_nuevos_count = 0

                    for tarjeta in tarjetas:
                        try:
                            # --- (MISMA LÓGICA DE EXTRACCIÓN QUE ANTES) ---
                            titulo_tag = tarjeta.select_one('span.EventTitle')
                            info_tags = tarjeta.select('span.EventInfo')
                            fecha_tag = info_tags[0] if len(info_tags) > 0 else None
                            lugar_tag = info_tags[1] if len(info_tags) > 1 else None
                            img_tag = tarjeta.select_one('img.lazy') or tarjeta.select_one('img')
                            link_tag = tarjeta.select_one('a[href*="/evento/"]')

                            if titulo_tag and link_tag:
                                raw_href = link_tag['href']
                                full_url = "https://redtickets.uy" + raw_href if not raw_href.startswith('http') else raw_href
                                
                                img_src = ""
                                if img_tag:
                                    img_src = img_tag.get('data-src') or img_tag.get('src', '')
                                    if img_src and not img_src.startswith('http'):
                                        img_src = "https://redtickets.uy" + img_src

                                evento = {
                                    "titulo": titulo_tag.get_text(strip=True),
                                    "fecha": fecha_tag.get_text(strip=True) if fecha_tag else "Ver fecha",
                                    "url": full_url,
                                    "imagen": img_src,
                                    "origen": "RedTickets",
                                    "categoria": nombre_categoria,
                                    "lugar_detallado": lugar_tag.get_text(strip=True) if lugar_tag else "Ver en RedTickets",
                                    "descripcion_completa": "" 
                                }
                                
                                # Evitar duplicados
                                if not any(d['url'] == full_url for d in todos_los_eventos):
                                    todos_los_eventos.append(evento)
                                    eventos_nuevos_count += 1

                        except Exception as e:
                            continue
                    
                    print(f"      ✅ +{eventos_nuevos_count} eventos nuevos encontrados.")

                except Exception as e:
                    print(f"❌ Error en {current_url}: {e}")
                    continue

        await browser.close()

    with open('redtickets_raw.json', 'w', encoding='utf-8') as f:
        json.dump(todos_los_eventos, f, indent=4, ensure_ascii=False)
    
    print(f"🏆 ¡MISIÓN CUMPLIDA! RedTickets: {len(todos_los_eventos)} eventos totales.")

if __name__ == "__main__":
    asyncio.run(obtener_redtickets())