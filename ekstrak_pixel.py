import csv
import os
import subprocess
import sys

import numpy as np

try:
	from tifffile import imread
except ModuleNotFoundError:
	subprocess.check_call([sys.executable, "-m", "pip", "install", "tifffile"])
	from tifffile import imread


def baca_tiff_ndvi(path):
	data = imread(path)
	data = np.asarray(data)

	if data.ndim == 3:
		if data.shape[2] == 1:
			data = data[:, :, 0]
		else:
			data = data.mean(axis=2)

	if data.ndim != 2:
		raise ValueError(f"Format TIFF tidak didukung: shape={data.shape}")

	return data.astype(np.float32)


def simpan_csv_pixel(ndvi_array, csv_path):
	tinggi, lebar = ndvi_array.shape
	with open(csv_path, "w", newline="", encoding="utf-8") as file_csv:
		writer = csv.writer(file_csv)
		writer.writerow(["row", "col", "ndvi"])
		for row in range(tinggi):
			for col in range(lebar):
				writer.writerow([row, col, round(float(ndvi_array[row, col]), 6)])
	# Tambahkan metadata dimensi di bagian akhir file CSV agar mudah diverifikasi
	with open(csv_path, "a", newline="", encoding="utf-8") as file_csv:
		writer = csv.writer(file_csv)
		writer.writerow([])
		writer.writerow(["shape_height", tinggi])
		writer.writerow(["shape_width", lebar])
		writer.writerow(["total_pixels", tinggi * lebar])

def proses_file_tiff(tiff_path):
	ndvi = baca_tiff_ndvi(tiff_path)
	folder = os.path.dirname(tiff_path)
	nama_dasar = os.path.splitext(os.path.basename(tiff_path))[0]
	if nama_dasar.lower().endswith("_ndvi"):
		nama_dasar = nama_dasar[:-5]

	csv_path = os.path.join(folder, f"{nama_dasar}_pixel.csv")
	simpan_csv_pixel(ndvi, csv_path)

	total_piksel = ndvi.size
	print(f"Selesai: {tiff_path}")
	print(f"CSV disimpan: {csv_path}")
	print(f"Dimensi citra: {ndvi.shape[0]} x {ndvi.shape[1]}")
	print(f"Total piksel: {total_piksel:,}")


def main():
	script_dir = os.path.dirname(os.path.abspath(__file__))
	default_data_dir = os.path.join(script_dir, "data")

	if len(sys.argv) > 1:
		target = sys.argv[1]
	else:
		target = default_data_dir
		print(f"Mode batch default: memproses semua *_NDVI.tif/.tiff di folder {target}")

	if os.path.isdir(target):
		files = [
			f for f in os.listdir(target)
			if f.lower().endswith("_ndvi.tif") or f.lower().endswith("_ndvi.tiff")
		]
		if not files:
			print(f"Tidak ada file NDVI TIFF di folder: {target}")
			raise SystemExit(1)

		for nama_file in files:
			proses_file_tiff(os.path.join(target, nama_file))
	else:
		if not os.path.isfile(target):
			print(f"File tidak ditemukan: {target}")
			raise SystemExit(1)

		proses_file_tiff(target)


if __name__ == "__main__":
	main()
