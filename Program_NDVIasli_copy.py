import os
import sys
import numpy as np
import cv2
import matplotlib.pyplot as plt
from matplotlib import cm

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

# Filter hanya gambar NIR dan Red berdasarkan ekstensi file
nir_files = [f for f in files if f.endswith('_NIR.TIF')]
red_files = [f for f in files if f.endswith('_R.TIF')]

# Membuka file .txt untuk menyimpan hasil
output_txt_path = os.path.join(folder_path, 'ndvi_red_percentage.txt')
with open(output_txt_path, 'w') as output_file:
    # Loop melalui semua file NIR untuk mencari pasangan Red yang cocok
    for nir_file in nir_files:
        # Dapatkan nama dasar file tanpa '_NIR.TIF'
        base_name = nir_file.replace('_NIR.TIF', '')

        # Cari file Red yang berpasangan dengan nama dasar yang sama
        red_file = f'{base_name}_R.TIF'

        # Path lengkap untuk gambar NIR dan gambar Red
        nir_image_path = os.path.join(folder_path, nir_file)
        red_image_path = os.path.join(folder_path, red_file)

        # Cek apakah file Red yang sesuai ada di folder
        if red_file in red_files:
            # Memuat gambar NIR dan Red
            nir_image = cv2.imread(nir_image_path, cv2.IMREAD_GRAYSCALE)
            red_image = cv2.imread(red_image_path, cv2.IMREAD_GRAYSCALE)

            # Menghitung NDVI
            nir = nir_image.astype(float)
            red = red_image.astype(float)
            ndvi = (nir - red) / (nir + red + 1e-10)

            # Normalisasi NDVI ke rentang 0-255 untuk visualisasi
            ndvi_normalized = cv2.normalize(ndvi, None, 0, 255, cv2.NORM_MINMAX)
            ndvi_normalized = ndvi_normalized.astype(np.uint8)

            # Menggunakan colormap dari matplotlib (cmap 'RdYlGn' seperti pada plot)
            colormap = cm.get_cmap('RdYlGn')
            ndvi_colored = colormap(ndvi_normalized / 255.0)  # Normalisasi ke rentang 0-1
            ndvi_colored = (ndvi_colored[:, :, :3] * 255).astype(np.uint8)  # Konversi ke RGB 8-bit

            # Resize output NDVI agar ukurannya konsisten
            ndvi_colored = cv2.resize(ndvi_colored, (512, 512), interpolation=cv2.INTER_AREA)

            # Menyimpan gambar NDVI dengan colormap
            ndvi_output_path = os.path.join(folder_path, f'{base_name}_NDVI_Colored.png')
            cv2.imwrite(ndvi_output_path, cv2.cvtColor(ndvi_colored, cv2.COLOR_RGB2BGR))  # OpenCV menggunakan BGR, jadi konversi diperlukan

            # Menghitung persentase warna merah dalam gambar NDVI berwarna
            red_channel = ndvi_colored[:, :, 0]  # Kanal merah dari gambar RGB
            total_pixels = red_channel.size
            red_pixels = np.sum(red_channel > 200)  # Menghitung piksel merah dengan intensitas > 150
            red_percentage = (red_pixels / total_pixels) * 100

            # Menyimpan hasil ke file .txt
            output_file.write(f'{base_name}_NDVI_Colored.png: {red_percentage:.2f}% merah\n')

            print(f'NDVI berwarna berhasil disimpan untuk: {base_name}, Persentase warna merah: {red_percentage:.2f}%')
        else:
            print(f'Tidak ada pasangan gambar Red untuk: {base_name}')