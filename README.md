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

## Estrategias de Optimización Implementadas

### 1. Optimización de la Fase de Descarga (I/O Bound)

**Estrategia**: Concurrencia con `ThreadPoolExecutor`

La descarga de imágenes es una tarea **I/O bound**, ya que el script pasa la mayor parte del tiempo esperando respuestas de la red. Para optimizar esto:

- **Técnica utilizada**: `concurrent.futures.ThreadPoolExecutor`
- **Workers utilizados**: 20 threads concurrentes
- **Ventaja**: Los threads pueden manejar múltiples descargas simultáneamente mientras esperan respuestas de red, aprovechando el tiempo de espera de I/O.

**Implementación**:
```python
with ThreadPoolExecutor(max_workers=20) as executor:
    futures = {executor.submit(download_single_pokemon, i, dir_name, base_url): i 
               for i in range(1, n + 1)}
```

Cada descarga se procesa de forma individual pero en paralelo, cumpliendo con el constraint de que las imágenes deben descargarse individualmente (no secuencialmente).

### 2. Optimización de la Fase de Procesamiento (CPU Bound)

**Estrategia**: Paralelismo con `multiprocessing.Pool`

El procesamiento de imágenes es una tarea **CPU bound**, ya que requiere cálculos intensivos (filtros, transformaciones, redimensionamientos). Para optimizar esto:

- **Técnica utilizada**: `multiprocessing.Pool`
- **Workers utilizados**: Máximo 8 procesos paralelos (según constraints del proyecto)
- **Ventaja**: Utiliza múltiples cores de CPU para procesar imágenes simultáneamente.

**Implementación**:
```python
max_workers = min(8, cpu_count())
with Pool(processes=max_workers) as pool:
    for result in pool.imap(process_single_image, args_list):
        # Procesar resultados
```

Cada imagen se procesa de forma individual pero en paralelo, cumpliendo con el constraint de que las imágenes deben procesarse individualmente (no secuencialmente).

### 3. Características Adicionales

- **Manejo de errores robusto**: Cada función retorna el estado de éxito/fallo y mensajes de error detallados.
- **Barra de progreso**: Utiliza `tqdm` para mostrar el progreso en tiempo real.
- **Timeout en descargas**: Se agregó un timeout de 10 segundos para evitar que las descargas se bloqueen indefinidamente.

## Resultados y Comparación

### Tabla Comparativa de Tiempos

| Fase | Baseline (seg) | Optimizado (seg) | Mejora |
|------|---------------|-------------------|--------|
| **Descarga** | 62.14 | 3.81 | **16.3x más rápido** |
| **Procesamiento** | 16.03 | 3.03 | **5.3x más rápido** |
| **Total** | 78.17 | 6.84 | **11.4x más rápido** |

### Análisis de Mejora

- **Descarga**: La mejora más significativa se logra en la fase de descarga (~16x), ya que la concurrencia permite descargar múltiples imágenes simultáneamente en lugar de esperar una por una.
- **Procesamiento**: La mejora es notable (~5.3x) aunque menor que en descarga, ya que el procesamiento depende del número de cores disponibles y el overhead de crear procesos.
- **Total**: La mejora general es de **11.4x**, reduciendo el tiempo total de ejecución de aproximadamente 78 segundos a menos de 7 segundos.

## Requisitos

### Dependencias

- Python 3.7+
- Pillow >= 9.0.0
- requests >= 2.28.0
- tqdm >= 4.64.0

### Instalación

```bash
# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

## Uso

```bash
python pokemon.py
```

El script:
1. Descargará las imágenes de los primeros 150 Pokémones a `pokemon_dataset/`
2. Procesará las imágenes y las guardará en `pokemon_processed/`
3. Mostrará un resumen de tiempos de ejecución

## Estructura del Proyecto

```
Proyecto-PyC/
├── pika_banner.py          # Banner ASCII art de Pikachu
├── pokemon.py              # Script principal optimizado
├── requirements.txt        # Dependencias del proyecto
├── README.md              # Este archivo
├── venv/                  # Entorno virtual (no versionado)
├── pokemon_dataset/       # Imágenes descargadas (no versionado)
└── pokemon_processed/     # Imágenes procesadas (no versionado)
```

## Constraints Cumplidos

✅ **Máximo 8 cores**: El procesamiento utiliza máximo 8 workers (limitado por `min(8, cpu_count())`)  
✅ **Procesamiento individual**: Cada imagen se descarga y procesa individualmente, aunque no secuencialmente  
✅ **Trabajo progresivo**: Los commits reflejan el trabajo paso a paso

## Autor

Mati05-1

## Repositorio

[GitHub Repository](https://github.com/Mati05-1/Proyecto-Paralelismo-y-Concurrencia)

