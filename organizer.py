import os
import shutil
import time
import logging
import threading
import webbrowser
import pystray
from PIL import Image, ImageDraw
from pystray import MenuItem as item
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# 1. CONFIGURACIÓN DEL SISTEMA DE LOGS
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("organizer.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# 2. DEFINIR LA CARPETA REAL
CARPETA_ORIGEN = os.path.join(os.path.expanduser("~"), "Downloads")

EXTENSIONES = {
    ".pdf": "Documentos",
    ".docx": "Documentos",
    ".txt": "Documentos",
    ".jpg": "Imagenes",
    ".png": "Imagenes",
    ".exe": "Instaladores",
    ".zip": "Comprimidos",
    ".rar": "Comprimidos"
}

# Variable global para controlar la pausa desde el menú
is_paused = False
observer = None

def generar_nombre_unico(ruta_destino_deseada):
    if not os.path.exists(ruta_destino_deseada):
        return ruta_destino_deseada
    
    ruta_base, extension = os.path.splitext(ruta_destino_deseada)
    contador = 1
    nueva_ruta = f"{ruta_base}_{contador}{extension}"
    while os.path.exists(nueva_ruta):
        contador += 1
        nueva_ruta = f"{ruta_base}_{contador}{extension}"
    return nueva_ruta

class OrganizadorHandler(FileSystemEventHandler):
    def on_created(self, event):
        global is_paused
        # Si el bot está pausado desde el menú, ignoramos el evento
        if is_paused or event.is_directory:
            return

        ruta_archivo = event.src_path
        nombre_archivo = os.path.basename(ruta_archivo)
        
        _, extension = os.path.splitext(nombre_archivo)
        extension = extension.lower()

        if extension in [".crdownload", ".part", ".tmp"]:
            return

        if extension in EXTENSIONES:
            nombre_carpeta_destino = EXTENSIONES[extension]
            ruta_destino_base = os.path.join(CARPETA_ORIGEN, nombre_carpeta_destino)
            
            if not os.path.exists(ruta_destino_base):
                os.makedirs(ruta_destino_base)
                logging.info(f"Carpeta creada: {ruta_destino_base}")
            
            ruta_destino_deseada = os.path.join(ruta_destino_base, nombre_archivo)
            ruta_destino_final = generar_nombre_unico(ruta_destino_deseada)
            
            time.sleep(2) 
            
            try:
                shutil.move(ruta_archivo, ruta_destino_final)
                nombre_final = os.path.basename(ruta_destino_final)
                logging.info(f"Archivo organizado: {nombre_final} -> {nombre_carpeta_destino}/")
            except Exception as e:
                logging.error(f"Error moviendo {nombre_archivo}: {e}")

# --- LÓGICA DE HILOS Y WATCHDOG ---

def iniciar_watchdog():
    """Esta función correrá en un hilo separado (en el fondo)"""
    global observer
    event_handler = OrganizadorHandler()
    observer = Observer()
    observer.schedule(event_handler, CARPETA_ORIGEN, recursive=False)
    observer.start()
    logging.info("Watchdog iniciado en segundo plano.")
    
    try:
        while observer.is_alive():
            observer.join(1)
    except Exception as e:
        logging.error(f"Error en hilo de Watchdog: {e}")

# --- LÓGICA DEL ÍCONO EN LA BARRA DE TAREAS (UI) ---

def crear_imagen_icono():
    """Genera una imagen simple (un cuadrado azul) usando código para el ícono de la bandeja"""
    image = Image.new('RGB', (64, 64), color=(41, 128, 185))
    draw = ImageDraw.Draw(image)
    draw.ellipse((16, 16, 48, 48), fill=(255, 255, 255))
    return image

def toggle_pause(icon, item):
    global is_paused
    is_paused = not is_paused
    estado = "PAUSADO" if is_paused else "ACTIVO"
    logging.info(f"Estado del organizador cambiado a: {estado}")
    # Actualiza la notificación emergente al pasar el mouse
    icon.title = f"Auto-Organizer ({estado})"

def abrir_logs(icon, item):
    # webbrowser.open es un truco multiplataforma para abrir archivos de texto
    ruta_log = os.path.abspath("organizer.log")
    webbrowser.open(ruta_log)

def salir_programa(icon, item):
    global observer
    logging.info("Cerrando Auto-Organizer...")
    if observer:
        observer.stop()
    icon.stop() # Cierra el ícono y termina el programa

def main():
    if not os.path.exists(CARPETA_ORIGEN):
        logging.error(f"No se encontró la carpeta: {CARPETA_ORIGEN}")
        return

    # 1. Lanzamos el vigilante de archivos en un Hilo Separado
    hilo_vigilante = threading.Thread(target=iniciar_watchdog, daemon=True)
    hilo_vigilante.start()

    # 2. Configuramos el Menú del Ícono
    menu = pystray.Menu(
        item('Pausar / Reanudar', toggle_pause),
        item('Ver Logs', abrir_logs),
        pystray.Menu.SEPARATOR,
        item('Salir', salir_programa)
    )

    # 3. Lanzamos el ícono en el Hilo Principal (esto bloquea la consola)
    icono = pystray.Icon("Auto-Organizer", crear_imagen_icono(), "Auto-Organizer (ACTIVO)", menu)
    icono.run()

if __name__ == "__main__":
    main()