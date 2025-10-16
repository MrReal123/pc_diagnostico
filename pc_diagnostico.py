import platform
import wmi
import psutil
import tkinter as tk
from tkinter import ttk

# Función para crear un título de sección
def create_section_title(parent, text, row):
    label = ttk.Label(parent, text=text, font=("Segoe UI", 11, "bold"))
    label.grid(row=row, column=0, sticky="w", pady=(10, 5))
    return row + 1

# Función para crear una fila de texto "Etiqueta: valor"
def create_info_row(parent, label_text, value_text, row):
    ttk.Label(parent, text=label_text + ":", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", padx=10)
    ttk.Label(parent, text=value_text, font=("Segoe UI", 10)).grid(row=row, column=1, sticky="w")
    return row + 1

# Función para crear una barra de progreso con porcentaje
def create_progress_row(parent, label_text, percent, row):
    ttk.Label(parent, text=label_text + ":", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", padx=10)
    
    progress = ttk.Progressbar(parent, orient="horizontal", length=200, mode="determinate")
    progress.grid(row=row, column=1, sticky="w", pady=2)
    progress["maximum"] = 100
    progress["value"] = percent
    
    if percent < 50:
        style = "green.Horizontal.TProgressbar"
    elif percent < 80:
        style = "yellow.Horizontal.TProgressbar"
    else:
        style = "red.Horizontal.TProgressbar"
    progress.configure(style=style)
    
    ttk.Label(parent, text=f"{percent:.1f}%", font=("Segoe UI", 10)).grid(row=row, column=2, sticky="w", padx=10)
    return row + 1

# Estilos de barras
def setup_styles(root):
    style = ttk.Style(root)
    style.theme_use('default')
    style.configure("green.Horizontal.TProgressbar", troughcolor="#D9D9D9", background="#4CAF50")
    style.configure("yellow.Horizontal.TProgressbar", troughcolor="#D9D9D9", background="#FFC107")
    style.configure("red.Horizontal.TProgressbar", troughcolor="#D9D9D9", background="#F44336")

# Crear ventana
root = tk.Tk()
root.title("Información del sistema")
root.geometry("600x700")

setup_styles(root)

frame = ttk.Frame(root, padding=10)
frame.pack(fill="both", expand=True)

c = wmi.WMI()
row = 0

# SISTEMA OPERATIVO
row = create_section_title(frame, "Sistema operativo", row)
so = f"{platform.system()} {platform.release()} ({platform.version()})"
row = create_info_row(frame, "Versión", so, row)

# PROCESADOR
row = create_section_title(frame, "Procesador (CPU)", row)
for cpu in c.Win32_Processor():
    row = create_info_row(frame, "Marca", cpu.Manufacturer, row)
    row = create_info_row(frame, "Modelo", cpu.Name, row)
    row = create_info_row(frame, "Núcleos físicos", str(cpu.NumberOfCores), row)
    row = create_info_row(frame, "Hilos lógicos", str(cpu.NumberOfLogicalProcessors), row)
    row = create_info_row(frame, "Frecuencia máxima", f"{cpu.MaxClockSpeed} MHz", row)

freq = psutil.cpu_freq()
if freq:
    row = create_info_row(frame, "Frecuencia actual", f"{freq.current:.2f} MHz", row)

# MEMORIA RAM
row = create_section_title(frame, "Memoria RAM", row)
ram = psutil.virtual_memory()
row = create_info_row(frame, "RAM total", f"{ram.total / (1024**3):.2f} GB", row)
row = create_info_row(frame, "RAM disponible", f"{ram.available / (1024**3):.2f} GB", row)
row = create_progress_row(frame, "Uso de RAM", ram.percent, row)

# DISCOS DUROS
row = create_section_title(frame, "Discos duros", row)
for p in psutil.disk_partitions():
    try:
        uso = psutil.disk_usage(p.mountpoint)
        row = create_info_row(frame, "Unidad", p.device, row)
        row = create_info_row(frame, "Tipo", p.fstype or "Desconocido", row)
        row = create_info_row(frame, "Tamaño total", f"{uso.total / (1024**3):.2f} GB", row)
        row = create_info_row(frame, "Libre", f"{uso.free / (1024**3):.2f} GB", row)
        row = create_progress_row(frame, "Uso", uso.percent, row)
    except PermissionError:
        continue

# TARJETA GRÁFICA
row = create_section_title(frame, "Tarjeta(s) gráfica(s)", row)
try:
    for gpu in c.Win32_VideoController():
        row = create_info_row(frame, "Nombre", gpu.Name, row)
        if gpu.AdapterRAM:
            row = create_info_row(frame, "Memoria", f"{int(gpu.AdapterRAM) / (1024**3):.2f} GB", row)
        else:
            row = create_info_row(frame, "Memoria", "No disponible", row)
except:
    row = create_info_row(frame, "Error", "No se pudo obtener la GPU", row)

# PLACA BASE
row = create_section_title(frame, "Placa base", row)
try:
    for board in c.Win32_BaseBoard():
        row = create_info_row(frame, "Fabricante", board.Manufacturer, row)
        row = create_info_row(frame, "Modelo", board.Product, row)
        row = create_info_row(frame, "Número de serie", board.SerialNumber, row)
except:
    row = create_info_row(frame, "Error", "No se pudo obtener la placa base", row)

root.mainloop()