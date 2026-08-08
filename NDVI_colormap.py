import os
import sys
import subprocess

import numpy as np

try:
	from tifffile import imread
except ModuleNotFoundError:
	subprocess.check_call([sys.executable, "-m", "pip", "install", "tifffile"])
	from tifffile import imread

try:
	import matplotlib
	matplotlib.use("Agg")
	import matplotlib.pyplot as plt
except ModuleNotFoundError:
	subprocess.check_call([sys.executable, "-m", "pip", "install", "matplotlib"])
	import matplotlib
	matplotlib.use("Agg")
	import matplotlib.pyplot as plt


VMIN = -1.0
VMAX = 1.0
CMAP_NAME = "RdYlGn"


def baca_ndvi_tiff(path):
	data = imread(path)
	data = np.asarray(data, dtype=np.float32)

	if data.ndim == 3:
		if data.shape[2] == 1:
			data = data[:, :, 0]
		else:
			data = data.mean(axis=2)

	if data.ndim != 2:
		raise ValueError(f"Format TIFF tidak didukung: shape={data.shape}")

	return data


def simpan_colormap_png(ndvi_array, png_path):
	clipped = np.clip(ndvi_array, VMIN, VMAX)
	height, width = clipped.shape
	dpi = 100
	fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
	ax.imshow(clipped, cmap=CMAP_NAME, vmin=VMIN, vmax=VMAX)
	ax.axis("off")
	fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
	fig.savefig(png_path, dpi=dpi, bbox_inches=None, pad_inches=0)
	plt.close(fig)


def proses_file_tiff(tiff_path):
	ndvi = baca_ndvi_tiff(tiff_path)
	folder = os.path.dirname(tiff_path)
	nama = os.path.splitext(os.path.basename(tiff_path))[0]
	if nama.lower().endswith("_ndvi"):
		nama = nama[:-5]

	png_path = os.path.join(folder, f"{nama}_NDVI.png")
	simpan_colormap_png(ndvi, png_path)
	print(f"Colormap disimpan: {png_path}")


def main():
	script_dir = os.path.dirname(os.path.abspath(__file__))
	default_data_dir = os.path.join(script_dir, "data")

	if len(sys.argv) > 1:
		target = sys.argv[1]
	else:
		target = default_data_dir

	if os.path.isdir(target):
		files = sorted(
			f for f in os.listdir(target)
			if f.lower().endswith("_ndvi.tif") or f.lower().endswith("_ndvi.tiff")
		)
		if not files:
			print(f"Tidak ada file NDVI TIFF di folder: {target}")
			raise SystemExit(1)

		print(f"Memproses {len(files)} file NDVI TIFF di folder: {target}")
		for nama_file in files:
			proses_file_tiff(os.path.join(target, nama_file))
	else:
		if not os.path.isfile(target):
			print(f"File tidak ditemukan: {target}")
			raise SystemExit(1)

		proses_file_tiff(target)


if __name__ == "__main__":
	main()
