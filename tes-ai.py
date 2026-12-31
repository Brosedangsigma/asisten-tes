#!/usr/bin/env python3
"""AI Bayi: mulai tanpa kata apa pun, lalu belajar dari obrolanmu."""
import json, os, random, re

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "otak_bayi.json")
# Aksara Jepang/Tionghoa dipecah per huruf; bahasa lain dipecah per spasi
CJK = r"\u3040-\u30ff\u3400-\u9fff"
POLA = re.compile(rf"[{CJK}]|[^\s{CJK}]+")
# (minimal kosakata, minimal kecerdasan, nama tahap)
TAHAP = [(0, 0, "Bayi baru lahir"), (10, 2, "Mengoceh"), (30, 5, "Kata pertama"),
         (150, 20, "Balita"), (500, 60, "Anak kecil")]

# Kata yang maksudnya sama (tambah sendiri di sini)
SAMA = {"gimana": "bagaimana", "knp": "kenapa", "lu": "kamu", "lo": "kamu", "gw": "aku",
        "gue": "aku", "saya": "aku", "gak": "tidak", "nggak": "tidak", "pukul": "jam"}

def muat():
    try:
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"kata": {}, "rantai": {}, "ingatan": []}

def simpan(otak):
    with open(FILE + ".tmp", "w", encoding="utf-8") as f:
        json.dump(otak, f, ensure_ascii=False)
    os.replace(FILE + ".tmp", FILE)

def pecah(teks):
    hasil = (t.strip(".,!?;:\"'()。、！？،؟") for t in POLA.findall(teks.lower()))
    return [t for t in hasil if t]

def gabung(token):
    return re.sub(rf"(?<=[{CJK}]) (?=[{CJK}])", "", " ".join(token))

def mirip(a, b):
    """Kemiripan potongan 3 huruf, bisa untuk bahasa apa saja."""
    def potong(s):
        s = f" {gabung([SAMA.get(t, t) for t in pecah(s)])} "
        return {s[i:i+3] for i in range(len(s) - 2)}
    x, y = potong(a), potong(b)
    return len(x & y) / len(x | y) if x | y else 0

def belajar(otak, teks):
    token = pecah(teks)
    if not token:
        return
    for t in token:
        otak["kata"][t] = otak["kata"].get(t, 0) + 1
    urut = ["<mulai>"] + token + ["<akhir>"]
    for a, b in zip(urut, urut[1:]):
        pilihan = otak["rantai"].setdefault(a, {})
        pilihan[b] = pilihan.get(b, 0) + 1

def ingat(otak, pemicu, jawaban, bobot=1):
    if bobot >= 2:          # diajarkan atau dipuji lagi: penalti dicabut
        otak["hitam"] = [h for h in otak.get("hitam", [])
                         if not (h[1] == jawaban and mirip(h[0], pemicu) > 0.5)]
    elif dilarang(otak, pemicu, jawaban):
        return
    for m in otak["ingatan"]:
        if m[0] == pemicu and m[1] == jawaban:
            m[2] = max(-3, min(10, m[2] + bobot))
            return
    otak["ingatan"].append([pemicu, jawaban, bobot])

def lupakan(otak, pemicu, jawaban):
    """Penalti: hapus ingatan yang salah dan masukkan ke daftar hitam."""
    otak.setdefault("hitam", []).append([pemicu, jawaban])
    otak["ingatan"] = [m for m in otak["ingatan"] if m[:2] != [pemicu, jawaban]]

def dilarang(otak, pemicu, jawaban):
    return any(j == jawaban and mirip(p, pemicu) > 0.5 for p, j in otak.get("hitam", []))

def rantai_konsep(konsep, benda):
    hasil = []
    while benda in konsep and konsep[benda] not in hasil:
        benda = konsep[benda]
        hasil.append(benda)
    return hasil

def paham(otak, teks):
    """Belajar 'X adalah Y', lalu menyimpulkan. None kalau bukan soal konsep."""
    konsep = otak.setdefault("konsep", {})
    kata = pecah(teks)
    t = " ".join(kata)
    if t.startswith("apa itu "):
        benda = t[8:]
        jenis = rantai_konsep(konsep, benda)
        if jenis:
            return f"{benda} adalah " + ", yang juga ".join(jenis)
        return f"Aku belum tahu. Ajari: {benda} adalah ..."
    if kata[:1] == ["apakah"]:
        for i in range(2, len(kata)):
            benda = " ".join(kata[1:i])
            jenis = " ".join(k for k in kata[i:] if k not in ("itu", "adalah", "termasuk"))
            if jenis in rantai_konsep(konsep, benda):
                return f"Iya, {benda} itu {jenis}."
        return "Aku belum tahu."
    benda, ada, jenis = t.partition(" adalah ")
    if ada and not teks.strip().endswith("?") and len(benda.split()) <= 3:
        konsep[benda] = jenis
        return f"Oh, {benda} itu {jenis}."
    return None

def kecerdasan(otak):
    """Jumlah tanggapan yang sudah dikuasai (diajarkan, dipuji, atau diulang)."""
    return sum(1 for _, _, bobot in otak["ingatan"] if bobot >= 2)

def level(otak):
    kosakata, pintar = len(otak["kata"]), kecerdasan(otak)
    return max(i for i, (k, p, _) in enumerate(TAHAP) if kosakata >= k and pintar >= p)

def susun_kalimat(otak, maks):
    kata, hasil = "<mulai>", []
    while len(hasil) < maks:
        pilihan = otak["rantai"].get(kata)
        if not pilihan:
            break
        kata = random.choices(list(pilihan), list(pilihan.values()))[0]
        if kata == "<akhir>":
            break
        hasil.append(kata)
    return gabung(hasil)

def jawab(otak, teks):
    lv = level(otak)
    ocehan = random.choice(["ooo...", "ba-ba", "da... da?", "ngg!", "ma-ma"])
    if lv == 0:
        return ocehan
    # Cari pengalaman yang mirip
    calon = [(mirip(teks, p) * (1 + b / 10), j) for p, j, b in otak["ingatan"]
             if b > 0 and not dilarang(otak, teks, j)]
    skor, balasan = max(calon, default=(0, ""))
    if lv >= 2 and skor > 0.35:
        return balasan
    if lv == 1:
        kata = random.choice(list(otak["kata"]))
        return random.choice([ocehan, f"{kata[:2]}... {kata[:2]}!"])
    if lv == 2:
        return random.choices(list(otak["kata"]), list(otak["kata"].values()))[0] + "?"
    return susun_kalimat(otak, 6 if lv == 3 else 15) or ocehan

def main():
    otak = muat()
    bayi, manusia = "", ""  # ucapan terakhir masing-masing
    print("Perintah: /bagus  /salah  /ajar <jawaban>  /status  /keluar")
    while True:
        try:
            teks = input("\nKamu : ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if teks == "/keluar":
            break
        elif teks == "/status":
            lv = level(otak)
            print(f"Tahap: {TAHAP[lv][2]} | kosakata: {len(otak['kata'])} | kecerdasan: {kecerdasan(otak)}")
            if lv + 1 < len(TAHAP):
                k, p, nama = TAHAP[lv + 1]
                print(f"Menuju {nama}: butuh {k} kata dan kecerdasan {p}")
        elif teks in ("/bagus", "/salah") and manusia:
            if teks == "/bagus":
                ingat(otak, manusia, bayi, 2)
            else:
                lupakan(otak, manusia, bayi)
            print("Bayi : " + ("hehe!" if teks == "/bagus" else "uu..."))
        elif teks.startswith("/ajar ") and manusia:
            contoh = teks[6:].strip()
            belajar(otak, contoh)
            ingat(otak, manusia, contoh, 3)
            print(f"Bayi : {contoh}...")
        elif teks and not teks.startswith("/"):
            belajar(otak, teks)
            if bayi:  # meniru cara manusia menanggapi ucapannya
                ingat(otak, bayi, teks)
            manusia, bayi = teks, paham(otak, teks) or jawab(otak, teks)
            print(f"Bayi : {bayi}")
        simpan(otak)
    simpan(otak)

if __name__ == "__main__":
    main()
