import asyncio
from playwright.async_api import async_playwright
import json
from bs4 import BeautifulSoup
import time

async def obtener_eventos_con_scroll():
    # URLs con tuplas (url, categoria) para asignar categoría correcta
    urls_categorias = [
        ("https://tickantel.com.uy/inicio/buscar_categoria?14&cat_id=2", "Música"),
        ("https://tickantel.com.uy/inicio/buscar_categoria?15&cat_id=1", "Teatro"),
        ("https://tickantel.com.uy/inicio/buscar_categoria?11&cat_id=6", "Deportes"),
        ("https://tickantel.com.uy/inicio/buscar_categoria?5&cat_id=10", "Danza"),
        ("https://tickantel.com.uy/inicio/buscar_categoria?16&cat_id=7", "Otros"),
    ]

    todos_los_eventos = []

    async with async_playwright() as p:
        # Lanzamos un navegador (headless=True para que no abra ventana y sea rápido)
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        for url, nombre_categoria in urls_categorias:
            print(f"📡 Navegando a: {url} ({nombre_categoria})...")
            try:
                await page.goto(url, timeout=60000)
                
                # --- MAGIA DE SCROLL ---
                print("   ⬇️  Haciendo scroll para cargar todo...")
                last_height = await page.evaluate("document.body.scrollHeight")
                
                while True:
                    # Bajar hasta el final de la página
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    # Esperar a que carguen los nuevos eventos (ajusta si tu internet es lento)
                    await page.wait_for_timeout(2000) 
                    
                    new_height = await page.evaluate("document.body.scrollHeight")
                    if new_height == last_height:
                        # Si la altura no cambió, es que ya llegamos al final real
                        break
                    last_height = new_height
                    print("   ... cargando más eventos ...")
                
                # --- EXTRACCIÓN ---
                # Ahora que todo está cargado, le pedimos el HTML a Playwright
                content = await page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                # Usamos TUS selectores que ya sabemos que funcionan
                tarjetas = soup.select('div.block-grid-item') 
                if not tarjetas:
                    tarjetas = soup.select('div.card-content')

                print(f"   ✅ Se encontraron {len(tarjetas)} eventos en esta categoría.")

                for tarjeta in tarjetas:
                    try:
                        titulo_tag = tarjeta.select_one('.title') or tarjeta.select_one('h3')
                        fecha_tag = tarjeta.select_one('.date') or tarjeta.select_one('.auto-pf-date')
                        img_tag = tarjeta.select_one('img')
                        link_tag = tarjeta.select_one('a') or tarjeta.find_parent('a')

                        if titulo_tag and link_tag:
                            # --- CORRECCIÓN DE URL ---
                            raw_href = link_tag['href']
                            
                            # 1. Si empieza con punto (./espectaculo), se lo quitamos
                            if raw_href.startswith('.'):
                                raw_href = raw_href[1:] 
                            
                            # 2. Ahora sí, si empieza con /, le pegamos el dominio
                            if raw_href.startswith('/'):
                                full_url = "https://tickantel.com.uy/inicio" + raw_href
                            elif raw_href.startswith('http'):
                                full_url = raw_href
                            else:
                                full_url = "https://tickantel.com.uy/inicio" + raw_href
                            
                            # Tu lógica de limpieza de Imagen
                            img_src = img_tag['src'] if img_tag else ""
                            if img_src.startswith('/'):
                                img_src = "https://tickantel.com.uy" + img_src

                            titulo_raw = titulo_tag.get_text(strip=True)

                            evento = {
                                "titulo": titulo_raw,
                                "fecha": fecha_tag.get_text(separator=' ', strip=True) if fecha_tag else "Ver fecha",
                                "url": full_url,
                                "imagen": img_src,
                                "origen": "Tickantel",
                                "categoria": nombre_categoria  # Categoría según la URL de origen
                            }

                            # Evitar duplicados exactos de URL
                            if not any(d['url'] == full_url for d in todos_los_eventos):
                                todos_los_eventos.append(evento)

                    except Exception as e:
                        continue

            except Exception as e:
                print(f"❌ Error procesando {url}: {e}")

        await browser.close()

    return todos_los_eventos

if __name__ == "__main__":
    print("🚀 Iniciando scraper con motor de navegador...")
    # Python async boilerplate
    data = asyncio.run(obtener_eventos_con_scroll())
    
    with open('tickantel_raw.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    
    print(f"🏆 ¡MISIÓN CUMPLIDA! Se capturaron {len(data)} eventos totales.")