# Generador de Códigos QR con Superposición de Texto y Códigos de Barras

## Características

### Funcionalidad Principal
- **Imagen Plantilla**: Usa una imagen como base para todas las invitaciones
- **Códigos QR**: Genera códigos QR únicos basados en datos CSV
- **Superposición de Texto**: Añade texto personalizado de cualquier columna CSV
- **Códigos de Barras**: Genera códigos de barras Code128 desde columnas CSV

### Configuración de Texto

#### En main.py:
```python
text_column = "name"      # Columna CSV a usar para texto (None para deshabilitar)
text_position = (50, 50)  # Posición (x, y) del texto en la plantilla
text_font_size = 24       # Tamaño de fuente para el texto
text_color = "black"      # Color del texto
```

#### En la GUI:
- **Habilitar texto**: Checkbox para activar/desactivar texto
- **Columna CSV**: Especifica qué columna usar para el texto
- **Posición X/Y**: Coordenadas donde colocar el texto
- **Tamaño de Fuente**: Tamaño del texto (8-72)
- **Color**: Selector de color del texto

### Configuración de Código de Barras

#### En main.py:
```python
barcode_column = "id"     # Columna CSV a usar para código de barras (None para deshabilitar)
barcode_position = (300, 400)  # Posición (x, y) del código de barras
barcode_size = (200, 50)  # Tamaño (ancho, alto) del código de barras
```

#### En la GUI:
- **Habilitar código de barras**: Checkbox para activar/desactivar
- **Columna CSV**: Especifica qué columna usar para el código de barras
- **Posición X/Y**: Coordenadas donde colocar el código de barras
- **Ancho/Alto**: Dimensiones del código de barras

### Archivo CSV de Ejemplo

```csv
id,name,email,event,url
001,John Doe,john@example.com,Birthday Party,https://example.com/john
002,Jane Smith,jane@example.com,Wedding,https://example.com/jane
003,Bob Johnson,bob@example.com,Conference,https://example.com/bob
```

### Uso

1. **Con GUI**: Ejecuta `python gui.py` y configura visualmente
2. **Línea de comandos**: Ejecuta `python main.py` con configuración en código

### Personalización

- **QR Codes**: Selecciona columna CSV y colores personalizables
- **Texto**: Fuente, colores y posicionamiento configurable
- **Códigos de Barras**: Formato Code128, tamaño y posición ajustable
- **Colores disponibles**: black, white, red, blue, green, yellow, orange, purple
- **Posicionamiento**: Coordenadas absolutas en píxeles

### Salida

Cada imagen generada incluirá:
- La imagen plantilla como fondo
- Un código QR con datos de la columna especificada
- Texto opcional de la columna especificada
- Código de barras opcional de la columna especificada
- Nombre de archivo basado en la columna 'name' del CSV
