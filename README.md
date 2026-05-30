# 🤖 Auto-Organizer

**Auto-Organizer** es un *daemon* (proceso en segundo plano) escrito en Python que vigila tu carpeta de Descargas en tiempo real. Clasifica y mueve automáticamente los archivos entrantes a subcarpetas específicas según su extensión (Documentos, Imágenes, Instaladores, etc.), manteniendo tu sistema limpio y ordenado sin intervención manual.

## ✨ Características Principales

- **Monitoreo en Tiempo Real:** Utiliza `watchdog` para detectar la creación de archivos instantáneamente.
- **Ejecución Silenciosa:** Funciona en segundo plano sin estorbar en la terminal.
- **Bandeja de Sistema (System Tray):** Incluye un ícono interactivo en la barra de tareas (usando `pystray`) que permite pausar/reanudar la organización, abrir logs y cerrar el programa.
- **Prevención de Colisiones:** Si se descarga un archivo con un nombre que ya existe en la carpeta de destino, lo renombra inteligentemente (ej. `archivo_1.pdf`) para evitar sobrescribir tus datos.
- **Sistema de Logs:** Registra cada movimiento y error en un archivo `organizer.log` para futuras auditorías.

---

## 🛠️ Requisitos Previos

Asegúrate de tener instalado **Python 3.x** en tu sistema. Luego, instala las dependencias necesarias:

```bash
pip install watchdog pystray Pillow
```

---

## 🚀 Instalación y Uso

### Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/auto-organizer.git
cd auto-organizer
```

### Ejecución Manual

Puedes probar el script ejecutándolo desde tu terminal:

```bash
python organizer.pyw
```

> **Nota:** Al tener la extensión `.pyw`, el script se ejecutará sin abrir una ventana de consola en Windows.

### Uso de la Interfaz

Una vez en ejecución, busca el ícono azul en la bandeja del sistema (junto al reloj). Haz clic derecho para desplegar el menú de opciones:

- **Pausar / Reanudar:** Detiene temporalmente la organización de archivos.
- **Ver Logs:** Abre el historial de movimientos.
- **Salir:** Apaga el daemon de forma segura.

---

## ⚙️ Configurar Arranque Automático (Windows)

Para que Auto-Organizer limpie tus descargas cada vez que enciendas el PC, sigue estos pasos:

1. Haz clic derecho sobre `organizer.pyw` y selecciona **Crear acceso directo**.
2. Presiona **Windows + R**, escribe:

   ```text
   shell:startup
   ```

   y presiona **Enter**.

3. Arrastra el acceso directo creado a la carpeta de Inicio que se acaba de abrir.

✅ ¡Listo! El bot arrancará silenciosamente en tu próximo inicio de sesión.

---

## 🔧 Personalización

Puedes modificar fácilmente qué extensiones van a qué carpetas editando el diccionario `EXTENSIONES` dentro del código:

```python
EXTENSIONES = {
    ".pdf": "Documentos",
    ".docx": "Documentos",
    ".jpg": "Imagenes",
    ".exe": "Instaladores",
    # Agrega tus propias reglas aquí...
}
```

---

## 📝 Notas

- Puedes añadir tantas reglas de clasificación como necesites.
- Se recomienda revisar periódicamente el archivo `organizer.log` para verificar el correcto funcionamiento.
- El sistema evita sobrescribir archivos existentes mediante renombrado automático.

---

Desarrollado para mantener la cordura en sistemas de archivos caóticos.