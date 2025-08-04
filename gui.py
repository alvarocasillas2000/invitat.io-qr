#!/usr/bin/env python3
"""
Interfaz GUI de Tkinter para el Generador de Códigos QR
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import threading
from main import process_csv_and_generate_images, load_template_image


class QRGeneratorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de Códigos QR - invitat.io.qr")
        self.root.geometry("600x1000")
        self.root.resizable(True, True)
        
        # Variables
        self.template_path = tk.StringVar(value="images/plantilla.jpg")
        self.csv_path = tk.StringVar(value="data.csv")
        self.output_dir = tk.StringVar(value="output")
        self.qr_x = tk.IntVar(value=100)
        self.qr_y = tk.IntVar(value=100)
        self.qr_width = tk.IntVar(value=200)
        self.qr_height = tk.IntVar(value=200)
        
        # QR Code content and color variables
        self.qr_column = tk.StringVar(value="url")
        self.qr_fill_color = tk.StringVar(value="black")
        self.qr_back_color = tk.StringVar(value="white")
        
        # Text overlay variables
        self.text_column = tk.StringVar(value="name")
        self.text_x = tk.IntVar(value=50)
        self.text_y = tk.IntVar(value=50)
        self.text_font_size = tk.IntVar(value=24)
        self.text_color = tk.StringVar(value="black")
        self.enable_text = tk.BooleanVar(value=True)
        
        # Barcode variables
        self.barcode_column = tk.StringVar(value="id")
        self.barcode_x = tk.IntVar(value=300)
        self.barcode_y = tk.IntVar(value=400)
        self.barcode_width = tk.IntVar(value=200)
        self.barcode_height = tk.IntVar(value=50)
        self.enable_barcode = tk.BooleanVar(value=False)
        
        # PDF variables
        self.create_pdf = tk.BooleanVar(value=False)
        self.images_per_page = tk.IntVar(value=4)
        self.pdf_page_size = tk.StringVar(value="letter")
        self.pdf_orientation = tk.StringVar(value="portrait")
        self.pdf_margin = tk.DoubleVar(value=0.5)
        self.pdf_spacing = tk.DoubleVar(value=0.1)
        
        # Missing variables for compatibility
        self.qr_enabled_var = tk.BooleanVar(value=True)
        self.text_enabled_var = self.enable_text
        self.barcode_enabled_var = self.enable_barcode
        self.create_pdf_var = self.create_pdf
        self.images_per_page_var = self.images_per_page
        self.pdf_page_size_var = self.pdf_page_size
        self.pdf_orientation_var = self.pdf_orientation
        self.pdf_margin_var = self.pdf_margin
        self.pdf_spacing_var = self.pdf_spacing
        
        self.create_widgets()
        
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Generador de Códigos QR", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # Generate Button
        generate_frame = ttk.Frame(main_frame)
        generate_frame.grid(row=1, column=0, columnspan=3, pady=(0, 20))
        
        self.generate_button = ttk.Button(
            generate_frame, 
            text="Generar Imágenes con Códigos QR", 
            command=self.start_generation,
            style="Accent.TButton"
        )
        self.generate_button.pack()
        
        # File Selection Section
        files_frame = ttk.LabelFrame(main_frame, text="Selección de Archivos", padding="10")
        files_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        files_frame.columnconfigure(1, weight=1)
        
        # Template Image
        ttk.Label(files_frame, text="Imagen Plantilla:").grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Entry(files_frame, textvariable=self.template_path).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 5), pady=2)
        ttk.Button(files_frame, text="Examinar", command=self.browse_template).grid(row=0, column=2, pady=2)
        
        # CSV File
        ttk.Label(files_frame, text="Archivo CSV:").grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Entry(files_frame, textvariable=self.csv_path).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 5), pady=2)
        ttk.Button(files_frame, text="Examinar", command=self.browse_csv).grid(row=1, column=2, pady=2)
        
        # Output Directory
        ttk.Label(files_frame, text="Directorio de Salida:").grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Entry(files_frame, textvariable=self.output_dir).grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(5, 5), pady=2)
        ttk.Button(files_frame, text="Examinar", command=self.browse_output).grid(row=2, column=2, pady=2)
        
        # QR Code Settings Section
        qr_frame = ttk.LabelFrame(main_frame, text="Configuración del Código QR", padding="10")
        qr_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        qr_frame.columnconfigure(1, weight=1)
        qr_frame.columnconfigure(3, weight=1)
        
        # QR Column and Colors (Row 0)
        ttk.Label(qr_frame, text="Columna CSV:").grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Entry(qr_frame, textvariable=self.qr_column, width=15).grid(row=0, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        ttk.Label(qr_frame, text="Color QR:").grid(row=0, column=2, sticky=tk.W, pady=2)
        qr_fill_combo = ttk.Combobox(qr_frame, textvariable=self.qr_fill_color, width=10)
        qr_fill_combo['values'] = ('black', 'white', 'red', 'blue', 'green', 'yellow', 'orange', 'purple')
        qr_fill_combo.grid(row=0, column=3, sticky=tk.W, padx=(5, 0), pady=2)
        
        # Background Color (Row 1)
        ttk.Label(qr_frame, text="Color Fondo:").grid(row=1, column=0, sticky=tk.W, pady=2)
        qr_back_combo = ttk.Combobox(qr_frame, textvariable=self.qr_back_color, width=15)
        qr_back_combo['values'] = ('white', 'black', 'transparent', 'lightgray', 'lightblue', 'lightyellow', 'lightgreen')
        qr_back_combo.grid(row=1, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        # Position (Row 2)
        ttk.Label(qr_frame, text="Posición X:").grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Spinbox(qr_frame, from_=0, to=2000, textvariable=self.qr_x, width=10).grid(row=2, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        ttk.Label(qr_frame, text="Posición Y:").grid(row=2, column=2, sticky=tk.W, pady=2)
        ttk.Spinbox(qr_frame, from_=0, to=2000, textvariable=self.qr_y, width=10).grid(row=2, column=3, sticky=tk.W, padx=(5, 0), pady=2)
        
        # Size (Row 3)
        ttk.Label(qr_frame, text="Ancho:").grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Spinbox(qr_frame, from_=50, to=500, textvariable=self.qr_width, width=10).grid(row=3, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        ttk.Label(qr_frame, text="Alto:").grid(row=3, column=2, sticky=tk.W, pady=2)
        ttk.Spinbox(qr_frame, from_=50, to=500, textvariable=self.qr_height, width=10).grid(row=3, column=3, sticky=tk.W, padx=(5, 0), pady=2)
        
        # Text Overlay Settings Section
        text_frame = ttk.LabelFrame(main_frame, text="Configuración de Texto", padding="10")
        text_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        text_frame.columnconfigure(1, weight=1)
        text_frame.columnconfigure(3, weight=1)
        
        # Enable text checkbox
        ttk.Checkbutton(text_frame, text="Habilitar texto", variable=self.enable_text).grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=2)
        
        # Text column
        ttk.Label(text_frame, text="Columna CSV:").grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Entry(text_frame, textvariable=self.text_column, width=15).grid(row=1, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        # Text color
        ttk.Label(text_frame, text="Color:").grid(row=1, column=2, sticky=tk.W, pady=2)
        color_combo = ttk.Combobox(text_frame, textvariable=self.text_color, width=10)
        color_combo['values'] = ('black', 'white', 'red', 'blue', 'green', 'yellow', 'orange', 'purple')
        color_combo.grid(row=1, column=3, sticky=tk.W, padx=(5, 0), pady=2)
        
        # Text position
        ttk.Label(text_frame, text="Posición X:").grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Spinbox(text_frame, from_=0, to=2000, textvariable=self.text_x, width=10).grid(row=2, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        ttk.Label(text_frame, text="Posición Y:").grid(row=2, column=2, sticky=tk.W, pady=2)
        ttk.Spinbox(text_frame, from_=0, to=2000, textvariable=self.text_y, width=10).grid(row=2, column=3, sticky=tk.W, padx=(5, 0), pady=2)
        
        # Text font size
        ttk.Label(text_frame, text="Tamaño de Fuente:").grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Spinbox(text_frame, from_=8, to=72, textvariable=self.text_font_size, width=10).grid(row=3, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        # Barcode Settings Section
        barcode_frame = ttk.LabelFrame(main_frame, text="Configuración de Código de Barras", padding="10")
        barcode_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        barcode_frame.columnconfigure(1, weight=1)
        barcode_frame.columnconfigure(3, weight=1)
        
        # Enable barcode checkbox
        ttk.Checkbutton(barcode_frame, text="Habilitar código de barras", variable=self.enable_barcode).grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=2)
        
        # Barcode column
        ttk.Label(barcode_frame, text="Columna CSV:").grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Entry(barcode_frame, textvariable=self.barcode_column, width=15).grid(row=1, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        # Barcode position
        ttk.Label(barcode_frame, text="Posición X:").grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Spinbox(barcode_frame, from_=0, to=2000, textvariable=self.barcode_x, width=10).grid(row=2, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        ttk.Label(barcode_frame, text="Posición Y:").grid(row=2, column=2, sticky=tk.W, pady=2)
        ttk.Spinbox(barcode_frame, from_=0, to=2000, textvariable=self.barcode_y, width=10).grid(row=2, column=3, sticky=tk.W, padx=(5, 0), pady=2)
        
        # Barcode size
        ttk.Label(barcode_frame, text="Ancho:").grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Spinbox(barcode_frame, from_=100, to=400, textvariable=self.barcode_width, width=10).grid(row=3, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        ttk.Label(barcode_frame, text="Alto:").grid(row=3, column=2, sticky=tk.W, pady=2)
        ttk.Spinbox(barcode_frame, from_=30, to=100, textvariable=self.barcode_height, width=10).grid(row=3, column=3, sticky=tk.W, padx=(5, 0), pady=2)
        
        # PDF Settings Section
        pdf_frame = ttk.LabelFrame(main_frame, text="Configuración de PDF", padding="10")
        pdf_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        pdf_frame.columnconfigure(1, weight=1)
        pdf_frame.columnconfigure(3, weight=1)
        
        # Enable PDF checkbox
        ttk.Checkbutton(pdf_frame, text="Crear PDF combinado para impresión", variable=self.create_pdf).grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=2)
        
        # Images per page
        ttk.Label(pdf_frame, text="Imágenes por página:").grid(row=1, column=0, sticky=tk.W, pady=2)
        images_per_page_combo = ttk.Combobox(pdf_frame, textvariable=self.images_per_page, width=10)
        images_per_page_combo['values'] = (1, 2, 3, 4, 6, 8, 9, 12, 16)
        images_per_page_combo.grid(row=1, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        # Page size
        ttk.Label(pdf_frame, text="Tamaño página:").grid(row=1, column=2, sticky=tk.W, pady=2)
        page_size_combo = ttk.Combobox(pdf_frame, textvariable=self.pdf_page_size, width=10)
        page_size_combo['values'] = ("letter", "a4", "legal", "tabloid")
        page_size_combo.grid(row=1, column=3, sticky=tk.W, padx=(5, 0), pady=2)
        
        # Orientation
        ttk.Label(pdf_frame, text="Orientación:").grid(row=2, column=0, sticky=tk.W, pady=2)
        orientation_combo = ttk.Combobox(pdf_frame, textvariable=self.pdf_orientation, width=10)
        orientation_combo['values'] = ("portrait", "landscape")
        orientation_combo.grid(row=2, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        # Margin
        ttk.Label(pdf_frame, text="Margen (pulgadas):").grid(row=2, column=2, sticky=tk.W, pady=2)
        ttk.Spinbox(pdf_frame, from_=0.1, to=2.0, increment=0.1, textvariable=self.pdf_margin, width=10).grid(row=2, column=3, sticky=tk.W, padx=(5, 0), pady=2)
        
        # Spacing
        ttk.Label(pdf_frame, text="Espaciado (pulgadas):").grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Spinbox(pdf_frame, from_=0.0, to=1.0, increment=0.05, textvariable=self.pdf_spacing, width=10).grid(row=3, column=1, sticky=tk.W, padx=(5, 15), pady=2)
        
        # Info label
        ttk.Label(pdf_frame, text="Letter: 8.5\"×11\", A4: 8.3\"×11.7\", Legal: 8.5\"×14\", Tabloid: 11\"×17\"").grid(row=3, column=2, columnspan=2, sticky=tk.W, pady=2)
        
        # Preview Section
        preview_frame = ttk.LabelFrame(main_frame, text="Vista Previa", padding="10")
        preview_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        preview_frame.columnconfigure(0, weight=1)
        
        preview_buttons_frame = ttk.Frame(preview_frame)
        preview_buttons_frame.grid(row=0, column=0, pady=5)
        
        ttk.Button(preview_buttons_frame, text="Vista Previa de Plantilla", command=self.preview_template).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(preview_buttons_frame, text="Abrir Carpeta de Salida", command=self.open_output_folder).pack(side=tk.LEFT)
        
        # Progress Section
        progress_frame = ttk.Frame(main_frame)
        progress_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_var = tk.StringVar(value="Listo para generar códigos QR...")
        self.progress_label = ttk.Label(progress_frame, textvariable=self.progress_var)
        self.progress_label.grid(row=0, column=0, sticky=tk.W)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # Status text
        self.status_text = tk.Text(main_frame, height=8, wrap=tk.WORD)
        self.status_text.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        main_frame.rowconfigure(9, weight=1)
        
        # Scrollbar for status text
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.status_text.yview)
        scrollbar.grid(row=9, column=3, sticky=(tk.N, tk.S), pady=(10, 0))
        self.status_text.configure(yscrollcommand=scrollbar.set)
        
        # Initial status
        self.log_message("¡Generador de Códigos QR cargado exitosamente!")
        self.log_message("Selecciona tu imagen plantilla y archivo CSV, luego haz clic en Generar.")
        
    def browse_template(self):
        filename = filedialog.askopenfilename(
            title="Seleccionar Imagen Plantilla",
            filetypes=[
                ("Archivos de imagen", "*.jpg *.jpeg *.png *.bmp *.gif"),
                ("Todos los archivos", "*.*")
            ]
        )
        if filename:
            self.template_path.set(filename)
            self.log_message(f"Plantilla seleccionada: {os.path.basename(filename)}")
            
    def browse_csv(self):
        filename = filedialog.askopenfilename(
            title="Seleccionar Archivo CSV",
            filetypes=[
                ("Archivos CSV", "*.csv"),
                ("Todos los archivos", "*.*")
            ]
        )
        if filename:
            self.csv_path.set(filename)
            self.log_message(f"Archivo CSV seleccionado: {os.path.basename(filename)}")
            
    def browse_output(self):
        dirname = filedialog.askdirectory(title="Seleccionar Directorio de Salida")
        if dirname:
            self.output_dir.set(dirname)
            self.log_message(f"Directorio de salida: {dirname}")
            
    def preview_template(self):
        template_path = self.template_path.get()
        if not os.path.exists(template_path):
            messagebox.showerror("Error", f"Archivo de plantilla no encontrado: {template_path}")
            return
            
        try:
            template = load_template_image(template_path)
            if template:
                # Show image dimensions
                width, height = template.size
                self.log_message(f"Dimensiones de plantilla: {width} x {height} píxeles")
                
                text_info = ""
                if self.enable_text.get():
                    text_info = f"\n\nTEXTO:\nColumna: '{self.text_column.get()}'\nPosición: ({self.text_x.get()}, {self.text_y.get()})\nTamaño de fuente: {self.text_font_size.get()}\nColor: {self.text_color.get()}"
                
                barcode_info = ""
                if self.enable_barcode.get():
                    barcode_info = f"\n\nCÓDIGO DE BARRAS:\nColumna: '{self.barcode_column.get()}'\nPosición: ({self.barcode_x.get()}, {self.barcode_y.get()})\nTamaño: {self.barcode_width.get()} x {self.barcode_height.get()}"
                
                messagebox.showinfo("Información de Plantilla", 
                    f"¡Plantilla cargada exitosamente!\n"
                    f"Dimensiones: {width} x {height} píxeles\n\n"
                    f"CÓDIGO QR:\n"
                    f"Columna datos: '{self.qr_column.get()}'\n"
                    f"Posición: ({self.qr_x.get()}, {self.qr_y.get()})\n"
                    f"Tamaño: {self.qr_width.get()} x {self.qr_height.get()}\n"
                    f"Color QR: {self.qr_fill_color.get()}\n"
                    f"Color fondo: {self.qr_back_color.get()}{text_info}{barcode_info}")
            else:
                messagebox.showerror("Error", "No se pudo cargar la imagen plantilla")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar la plantilla: {str(e)}")
            
    def open_output_folder(self):
        output_path = self.output_dir.get()
        if os.path.exists(output_path):
            os.startfile(output_path)  # Windows specific
        else:
            messagebox.showwarning("Advertencia", f"El directorio de salida no existe: {output_path}")
            
    def log_message(self, message):
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.root.update_idletasks()
        
    def start_generation(self):
        # Validate inputs
        if not os.path.exists(self.template_path.get()):
            messagebox.showerror("Error", "¡Archivo de imagen plantilla no encontrado!")
            return
            
        if not os.path.exists(self.csv_path.get()):
            messagebox.showerror("Error", "¡Archivo CSV no encontrado!")
            return
            
        # Start generation in a separate thread
        self.generate_button.config(state='disabled')
        self.progress_bar.start()
        self.progress_var.set("Generando imágenes con códigos QR...")
        
        generation_thread = threading.Thread(target=self.generate_images)
        generation_thread.daemon = True
        generation_thread.start()
        
    def generate_images(self):
        try:
            self.log_message("Iniciando generación de códigos QR...")
            
            # Get parameters
            template_path = self.template_path.get()
            csv_path = self.csv_path.get()
            output_dir = self.output_dir.get()
            qr_position = (self.qr_x.get(), self.qr_y.get())
            qr_size = (self.qr_width.get(), self.qr_height.get())
            
            # QR Code content and color parameters
            qr_column = self.qr_column.get()
            qr_fill_color = self.qr_fill_color.get()
            qr_back_color = self.qr_back_color.get()
            
            # Text overlay parameters
            text_column = self.text_column.get() if self.enable_text.get() else None
            text_position = (self.text_x.get(), self.text_y.get())
            text_font_size = self.text_font_size.get()
            text_color = self.text_color.get()
            
            # Barcode parameters
            barcode_column = self.barcode_column.get() if self.enable_barcode.get() else None
            barcode_position = (self.barcode_x.get(), self.barcode_y.get())
            barcode_size = (self.barcode_width.get(), self.barcode_height.get())
            
            # Redirect output to GUI
            import sys
            from io import StringIO
            
            old_stdout = sys.stdout
            sys.stdout = mystdout = StringIO()
            
            # Generate images
            success = process_csv_and_generate_images(
                csv_path=csv_path,
                template_path=template_path,
                output_dir=output_dir,
                qr_position=qr_position,
                qr_size=qr_size,
                text_column=text_column,
                text_position=text_position,
                text_font_size=text_font_size,
                text_color=text_color,
                qr_column=qr_column,
                qr_fill_color=qr_fill_color,
                qr_back_color=qr_back_color,
                barcode_column=barcode_column,
                barcode_position=barcode_position,
                barcode_size=barcode_size,
                create_pdf=self.create_pdf_var.get(),
                images_per_page=self.images_per_page_var.get(),
                pdf_page_size=self.pdf_page_size_var.get(),
                pdf_orientation=self.pdf_orientation_var.get(),
                pdf_margin=self.pdf_margin_var.get(),
                pdf_spacing=self.pdf_spacing_var.get()
            )
            
            # Get output
            sys.stdout = old_stdout
            output = mystdout.getvalue()
            
            # Log the output
            for line in output.split('\n'):
                if line.strip():
                    self.log_message(line)
                    
            self.log_message("¡Generación de códigos QR completada exitosamente!")
            
            # Show completion message
            self.root.after(0, lambda: messagebox.showinfo("Éxito", 
                f"¡Imágenes con códigos QR generadas exitosamente!\nRevisa el directorio de salida: {output_dir}"))
                
        except Exception as e:
            error_msg = f"Error durante la generación: {str(e)}"
            self.log_message(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
            
        finally:
            # Re-enable UI
            self.root.after(0, self.generation_complete)
            
    def generation_complete(self):
        self.progress_bar.stop()
        self.progress_var.set("Listo para generar códigos QR...")
        self.generate_button.config(state='normal')


def main():
    root = tk.Tk()
    app = QRGeneratorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
