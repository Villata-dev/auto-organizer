import os
import shutil
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Definimos nuestra carpeta de pruebas en el mismo directorio del script
CARPETA_ORIGEN = "./Descargas_Test"

# Diccionario de reglas: Mapeamos la extensión a la carpeta de destino
EXTENSIONES = {
    ".pdf": "Documentos",
    ".docx": "Documentos",
    ".txt": "Documentos",
    ".jpg": "Imagenes",
    ".png": "Imagenes",
    ".exe": "Instaladores",
    ".zip": "Comprimidos"
}

class OrganizadorHandler(FileSystemEventHandler):
    """
    Esta clase define qué hacer cuando ocurre un evento en la carpeta vigilada.
    """
    def on_created(self, event):
        # Si lo que se creó es una carpeta, lo ignoramos
        if event.is_directory:
            return

        ruta_archivo = event.src_path
        nombre_archivo = os.path.basename(ruta_archivo)
        
        # Extraemos la extensión del archivo (ej. '.pdf')
        _, extension = os.path.splitext(nombre_archivo)
        extension = extension.lower()

        # Si la extensión está en nuestro diccionario de reglas, la procesamos
        if extension in EXTENSIONES:
            nombre_carpeta_destino = EXTENSIONES[extension]
            ruta_destino_base = os.path.join(CARPETA_ORIGEN, nombre_carpeta_destino)
            
            # Si la carpeta de destino (ej. 'Documentos') no existe, la creamos
            if not os.path.exists(ruta_destino_base):
                os.makedirs(ruta_destino_base)
            
            ruta_destino_final = os.path.join(ruta_destino_base, nombre_archivo)
            
            # Pausa de 1 segundo para asegurar que el archivo se copió/descargó por completo 
            # antes de intentar moverlo (evita errores de archivo bloqueado por el OS)
            time.sleep(1) 
            
            try:
                shutil.move(ruta_archivo, ruta_destino_final)
                print(f"[+] Archivo organizado: {nombre_archivo} -> {nombre_carpeta_destino}/")
            except Exception as e:
                print(f"[-] Error moviendo {nombre_archivo}: {e}")

def main():
    # Nos aseguramos de que la carpeta de pruebas exista antes de empezar
    if not os.path.exists(CARPETA_ORIGEN):
        os.makedirs(CARPETA_ORIGEN)
        print(f"[*] Se creó la carpeta de pruebas: {CARPETA_ORIGEN}")

    # Configuramos el observador
    event_handler = OrganizadorHandler()
    observer = Observer()
    
    # Le decimos al observador qué carpeta mirar y qué manejador usar
    observer.schedule(event_handler, CARPETA_ORIGEN, recursive=False)
    observer.start()
    
    print(f"[*] Auto-Organizer iniciado. Vigilando la carpeta: {CARPETA_ORIGEN}")
    print("[*] Arrastra o crea un archivo en esa carpeta para probar.")
    print("[*] Presiona Ctrl+C para detener el proceso.")
    
    # Bucle infinito para mantener el script corriendo
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n[*] Deteniendo Auto-Organizer...")
    
    observer.join()

if __name__ == "__main__":
    main()