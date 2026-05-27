import os
import shutil
import time
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# 1. CONFIGURACIÓN DEL SISTEMA DE LOGS
# Esto creará un archivo 'organizer.log' en la misma carpeta del script
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("organizer.log", encoding='utf-8'),
        logging.StreamHandler() # También seguimos imprimiendo en consola
    ]
)

# 2. DEFINIR LA CARPETA REAL DE DESCARGAS
# os.path.expanduser("~") obtiene la ruta de tu usuario (ej. C:\Users\TuNombre o /home/tunombre)
# Cambia "Downloads" por "Descargas" si tu sistema operativo la llama así en la ruta física.
CARPETA_ORIGEN = os.path.join(os.path.expanduser("~"), "Downloads")

# Diccionario de reglas: Mapeamos la extensión a la carpeta de destino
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

def generar_nombre_unico(ruta_destino_deseada):
    """
    Verifica si el archivo ya existe en el destino. 
    Si existe, le agrega un contador (_1, _2, etc.) hasta encontrar un nombre libre.
    """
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
    """
    Esta clase define qué hacer cuando ocurre un evento en la carpeta vigilada.
    """
    def on_created(self, event):
        if event.is_directory:
            return

        ruta_archivo = event.src_path
        nombre_archivo = os.path.basename(ruta_archivo)
        
        _, extension = os.path.splitext(nombre_archivo)
        extension = extension.lower()

        # Evitamos mover archivos temporales de descarga (ej. .crdownload de Chrome)
        if extension == ".crdownload" or extension == ".part":
            return

        if extension in EXTENSIONES:
            nombre_carpeta_destino = EXTENSIONES[extension]
            ruta_destino_base = os.path.join(CARPETA_ORIGEN, nombre_carpeta_destino)
            
            if not os.path.exists(ruta_destino_base):
                os.makedirs(ruta_destino_base)
                logging.info(f"Carpeta creada: {ruta_destino_base}")
            
            ruta_destino_deseada = os.path.join(ruta_destino_base, nombre_archivo)
            ruta_destino_final = generar_nombre_unico(ruta_destino_deseada)
            
            # Pausa para asegurar que el archivo se descargó/copió por completo
            time.sleep(2) 
            
            try:
                shutil.move(ruta_archivo, ruta_destino_final)
                nombre_final = os.path.basename(ruta_destino_final)
                logging.info(f"Archivo organizado: {nombre_final} -> {nombre_carpeta_destino}/")
            except Exception as e:
                logging.error(f"Error moviendo {nombre_archivo}: {e}")

def main():
    if not os.path.exists(CARPETA_ORIGEN):
        logging.error(f"No se encontró la carpeta: {CARPETA_ORIGEN}. Verifica si se llama 'Downloads' o 'Descargas'.")
        return

    event_handler = OrganizadorHandler()
    observer = Observer()
    
    observer.schedule(event_handler, CARPETA_ORIGEN, recursive=False)
    observer.start()
    
    logging.info(f"Auto-Organizer iniciado. Vigilando la carpeta: {CARPETA_ORIGEN}")
    logging.info("Presiona Ctrl+C para detener el proceso.")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logging.info("Deteniendo Auto-Organizer...")
    
    observer.join()

if __name__ == "__main__":
    main()