import os
import sys
import subprocess
import numpy as np

try:
    from tifffile import imread, imwrite
except ModuleNotFoundError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'tifffile'])
    from tifffile import imread, imwrite

# Path ke folder yang berisi semua gambar.
# Bisa diisi lewat argumen command line, misalnya:
# python Program_NDVIasli.py "E:\path\ke\folder_gambar"
script_dir = os.path.dirname(os.path.abspath(__file__))
default_folder_path = os.path.join(script_dir, 'data')
folder_path = sys.argv[1] if len(sys.argv) > 1 else default_folder_path

if not os.path.isdir(folder_path):
    print(f'Folder input tidak ditemukan: {folder_path}')
    print('Jalankan dengan path folder yang benar, contoh: python Program_NDVIasli.py "E:\\data\\gambardrone\\vegetatif"')
    raise SystemExit(1)

# Mendapatkan semua file dalam folder
files = os.listdir(folder_path)

# Filter hanya gambar NIR dan Red berdasarkan ekstensi file, case-insensitive
nir_files = [
    f for f in files
    if f.lower().endswith('_nir.tif') or f.lower().endswith('_nir.tiff')
]
red_files = [
    f for f in files
    if f.lower().endswith('_r.tif') or f.lower().endswith('_r.tiff')
]

# Membuka file .txt untuk menyimpan hasil
output_txt_path = os.path.join(folder_path, 'ndvi_red_percentage.txt')
with open(output_txt_path, 'w') as output_file:
    # Loop melalui semua file NIR untuk mencari pasangan Red yang cocok
    for nir_file in nir_files:
        # Dapatkan nama dasar file tanpa suffix NIR
        nir_lower = nir_file.lower()
        if nir_lower.endswith('_nir.tiff'):
            base_name = nir_file[:-9]
        else:
            base_name = nir_file[:-8]

        # Cari file Red yang berpasangan dengan nama dasar yang sama
        red_candidates = [f'{base_name}_R.TIF', f'{base_name}_R.tif', f'{base_name}_R.TIFF', f'{base_name}_R.tiff']

        # Path lengkap untuk gambar NIR dan gambar Red
        nir_image_path = os.path.join(folder_path, nir_file)

        # Cek apakah file Red yang sesuai ada di folder
        red_file = next((candidate for candidate in red_candidates if candidate in red_files), None)
        if red_file:
            red_image_path = os.path.join(folder_path, red_file)

            # Memuat gambar NIR dan Red
            nir_image = imread(nir_image_path)
            red_image = imread(red_image_path)

            # Menghitung NDVI
            nir = nir_image.astype(float)
            red = red_image.astype(float)
            ndvi = (nir - red) / (nir + red + 1e-10)

            # Simpan NDVI sebagai TIFF grayscale 1-channel dengan nilai asli
            ndvi_output_path = os.path.join(folder_path, f'{base_name}_NDVI.tiff')
            ndvi_float32 = ndvi.astype(np.float32)
            imwrite(ndvi_output_path, ndvi_float32, photometric='minisblack')

            # Menyimpan hasil ringkas ke file .txt
            output_file.write(f'{base_name}_NDVI.tiff: tersimpan, mean NDVI = {ndvi_float32.mean():.4f}\n')

            print(f'NDVI grayscale berhasil disimpan untuk: {base_name} -> {ndvi_output_path}')
        else:
            print(f'Tidak ada pasangan gambar Red untuk: {base_name}')