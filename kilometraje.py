
import time
import logging
import os
from datetime import datetime

import pandas as pd
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
import undetected_chromedriver as uc


CONFIG = {
    "username": "860063875",
    "password": "73+e$zOs1+O@I",
    "login_url": "https://login.atlasola.com.co/?redirect_uri=https:%2F%2Fnuevo.atlasola.com.co%2F",
    "report_url": "https://nuevo.atlasola.com.co/index.php/kilometers-traveled",
    "output_file": "reporte_guayepo_final.xlsx",
}


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)



def iniciar_navegador():
    """Inicializa Chrome con configuración optimizada y anti-detección."""
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    
    # User-Agent realista
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # Inicializar driver con undetected-chromedriver
    driver = uc.Chrome(options=options, use_subprocess=True)
    driver.implicitly_wait(5)
    return driver


def verificar_login_exitoso(driver, timeout=30):
    """Verifica que el login fue exitoso buscando elementos post-login."""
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
    """Realiza el login en el portal con reintentos y verificación."""
    
    for intento in range(1, max_intentos + 1):
        logger.info(f"Intento de login {intento}/{max_intentos}...")
        
        try:
            driver.get(CONFIG["login_url"])
            wait = WebDriverWait(driver, 20)
            time.sleep(2)
            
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
                try:
                    user_field = wait.until(EC.presence_of_element_located((By.NAME, "email")))
                    pass_field = driver.find_element(By.NAME, "password")
                    login_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
                except (NoSuchElementException, TimeoutException):
                    user_field = wait.until(EC.presence_of_element_located((By.ID, "signin_username")))
                    pass_field = driver.find_element(By.ID, "signin_password")
                    login_btn = driver.find_element(By.XPATH, "//input[@type='submit']")

            user_field.clear()
            user_field.send_keys(CONFIG["username"])
            time.sleep(0.5)
            pass_field.clear()
            pass_field.send_keys(CONFIG["password"])
            time.sleep(0.5)
            
            driver.execute_script("arguments[0].click();", login_btn)
            logger.info("Credenciales enviadas, esperando redirección...")
            
            try:
                WebDriverWait(driver, 30).until(
                    lambda d: "index.php" in d.current_url or 
                              ("nuevo.atlasola" in d.current_url and "login" not in d.current_url)
                )
            except TimeoutException:
                logger.warning("Timeout esperando redirección después del login")
            
            time.sleep(2)
            
            if verificar_login_exitoso(driver):
                logger.info("✓ Login verificado exitosamente")
                return True
            else:
                logger.warning(f"Login no verificado en intento {intento}")
                    
        except Exception as e:
            logger.error(f"Error en intento {intento}: {e}")
        
        if intento < max_intentos:
            logger.info(f"Reintentando en 3 segundos...")
            time.sleep(3)
            driver.delete_all_cookies()
    
    raise Exception("No se pudo iniciar sesión después de múltiples intentos")


def esperar_tabla_con_datos(driver, timeout=300):
    """
    Espera a que la tabla #grid-kilometers tenga datos reales.
    Timeout largo porque el usuario aplica filtros manualmente.
    """
    logger.info("⏳ Esperando que la tabla tenga datos... (aplica los filtros manualmente)")
    
    def tabla_tiene_datos(driver):
        try:
            tbody = driver.find_element(By.CSS_SELECTOR, "#grid-kilometers tbody")
            filas = tbody.find_elements(By.TAG_NAME, "tr")
            
            if len(filas) == 0:
                return False
            
            primera_fila = filas[0]
            texto_fila = primera_fila.text.lower()
            
            if "no data" in texto_fila or "no hay datos" in texto_fila or "sin resultados" in texto_fila:
                return False
            
            celdas = primera_fila.find_elements(By.TAG_NAME, "td")
            if len(celdas) >= 2 and celdas[0].text.strip():
                return True
                    
            return False
        except (NoSuchElementException, StaleElementReferenceException):
            return False
    
    try:
        WebDriverWait(driver, timeout).until(tabla_tiene_datos)
        logger.info("✓ Tabla con datos detectada!")
        return True
    except TimeoutException:
        logger.warning("Timeout esperando datos en la tabla")
        return False
 

def determinar_jornada_por_hora():
    """Determina la jornada basándose en la hora actual."""
    hora_actual = datetime.now().hour
    # Diurna: 6:00 AM - 5:59 PM (06:00 - 17:59)
    # Nocturna: 6:00 PM - 5:59 AM (18:00 - 05:59)
    if 6 <= hora_actual <= 17:
        return "Diurna"
    else:
        return "Nocturna"


def extraer_datos_tabla(driver, fecha_str, jornada):
    """Extrae los datos de la tabla #grid-kilometers con fecha y jornada."""
    datos = []
    
    if jornada == "Diurna":
        hora_actual = "06:00 18:00"
    elif jornada == "Nocturna":
        hora_actual = "18:00 06:00"
    else:
        hora_actual = datetime.now().strftime("%H:%M:%S")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        filas = driver.find_elements(By.CSS_SELECTOR, "#grid-kilometers tbody tr")
        logger.info(f"Encontradas {len(filas)} filas en la tabla")
        
        for fila in filas:
            try:
                columnas = fila.find_elements(By.TAG_NAME, "td")
                
                if len(columnas) >= 4:
                    usuario = columnas[0].text.strip()
                    
                    if not usuario or "no data" in usuario.lower() or "no hay" in usuario.lower():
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
                        "Hora": hora_actual,
                        "Jornada": jornada,
                        "Usuario": usuario,
                        "Km_Recorridos": km_val,
                        "Total_Asignaciones": total_asignaciones,
                        "Total_Registros": total_registros,
                        "Timestamp_Extraccion": timestamp
                    })
                    logger.info(f"  ✓ {usuario}: {km_val} km, {total_registros} registros")
            except StaleElementReferenceException:
                continue
                
    except Exception as e:
        logger.error(f"Error extrayendo datos: {e}")
    
    return datos


def extraer_todas_las_paginas(driver, fecha_str, jornada):
    """Extrae datos de todas las páginas disponibles."""
    todos_los_datos = []
    pagina_actual = 1
    
    while True:
        logger.info(f"📄 Extrayendo página {pagina_actual}...")
        datos_pagina = extraer_datos_tabla(driver, fecha_str, jornada)
        todos_los_datos.extend(datos_pagina)
        
        # Buscar botón "Siguiente"
        try:
            btn_siguiente = driver.find_element(By.CSS_SELECTOR, ".paginate_button.next:not(.disabled)")
            if "disabled" in btn_siguiente.get_attribute("class"):
                break
            driver.execute_script("arguments[0].click();", btn_siguiente)
            time.sleep(2)  # Esperar carga de página
            pagina_actual += 1
        except NoSuchElementException:
            break
    
    logger.info(f"📊 Total: {len(todos_los_datos)} filas de {pagina_actual} página(s)")
    return todos_los_datos



def guardar_excel(nuevos_datos, fecha_str, jornada):
    """Guarda datos en Excel con nombre único basado en fecha y jornada."""
    if not nuevos_datos:
        logger.warning("No hay datos para guardar")
        return
    
    df_nuevo = pd.DataFrame(nuevos_datos)
    # Generar nombre de archivo único con fecha y jornada
    archivo = f"reporte_guayepo_{fecha_str}_{jornada}.xlsx"
    
    def intentar_guardar(df, nombre_archivo):
        """Intenta guardar el DataFrame, si falla por permisos genera nombre alternativo."""
        try:
            df.to_excel(nombre_archivo, index=False)
            logger.info(f"✓ Datos guardados en: {nombre_archivo}")
            return True
        except PermissionError:
            # El archivo está abierto, generar nombre alternativo con timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_base = nombre_archivo.replace(".xlsx", "")
            nombre_alternativo = f"{nombre_base}_{timestamp}.xlsx"
            try:
                df.to_excel(nombre_alternativo, index=False)
                logger.warning(f"⚠️  Archivo original bloqueado. Guardado en: {nombre_alternativo}")
                print(f"\n⚠️  El archivo '{nombre_archivo}' está abierto.")
                print(f"    Los datos se guardaron en: {nombre_alternativo}")
                return True
            except Exception as e2:
                logger.error(f"Error guardando archivo alternativo: {e2}")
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
            
            if intentar_guardar(df_final, archivo):
                logger.info(f"Total registros: {len(df_final)}")
        except PermissionError:
            # No se puede leer el archivo porque está bloqueado
            logger.warning("⚠️  No se puede leer el archivo existente (está abierto)")
            intentar_guardar(df_nuevo, archivo)
        except Exception as e:
            logger.error(f"Error leyendo Excel existente: {e}")
            intentar_guardar(df_nuevo, archivo)
    else:
        intentar_guardar(df_nuevo, archivo)


# ============================================================
# EJECUCIÓN PRINCIPAL
# ============================================================
if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("EXTRACCIÓN DE KILOMETRAJE - MODO SEMI-AUTOMÁTICO")
    logger.info("=" * 60)
    
    driver = iniciar_navegador()
    
    try:
        hacer_login(driver)
        driver.get(CONFIG["report_url"])
        logger.info("Navegando a la página de reportes...")
        time.sleep(3)
        
        while True:
            print("\n" + "=" * 60)
            print("INSTRUCCIONES:")
            print("1. Aplica los filtros de fecha y usuario manualmente")
            print("2. Haz clic en 'Aceptar'")
            print("3. Selecciona '50' en el selector de registros por página")
            print("4. Espera a que la tabla cargue completamente")
            print("=" * 60)
            
            # Pedir la fecha que se está extrayendo
            print("\n📅 CONFIGURACIÓN DE EXTRACCIÓN:")
            fecha_str = input("Ingresa la fecha que estás extrayendo (YYYY-MM-DD): ").strip()
            
            # Validar formato de fecha
            try:
                datetime.strptime(fecha_str, "%Y-%m-%d")
            except ValueError:
                print("⚠️  Formato de fecha inválido. Usando fecha de hoy.")
                fecha_str = datetime.now().strftime("%Y-%m-%d")
            
            # Determinar jornada automáticamente o preguntar
            jornada_auto = determinar_jornada_por_hora()
            print(f"\n🕐 Jornada detectada automáticamente: {jornada_auto}")
            print("Opciones: [1] Diurna  [2] Nocturna  [Enter] Usar detección automática")
            opcion_jornada = input("Selecciona jornada: ").strip()
            
            if opcion_jornada == "1":
                jornada = "Diurna"
            elif opcion_jornada == "2":
                jornada = "Nocturna"
            else:
                jornada = jornada_auto
            
            print(f"\n✓ Extrayendo: Fecha={fecha_str}, Jornada={jornada}")
            print("Esperando que la tabla tenga datos...")
            
            # Esperar a que la tabla tenga datos
            if esperar_tabla_con_datos(driver, timeout=300):
                # Dar tiempo adicional para que cargue todo
                time.sleep(2)
                
                # Extraer datos con fecha y jornada
                datos = extraer_todas_las_paginas(driver, fecha_str, jornada)
                
                if datos:
                    guardar_excel(datos, fecha_str, jornada)
                else:
                    logger.warning("No se encontraron datos para extraer")
            
            # Preguntar si continuar
            print("\n" + "=" * 60)
            respuesta = input("¿Deseas extraer otra fecha? (s/n): ").strip().lower()
            if respuesta != 's':
                break
            
            print("\nAplica los nuevos filtros y espera...")
            time.sleep(2)
        
        logger.info("=" * 60)
        logger.info("PROCESO COMPLETADO")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.critical(f"Error fatal: {e}")
    finally:
        input("\nPresiona Enter para cerrar el navegador...")
        driver.quit()
