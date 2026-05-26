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

def generar_nombre_unico(ruta_destino_deseada):
    """
    Verifica si el archivo ya existe en el destino. 
    Si existe, le agrega un contador (_1, _2, etc.) hasta encontrar un nombre libre.
    """
    # Si la ruta no existe, el nombre está libre, lo devolvemos tal cual
    if not os.path.exists(ruta_destino_deseada):
        return ruta_destino_deseada
    
    # Si ya existe, separamos la ruta del nombre y la extensión
    ruta_base, extension = os.path.splitext(ruta_destino_deseada)
    contador = 1
    
    # Creamos un nuevo nombre y verificamos si ese también existe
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
            
            # Construimos la ruta deseada y la pasamos por nuestro filtro de seguridad
            ruta_destino_deseada = os.path.join(ruta_destino_base, nombre_archivo)
            ruta_destino_final = generar_nombre_unico(ruta_destino_deseada)
            
            # Pausa para asegurar que el archivo se copió por completo
            time.sleep(1) 
            
            try:
                shutil.move(ruta_archivo, ruta_destino_final)
                # Extraemos el nombre final para mostrarlo en el print
                nombre_final = os.path.basename(ruta_destino_final)
                print(f"[+] Archivo organizado: {nombre_final} -> {nombre_carpeta_destino}/")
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