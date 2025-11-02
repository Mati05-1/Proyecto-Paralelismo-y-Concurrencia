'''
@tortolala
Pokemon image processing pipeline.
'''

from PIL import Image, ImageOps, ImageFilter, ImageEnhance
from pika_banner import print_pikachu
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
from multiprocessing import Pool, cpu_count
import requests
import time
import os


def download_single_pokemon(i, dir_name, base_url):
    '''
    Descarga una sola imagen de pokémon.
    Retorna (success, file_name, error_message)
    '''
    file_name = f'{i:03d}.png'
    url = f'{base_url}/{file_name}'
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        img_path = os.path.join(dir_name, file_name)
        with open(img_path, 'wb') as f:
            f.write(response.content)
        return (True, file_name, None)
    except requests.exceptions.RequestException as e:
        return (False, file_name, str(e))


def download_pokemon(n=150, dir_name='pokemon_dataset', max_workers=20):
    '''
    Descarga las imágenes de los primeros n Pokemones usando concurrencia (ThreadPoolExecutor).
    '''

    os.makedirs(dir_name, exist_ok=True)
    base_url = 'https://raw.githubusercontent.com/HybridShivam/Pokemon/master/assets/imagesHQ' 

    print(f'\nDescargando {n} pokemones con {max_workers} workers concurrentes...\n')
    start_time = time.time()
    
    # Usar ThreadPoolExecutor para I/O bound tasks
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Enviar todas las tareas
        futures = {executor.submit(download_single_pokemon, i, dir_name, base_url): i 
                   for i in range(1, n + 1)}
        
        # Procesar resultados conforme se completan
        errors = []
        with tqdm(total=n, desc='Descargando', unit='img') as pbar:
            for future in as_completed(futures):
                success, file_name, error = future.result()
                if success:
                    pbar.update(1)
                else:
                    errors.append((file_name, error))
                    pbar.update(1)
    
    # Mostrar errores si los hay
    if errors:
        for file_name, error in errors:
            print(f'  Error descargando {file_name}: {error}')
    
    total_time = time.time() - start_time
    print(f'  Descarga completada en {total_time:.2f} segundos')
    print(f'  Promedio: {total_time/n:.2f} s/img')
    
    return total_time


def process_single_image(args):
    '''
    Procesa una sola imagen aplicando múltiples transformaciones.
    args: (image_name, dir_origin, dir_name)
    Retorna (success, image_name, error_message)
    '''
    image, dir_origin, dir_name = args
    try:
        path_origin = os.path.join(dir_origin, image)
        img = Image.open(path_origin).convert('RGB')
        
        # Transformaciones a imagen (CPU-intensive task)
        img = img.filter(ImageFilter.GaussianBlur(radius=10))
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.5)
        img = img.filter(ImageFilter.EDGE_ENHANCE_MORE)
        img_inv = ImageOps.invert(img)
        img_inv = img_inv.filter(ImageFilter.GaussianBlur(radius=5))
        width, height = img_inv.size
        img_inv = img_inv.resize((width * 2, height * 2), Image.LANCZOS)
        img_inv = img_inv.resize((width, height), Image.LANCZOS)
    
        saving_path = os.path.join(dir_name, image)
        img_inv.save(saving_path, quality=95)
        return (True, image, None)
    except Exception as e:
        return (False, image, str(e))


def process_pokemon(dir_origin='pokemon_dataset', dir_name='pokemon_processed', max_workers=None):
    '''
    Procesa las imágenes aplicando múltiples transformaciones usando paralelismo (multiprocessing).
    '''

    os.makedirs(dir_name, exist_ok=True)
    images = sorted([f for f in os.listdir(dir_origin) if f.endswith('.png')])
    total = len(images)
    
    # Limitar a 8 cores máximo como se especifica en los constraints
    if max_workers is None:
        max_workers = min(8, cpu_count())
    
    print(f'\nProcesando {total} imágenes con {max_workers} workers paralelos...\n')
    start_time = time.time()
    
    # Preparar argumentos para cada imagen
    args_list = [(image, dir_origin, dir_name) for image in images]
    
    # Usar multiprocessing.Pool para CPU bound tasks
    errors = []
    with Pool(processes=max_workers) as pool:
        # Usar imap para procesar con tqdm
        with tqdm(total=total, desc='Procesando', unit='img') as pbar:
            for success, image, error in pool.imap(process_single_image, args_list):
                if success:
                    pbar.update(1)
                else:
                    errors.append((image, error))
                    pbar.update(1)
    
    # Mostrar errores si los hay
    if errors:
        for image, error in errors:
            print(f'  Error procesando {image}: {error}')
    
    total_time = time.time() - start_time
    print(f'  Procesamiento completado en {total_time:.2f} segundos')
    print(f'  Promedio: {total_time/total:.2f} s/img\n')
    
    return total_time


if __name__ == '__main__':

    print('='*60)
    print_pikachu()
    print('   POKEMON IMAGE PROCESSING PIPELINE')
    print('='*60)
    
    # Fase 1: Descarga (I/O Bound)
    download_time = download_pokemon()
    
    # Fase 2: Procesamiento (CPU Bound)
    processing_time = process_pokemon()
    
    # Resumen final
    total_time = download_time + processing_time

    print('='*60)
    print('RESUMEN DE TIEMPOS\n')
    print(f'  Descarga:        {download_time:.2f} seg')
    print(f'  Procesamiento:   {processing_time:.2f} seg\n')
    print(f'  Total:           {total_time:.2f} seg')
    print('='*60)

