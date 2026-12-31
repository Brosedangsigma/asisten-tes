"""Masukkan semua file .txt di folder 'bahan' ke otak Misha."""
import glob, os

bayi = __import__("tes-ai")
otak = bayi.muat()
konsep = otak.setdefault("konsep", {})
folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bahan")
arti_masuk = baris_masuk = 0

for nama in glob.glob(os.path.join(folder, "*.txt")):
    with open(nama, encoding="utf-8", errors="ignore") as f:
        for baris in f:
            kata, sama, arti = baris.partition("=")
            kunci = " ".join(bayi.pecah(kata))
            if sama and kunci and arti.strip() and len(kunci.split()) <= 3:
                konsep[kunci] = arti.strip()      # baris kamus: kata = arti
                bayi.belajar(otak, baris.replace("=", " "))
                arti_masuk += 1
            elif baris.strip():
                bayi.belajar(otak, baris)         # baris dokumen
                baris_masuk += 1

bayi.simpan(otak)
print(f"Arti kamus: {arti_masuk} | baris dokumen: {baris_masuk} | kosakata: {len(otak['kata'])}")
