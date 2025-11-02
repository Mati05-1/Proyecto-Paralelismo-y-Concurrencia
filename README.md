# Proyecto: Optimización de Procesamiento de Imágenes Pokémon con Paralelismo y Concurrencia

Este proyecto implementa una pipeline de procesamiento de imágenes de Pokémon que descarga y transforma imágenes de los primeros 150 Pokémones. El objetivo es optimizar el rendimiento utilizando técnicas de paralelismo y concurrencia en Python.

## Descripción del Proyecto

El script realiza dos fases principales:

1. **Descarga de Imágenes (I/O Bound)**: Descarga las imágenes HD de los primeros 150 Pokémones desde un repositorio público de GitHub.
2. **Procesamiento de Imágenes (CPU Bound)**: Aplica múltiples transformaciones a cada imagen:
   - Filtro Gaussiano de desenfoque
   - Aumento de contraste
   - Realce de bordes
   - Inversión de colores
   - Redimensionamiento con interpolación LANCZOS

[GitHub Repository](https://github.com/Mati05-1/Proyecto-Paralelismo-y-Concurrencia)

