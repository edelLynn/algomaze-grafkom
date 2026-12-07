# ALGOMAZE

Visualisasi algoritma BFS (Breadth-First Search) lewat labirin interaktif dibangun dengan Python & Pygame.

## Deskripsi

ALGOMAZE adalah game edukatif yang memungkinkan pengguna untuk memahami cara kerja algoritma BFS melalui visualisasi labirin. Fitur menariknya meliputi:
- Pembuatan labirin acak dengan berbagai ukuran
- Koins untuk menambah skor
- Item buff (cepat) dan nerf (lambat)
- Visualisasi jalan BFS dari start ke goal

## Cara Menjalankan

1. Pastikan Python terinstall (versi 3.8+ direkomendasikan)
2. Install dependensi:
   ```bash
   pip install pygame-ce>=2.5
   ```
3. Jalankan game:
   ```bash
   python main.py
   ```

## Kontrol

- **Gerak player**: Arah panah atau WASD
- **Pilih ukuran labirin**: di menu utama (Kecil 10x10, Sedang 20x20, Besar 30x30)
- **Visualisasi BFS**: Klik tombol "VISUALISASI BFS" saat sedang bermain
- **Reset**: Klik tombol "RESET" untuk memulai lagi
- **Keluar**: Klik "Keluar" dari menu utama

## Struktur Proyek

```
algomaze_project/
├── main.py              # Entry point & utama game loop
├── requirements.txt     # Dependensi
├── algoritma/           # Modul algoritma
│   └── bfs.py           # Implementasi BFS
├── core/                # Modul core
│   └── maze.py          # Definisi Maze & struktur
├── game/                # Modul game
│   ├── collision.py     # Deteksi tabrakan dinding
│   └── player.py        # Kontrol pemain
└── grafik/              # Modul grafis
    └── raster.py        # Fungsi menggambar
```

## Fitur

- ✅ Visualisasi BFS langkah-demi-langkah
- ✅ Sistem koin & skor
- ✅ Item buff (speed up) dan nerf (slow down)
- ✅ Ukuran labirin pilihan ( Kecil/Sedang/Besar)
- ✅ Panel informasi (waktu, langkah, sel BFS)

## Dependencies

- pygame-ce>=2.5