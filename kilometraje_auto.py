
import time
import random
import logging
import os
from datetime import datetime, timedelta

import pandas as pd
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
import undetected_chromedriver as uc



CONFIG = {
    "username": "860063875",
    "password": "73+e$zOs1+O@I",
    "login_url": "https://login.atlasola.com.co/?redirect_uri=https:%2F%2Fnuevo.atlasola.com.co%2F",
    "report_url": "https://nuevo.atlasola.com.co/index.php/kilometers-traveled",
    
   
    "start_date": "2025-10-15",
    "end_date": "2025-11-30",
    
    
    "page_load_timeout": 30,
    "table_load_timeout": 120,  
    "element_timeout": 20,
}


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
]


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)



STEALTH_JS = """
// Ocultar navigator.webdriver
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined,
    configurable: true
});

// Ocultar propiedades de Chrome DevTools Protocol
window.chrome = {
    runtime: {},
    loadTimes: function() {},
    csi: function() {},
    app: {}
};

// Sobreescribir navigator.plugins para parecer navegador real
Object.defineProperty(navigator, 'plugins', {
    get: () => [
        { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer', description: 'Portable Document Format' },
        { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai', description: '' },
        { name: 'Native Client', filename: 'internal-nacl-plugin', description: '' }
    ]
});

// Ocultar que se ejecuta en modo automatizado
Object.defineProperty(navigator, 'languages', {
    get: () => ['es-ES', 'es', 'en-US', 'en']
});

// Prevenir detección por permissions
const originalQuery = window.navigator.permissions.query;
window.navigator.permissions.query = (parameters) => (
    parameters.name === 'notifications' ?
    Promise.resolve({ state: Notification.permission }) :
    originalQuery(parameters)
);

// Ocultar stack de errores que revela automatización
const originalError = Error;
Error = function(...args) {
    const error = new originalError(...args);
    const stack = error.stack;
    if (stack && stack.includes('selenium') || stack && stack.includes('webdriver')) {
        error.stack = stack.replace(/selenium|webdriver/gi, '');
    }
    return error;
};
"""


def iniciar_navegador():
    """Inicializa Chrome con configuración anti-detección avanzada."""
    options = uc.ChromeOptions()
    
   
    options.add_argument("--start-maximized")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
   
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-extensions")
    
  
    user_agent = random.choice(USER_AGENTS)
    options.add_argument(f"user-agent={user_agent}")
    logger.info(f"User-Agent seleccionado: {user_agent[-50:]}")
    
   
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-notifications")
    options.add_argument("--lang=es-ES,es")
    
    
    alturas = [900, 1080, 1050, 1024]
    anchuras = [1920, 1680, 1600, 1536]
    options.add_argument(f"--window-size={random.choice(anchuras)},{random.choice(alturas)}")
    
    # NOTA: undetected_chromedriver ya maneja internamente:
    # - excludeSwitches (enable-automation, enable-logging)
    # - useAutomationExtension = False
    # Por lo tanto NO se deben agregar aquí (causa error de compatibilidad)
    
    # Inicializar driver con undetected-chromedriver
    driver = uc.Chrome(options=options, use_subprocess=True)
    
    # Inyectar script de stealth después de cada navegación
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": STEALTH_JS})
    
    
    driver.implicitly_wait(5)
    
    logger.info("✓ Navegador iniciado con configuración anti-detección")
    return driver


def espera_humana(min_seg=1, max_seg=3, descripcion="espera"):
    """Simula comportamiento humano con delays aleatorios y distribución triangular."""
    medio = (min_seg + max_seg) / 2
    tiempo = random.triangular(min_seg, max_seg, medio)
    
    
    if random.random() < 0.05:
        tiempo += random.uniform(0.5, 2.0)
    
    time.sleep(tiempo)


def micro_pausa():
    """Pequeña pausa aleatoria entre acciones (más corta que espera_humana)."""
    time.sleep(random.uniform(0.1, 0.4))


def escribir_humano(elemento, texto, min_delay=0.05, max_delay=0.2, con_errores=False):
    """Escribe texto caracter por caracter con velocidad variable y errores opcionales."""
    try:
        elemento.click()
        time.sleep(random.uniform(0.15, 0.5))
        elemento.clear()
        time.sleep(random.uniform(0.05, 0.15))
        
        texto_a_escribir = texto
        
       
        if con_errores and len(texto) > 5 and random.random() < 0.15:
            pos_error = random.randint(2, len(texto) - 2)
            texto_a_escribir = texto[:pos_error] + random.choice('asdfghjkl') + texto[pos_error:]
            
            
            for char in texto_a_escribir[:pos_error + 1]:
                elemento.send_keys(char)
                time.sleep(random.uniform(min_delay, max_delay))
            
            
            time.sleep(random.uniform(0.3, 0.8))
            
           
            elemento.send_keys(Keys.BACKSPACE)
            time.sleep(random.uniform(0.1, 0.3))
            
            
            texto_a_escribir = texto[pos_error:]
        
        for i, char in enumerate(texto_a_escribir):
            elemento.send_keys(char)
            
            
            delay = random.uniform(min_delay, max_delay)
            
            
            if i < 3:
                delay *= 1.3
            
            time.sleep(delay)
            
           
            if random.random() < 0.08:
                time.sleep(random.uniform(0.25, 0.6))
                
        
        time.sleep(random.uniform(0.3, 0.9))
        
    except Exception as e:
        logger.warning(f"Error en escritura humana: {e}")
        try:
            elemento.clear()
            elemento.send_keys(texto)
        except:
            pass


def scroll_humano(driver, direccion="down", cantidad=None):
    """Realiza scroll suave simulando lectura."""
    try:
        if not cantidad:
            cantidad = random.randint(200, 600)
            
        if direccion == "up":
            cantidad = -cantidad
        
    
        driver.execute_script(f"window.scrollBy({{top: {cantidad}, behavior: 'smooth'}})")
        time.sleep(random.uniform(0.5, 1.5))
        
        
        if random.random() < 0.2:
            ajuste = random.randint(-50, 50)
            driver.execute_script(f"window.scrollBy({{top: {ajuste}, behavior: 'smooth'}})")
            time.sleep(random.uniform(0.2, 0.5))
        
    except Exception:
        pass


def click_humano(driver, elemento, descripcion="elemento"):
    """Hace click en un elemento simulando comportamiento humano realista."""
    try:
        
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", elemento)
        time.sleep(random.uniform(0.4, 0.9))
        
        
        time.sleep(random.uniform(0.2, 0.6))
        
        
        try:
            actions = ActionChains(driver)
            actions.move_to_element(elemento)
            actions.pause(random.uniform(0.1, 0.3))
            actions.click()
            actions.perform()
        except Exception:
            
            elemento.click()
        
        
        time.sleep(random.uniform(0.3, 0.7))
        
        return True
        
    except Exception as e:
        logger.warning(f"Error en click humano ({descripcion}): {e}")
        
        try:
            driver.execute_script("arguments[0].click();", elemento)
            time.sleep(random.uniform(0.2, 0.5))
            return True
        except:
            return False


def simular_comportamiento_ocioso(driver, duracion=2):
    """Simula comportamiento de usuario ocioso (leyendo la página)."""
    tiempo_inicio = time.time()
    
    while time.time() - tiempo_inicio < duracion:
        accion = random.choice(['scroll_mini', 'pausa', 'nada'])
        
        if accion == 'scroll_mini':
            scroll_humano(driver, random.choice(['up', 'down']), random.randint(30, 100))
        elif accion == 'pausa':
            time.sleep(random.uniform(0.5, 1.5))
        else:
            time.sleep(random.uniform(0.3, 0.8))


def esperar_overlay_desaparezca(driver, timeout=30):
    """Espera a que el overlay de carga desaparezca."""
    try:
        WebDriverWait(driver, timeout).until(
            EC.invisibility_of_element_located((By.CSS_SELECTOR, ".blockUI.blockOverlay, .blockUI, .loading-overlay"))
        )
        return True
    except TimeoutException:
        
        try:
            driver.execute_script("""
                var overlays = document.querySelectorAll('.blockUI, .blockOverlay, .loading-overlay');
                overlays.forEach(function(el) { el.remove(); });
            """)
        except:
            pass
        return False



def verificar_login_exitoso(driver):
    """Verifica que el login fue exitoso."""
    try:
        if "login" in driver.current_url.lower():
            try:
                error_msg = driver.find_element(By.CSS_SELECTOR, ".alert-danger, .error-message, .text-danger")
                if error_msg.is_displayed():
                    logger.error(f"Error de login detectado: {error_msg.text}")
                    return False
            except NoSuchElementException:
                pass
            return False
        return "login" not in driver.current_url.lower()
    except Exception as e:
        logger.warning(f"Error verificando login: {e}")
        return False


def hacer_login(driver, max_intentos=3):
    """Realiza el login en el portal."""
    for intento in range(1, max_intentos + 1):
        logger.info(f"Intento de login {intento}/{max_intentos}...")
        
        try:
            driver.get(CONFIG["login_url"])
            wait = WebDriverWait(driver, CONFIG["page_load_timeout"])
            espera_humana(1.5, 3.0, "carga página login")
            
            
            simular_comportamiento_ocioso(driver, random.uniform(1.5, 3))
            
            
            if "index.php" in driver.current_url or ("nuevo.atlasola" in driver.current_url and "login" not in driver.current_url):
                logger.info("Ya existe una sesión activa")
                return True

            
            try:
                user_field = wait.until(EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "input[type='text'], input[type='email'], input:not([type='password']):not([type='hidden']):not([type='submit'])")
                ))
                pass_field = driver.find_element(By.CSS_SELECTOR, "input[type='password']")
                login_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit'], button")
            except (NoSuchElementException, TimeoutException):
                user_field = wait.until(EC.presence_of_element_located((By.ID, "signin_username")))
                pass_field = driver.find_element(By.ID, "signin_password")
                login_btn = driver.find_element(By.XPATH, "//input[@type='submit']")

            
            escribir_humano(user_field, CONFIG["username"])
            espera_humana(0.5, 1.0, "entre campos")
            
            escribir_humano(pass_field, CONFIG["password"])
            espera_humana(0.8, 1.5, "antes de click")
            
            scroll_humano(driver, "down", 100)
            
            
            click_humano(driver, login_btn, "botón login")
            logger.info("Credenciales enviadas, esperando redirección...")
            
            
            try:
                WebDriverWait(driver, 30).until(
                    lambda d: "index.php" in d.current_url or 
                              ("nuevo.atlasola" in d.current_url and "login" not in d.current_url)
                )
            except TimeoutException:
                logger.warning("Timeout esperando redirección")
            
            espera_humana(1.5, 3.0, "post-login")
            
            if verificar_login_exitoso(driver):
                logger.info("✓ Login verificado exitosamente")
                return True
                    
        except Exception as e:
            logger.error(f"Error en intento {intento}: {e}")
        
        if intento < max_intentos:
            espera_humana(2, 4, "antes de reintentar login")
            driver.delete_all_cookies()
    
    raise Exception("No se pudo iniciar sesión después de múltiples intentos")



def aplicar_filtros(driver, fecha_inicio, fecha_fin):
    """Aplica los filtros de fecha y usuario de forma autónoma."""
    wait = WebDriverWait(driver, CONFIG["element_timeout"])
    
    esperar_overlay_desaparezca(driver, 15)
    
    inicio_str = fecha_inicio.strftime("%Y-%m-%d %H:%M:%S")
    fin_str = fecha_fin.strftime("%Y-%m-%d %H:%M:%S")
    
    logger.info(f"Aplicando filtros: {inicio_str} → {fin_str}")
    
    
    try:
        items_seleccionados = driver.find_elements(By.CSS_SELECTOR, ".selected-items .item-remove, .selected-list .remove, [class*='selected'] .close, .remove-item, .delete-item")
        for item in items_seleccionados:
            try:
                click_humano(driver, item, "remover item seleccionado")
                micro_pausa()
            except:
                pass
    except:
        pass
    
    
    try:
        input_desde = wait.until(EC.presence_of_element_located((By.ID, "kilometers_traveled_form_filter_date_from")))
        input_hasta = driver.find_element(By.ID, "kilometers_traveled_form_filter_date_to")
    except:
        input_desde = wait.until(EC.presence_of_element_located((By.NAME, "kilometers_traveled_form_filter[date_from]")))
        input_hasta = driver.find_element(By.NAME, "kilometers_traveled_form_filter[date_to]")
    
    
    def set_date_smart(element, value):
        from selenium.webdriver.common.keys import Keys
        try:
            
            driver.execute_script("arguments[0].removeAttribute('readonly');", element)
            
            
            try:
                element.click()
                
                element.send_keys(Keys.CONTROL + "a")
                element.send_keys(Keys.DELETE)
                time.sleep(0.1)
                
                escribir_humano(element, value, 0.03, 0.1)
                time.sleep(0.2)
                element.send_keys(Keys.TAB)
            except:
                pass
            
        except Exception:
            pass
            
        
        try:
           
            driver.execute_script("""
                var el = arguments[0];
                var val = arguments[1];
                if (el) {
                    el.value = val;
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                    el.dispatchEvent(new Event('blur', { bubbles: true }));
                }
            """, element, value)
        except Exception as e:
            logger.error(f"Error forzando fecha con JS: {e}")

    set_date_smart(input_desde, inicio_str)
    espera_humana(0.5, 1.5, "entre fechas")
    set_date_smart(input_hasta, fin_str)
    
    espera_humana(1.0, 2.0, "despues de fechas")
    # Buscar usuario guayepo
    # Esperar overlay y reintentar hasta 3 veces
    max_intentos_busqueda = 3
    input_buscador = None
    
    for intento_busq in range(max_intentos_busqueda):
        try:
            # Esperar que cualquier overlay desaparezca
            esperar_overlay_desaparezca(driver, 15)
            time.sleep(0.5)  # Pequeña pausa adicional
            
            # Verificar nuevamente que no haya overlay
            try:
                overlay = driver.find_element(By.CSS_SELECTOR, ".blockUI.blockOverlay")
                if overlay.is_displayed():
                    logger.info(f"Overlay detectado, esperando... (intento {intento_busq + 1})")
                    time.sleep(2)
                    esperar_overlay_desaparezca(driver, 15)
            except NoSuchElementException:
                pass  # No hay overlay, podemos continuar
            
            input_buscador = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input.search")))
            
            scroll_humano(driver, "down", 50)
            
            # Intentar hacer click, si falla por overlay, reintentar
            try:
                click_humano(driver, input_buscador, "campo búsqueda")
                time.sleep(0.3)
                input_buscador.clear()
                time.sleep(0.2)
                # Escribir texto
                for char in "guayepo":
                    input_buscador.send_keys(char)
                    time.sleep(random.uniform(0.1, 0.3))
                break  # Éxito, salir del bucle
            except Exception as e:
                if "element click intercepted" in str(e).lower():
                    logger.warning(f"Click interceptado por overlay, reintentando... ({intento_busq + 1}/{max_intentos_busqueda})")
                    time.sleep(2)
                    continue
                raise
                
        except Exception as e:
            if intento_busq < max_intentos_busqueda - 1:
                logger.warning(f"Error en búsqueda (intento {intento_busq + 1}): {e}")
                time.sleep(2)
            else:
                raise
    
    try:
        
       
        logger.info("Esperando resultados de búsqueda...")
        espera_humana(2, 4, "espera dropdown búsqueda")
        
       
        try:
            
            resultado = driver.find_element(By.CSS_SELECTOR, ".ui-menu-item, .typeahead-result, li.active, .search-result")
            if resultado.is_displayed():
                resultado.click()
                logger.info("Seleccionado resultado de autocompletado")
        except:
            
            pass

        espera_humana(1, 2)
    except Exception as e:
        logger.warning(f"Error en buscador: {e}")
    
    
    esperar_overlay_desaparezca(driver, 10)
    try:
        
        btn_todos = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "add-all")))
        click_humano(driver, btn_todos, "botón Todos")
    except:
        try:
            btn_todos = driver.find_element(By.CSS_SELECTOR, "a.add-all, button.add-all")
            click_humano(driver, btn_todos, "botón Todos (fallback)")
        except Exception as e:
            logger.warning(f"Error haciendo click en botón Todos: {e}")
            
    micro_pausa()
    
    
    esperar_overlay_desaparezca(driver, 10)
    try:
        btn_aceptar = wait.until(EC.element_to_be_clickable((By.ID, "submit-filter")))
        click_humano(driver, btn_aceptar, "botón Aceptar")
    except:
        try:
            btn_aceptar = driver.find_element(By.CSS_SELECTOR, "#submit-filter, button[type='submit'].btn-primary")
            click_humano(driver, btn_aceptar, "botón Aceptar (fallback)")
        except Exception as e:
            logger.warning(f"Error en botón Aceptar: {e}")
    
    logger.info("Filtros aplicados, esperando carga de tabla...")


def seleccionar_50_registros(driver):
    """Selecciona 50 registros por página."""
    selectores = [
        (By.NAME, "grid-kilometers_length"),
        (By.CSS_SELECTOR, "select[name='grid-kilometers_length']"),
        (By.CSS_SELECTOR, "#grid-kilometers_length"),
        (By.CSS_SELECTOR, ".dataTables_length select"),
        (By.CSS_SELECTOR, "select[aria-controls='grid-kilometers']"),
    ]
    
    for selector in selectores:
        try:
            select_element = driver.find_element(*selector)
            
            
            try:
                from selenium.webdriver.support.ui import Select
                Select(select_element).select_by_value('50')
            except:
                
                driver.execute_script("""
                    arguments[0].value = '50';
                    arguments[0].dispatchEvent(new Event('change', { bubbles: true }));
                    arguments[0].dispatchEvent(new Event('input', { bubbles: true }));
                """, select_element)
                
            logger.info("Selector de 50 registros aplicado")
            espera_humana(0.8, 1.5, "después de seleccionar registros")
            return True
        except:
            continue
    
    logger.warning("No se encontró selector de registros")
    return False


def esperar_tabla_con_datos(driver, timeout=120):
    """Espera a que la tabla tenga datos reales."""
    logger.info("Esperando que la tabla cargue datos...")
    
    def tabla_tiene_datos(driver):
        try:
            esperar_overlay_desaparezca(driver, 5)
            tbody = driver.find_element(By.CSS_SELECTOR, "#grid-kilometers tbody")
            filas = tbody.find_elements(By.TAG_NAME, "tr")
            
            if len(filas) == 0:
                return False
            
            primera_fila = filas[0]
            texto_fila = primera_fila.text.lower()
            
            if "no data" in texto_fila or "no hay datos" in texto_fila:
                return False
            
            celdas = primera_fila.find_elements(By.TAG_NAME, "td")
            if len(celdas) >= 2 and celdas[0].text.strip():
                return True
            
            return False
        except:
            return False
    
    try:
        WebDriverWait(driver, timeout).until(tabla_tiene_datos)
        logger.info("✓ Tabla con datos detectada")
        return True
    except TimeoutException:
        logger.warning("Timeout esperando datos en tabla")
        return False


def extraer_datos_tabla(driver, fecha_str, jornada):
    """Extrae los datos de la tabla."""
    datos = []
    
    if jornada == "Diurna":
        hora_rango = "06:00 18:00"
    else:
        hora_rango = "18:00 06:00"
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        filas = driver.find_elements(By.CSS_SELECTOR, "#grid-kilometers tbody tr")
        
        for fila in filas:
            try:
                columnas = fila.find_elements(By.TAG_NAME, "td")
                
                if len(columnas) >= 4:
                    usuario = columnas[0].text.strip()
                    
                    if not usuario or "no data" in usuario.lower():
                        continue
                    
                    km_texto = columnas[1].text.strip().replace(' km', '').replace(',', '.')
                    total_asignaciones = columnas[2].text.strip()
                    total_registros = columnas[3].text.strip()
                    
                    try:
                        km_val = float(km_texto) if km_texto else 0.0
                    except ValueError:
                        km_val = 0.0
                    
                    datos.append({
                        "Fecha": fecha_str,
                        "Hora": hora_rango,
                        "Jornada": jornada,
                        "Usuario": usuario,
                        "Km_Recorridos": km_val,
                        "Total_Asignaciones": total_asignaciones,
                        "Total_Registros": total_registros,
                        "Timestamp_Extraccion": timestamp
                    })
            except StaleElementReferenceException:
                continue
                
    except Exception as e:
        logger.error(f"Error extrayendo datos: {e}")
    
    return datos


def extraer_todas_las_paginas(driver, fecha_str, jornada):
    """Extrae datos de todas las páginas."""
    todos_los_datos = []
    pagina_actual = 1
    
    while True:
        logger.info(f"  Extrayendo página {pagina_actual}...")
        datos_pagina = extraer_datos_tabla(driver, fecha_str, jornada)
        todos_los_datos.extend(datos_pagina)
        
        # Scroll para ver paginación
        scroll_humano(driver, "down", 300)
        
        try:
            btn_siguiente = driver.find_element(By.CSS_SELECTOR, ".paginate_button.next:not(.disabled)")
            if "disabled" in btn_siguiente.get_attribute("class"):
                break
            click_humano(driver, btn_siguiente, "botón siguiente página")
            espera_humana(1.5, 3.0, "cambio de página")
            esperar_overlay_desaparezca(driver, 10)
            pagina_actual += 1
        except NoSuchElementException:
            break
    
    logger.info(f"  Total: {len(todos_los_datos)} registros de {pagina_actual} página(s)")
    return todos_los_datos



def guardar_excel(nuevos_datos, fecha_str, jornada):
    """Guarda datos en Excel."""
    if not nuevos_datos:
        logger.warning("No hay datos para guardar")
        return
    
    df_nuevo = pd.DataFrame(nuevos_datos)
    archivo = f"reporte_guayepo_{fecha_str}_{jornada}.xlsx"
    
    def intentar_guardar(df, nombre_archivo):
        try:
            df.to_excel(nombre_archivo, index=False)
            logger.info(f"✓ Guardado: {nombre_archivo}")
            return True
        except PermissionError:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_alternativo = nombre_archivo.replace(".xlsx", f"_{timestamp}.xlsx")
            try:
                df.to_excel(nombre_alternativo, index=False)
                logger.warning(f"Guardado alternativo: {nombre_alternativo}")
                return True
            except Exception as e2:
                logger.error(f"Error guardando: {e2}")
                return False
        except Exception as e:
            logger.error(f"Error guardando Excel: {e}")
            return False
    
    if os.path.exists(archivo):
        try:
            df_existente = pd.read_excel(archivo)
            df_combinado = pd.concat([df_existente, df_nuevo], ignore_index=True)
            df_final = df_combinado.drop_duplicates(
                subset=["Fecha", "Jornada", "Usuario"],
                keep="last"
            )
            intentar_guardar(df_final, archivo)
        except:
            intentar_guardar(df_nuevo, archivo)
    else:
        intentar_guardar(df_nuevo, archivo)



def procesar_jornada(driver, fecha, jornada):
    """Procesa una jornada específica (Diurna o Nocturna)."""
    if jornada == "Diurna":
        fecha_inicio = fecha.replace(hour=6, minute=0, second=0)
        fecha_fin = fecha.replace(hour=17, minute=59, second=59)
    else:  
        fecha_inicio = fecha.replace(hour=18, minute=0, second=0)
        fecha_fin = (fecha + timedelta(days=1)).replace(hour=5, minute=59, second=59)
    
    fecha_str = fecha.strftime("%Y-%m-%d")
    logger.info(f"📅 Procesando {jornada} del {fecha_str}")
    
    
    max_reintentos = 2
    
    for intento in range(max_reintentos):
        try:
            
            if CONFIG["report_url"] not in driver.current_url:
                driver.get(CONFIG["report_url"])
                espera_humana(2, 4, "carga página reporte")
                simular_comportamiento_ocioso(driver, random.uniform(1, 2.5))
            
            
            if intento > 0:
                logger.warning(f"⚠️ Reintentando {jornada} (Intento {intento+1}/{max_reintentos})...")
                driver.refresh()
                espera_humana(3, 6, "después de refresh")
            
            esperar_overlay_desaparezca(driver, 20)
            
            
            aplicar_filtros(driver, fecha_inicio, fecha_fin)
            
            
            esperar_overlay_desaparezca(driver, 30)
            
            if esperar_tabla_con_datos(driver, CONFIG["table_load_timeout"]):
                
                if seleccionar_50_registros(driver):
                    espera_humana(1.5, 2.5, "después de seleccionar 50")
                    esperar_overlay_desaparezca(driver, 15)
                    
                    esperar_tabla_con_datos(driver, 30)
                
                
                datos = extraer_todas_las_paginas(driver, fecha_str, jornada)
                
                if datos:
                    guardar_excel(datos, fecha_str, jornada)
                    return len(datos)
                else:
                    logger.warning(f"Sin datos para {jornada} del {fecha_str}")
                    
                    return 0
            else:
                logger.warning(f"Timeout esperando tabla para {jornada} del {fecha_str}")
                # Si falla timeout, dejamos que el bucle continúe al siguiente reintento (que hará refresh)
                
        except Exception as e:
            logger.error(f"Error procesando {jornada} del {fecha_str} (Intento {intento+1}): {e}")
            # Dejar continuar al siguiente reintento
            espera_humana(1.5, 3, "antes de reintentar")

    return 0


def procesar_rango_fechas(driver):
    """Procesa todo el rango de fechas configurado."""
    fecha_inicio = datetime.strptime(CONFIG["start_date"], "%Y-%m-%d")
    fecha_fin = datetime.strptime(CONFIG["end_date"], "%Y-%m-%d")
    
    total_dias = (fecha_fin - fecha_inicio).days + 1
    logger.info(f"=" * 60)
    logger.info(f"PROCESANDO {total_dias} DÍAS")
    logger.info(f"Desde: {CONFIG['start_date']} hasta {CONFIG['end_date']}")
    logger.info(f"=" * 60)
    
    fecha_actual = fecha_inicio
    total_registros = 0
    dias_procesados = 0
    
    while fecha_actual <= fecha_fin:
        dias_procesados += 1
        logger.info(f"\n{'='*60}")
        logger.info(f"DÍA {dias_procesados}/{total_dias}: {fecha_actual.strftime('%Y-%m-%d')}")
        logger.info(f"{'='*60}")
        
        
        registros_diurna = procesar_jornada(driver, fecha_actual, "Diurna")
        total_registros += registros_diurna
        
        
        espera_humana(2, 4, "entre jornadas")
        simular_comportamiento_ocioso(driver, random.uniform(1, 2))
        
        
        registros_nocturna = procesar_jornada(driver, fecha_actual, "Nocturna")
        total_registros += registros_nocturna
        
        logger.info(f"Día completado: {registros_diurna + registros_nocturna} registros")
        
        fecha_actual += timedelta(days=1)
    
    return total_registros



if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("EXTRACCIÓN DE KILOMETRAJE - MODO AUTÓNOMO")
    logger.info("=" * 60)
    
    driver = iniciar_navegador()
    
    try:
       
        hacer_login(driver)
        
        
        total = procesar_rango_fechas(driver)
        
        logger.info("\n" + "=" * 60)
        logger.info("PROCESO COMPLETADO")
        logger.info(f"Total de registros extraídos: {total}")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.critical(f"Error fatal: {e}")
    finally:
        input("\nPresiona Enter para cerrar el navegador...")
        try:
            driver.quit()
        except OSError:
            
            pass
