import difflib, json, os, re, tkinter as tk
from datetime import datetime
bayi = __import__("tes-ai")     # otak: tes-ai.py, harus satu folder

# ===== BAGIAN YANG AMAN DIUBAH =====
NAMA = "Misha"
BIRU, LATAR, TUA = "#5B97FB", "#F4F8FF", "#1E3A6E"
ATAS, TOMBOL = "#E3EEFF", "#C5DCF2"

FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(FOLDER, "ingatan.json")

def muat():
    try:
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

ingatan = muat()
otak = bayi.muat()              # isi otak_bayi.json

terakhir = ("", "")

def jawab(teks):
    global terakhir
    t = teks.lower().strip(" ?!.")
    if t == "salah" and terakhir[0]:        # lupakan jawaban terakhir
        tanya, balas = terakhir
        def cocok(p, j):
            return j == balas and bayi.mirip(p, tanya) > 0.5
        for k in [k for k, v in ingatan.items() if cocok(k, v)]:
            del ingatan[k]
        otak["ingatan"] = [m for m in otak["ingatan"] if not cocok(m[0], m[1])]
        otak.get("konsep", {}).pop(tanya.removeprefix("apa itu "), None)
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(ingatan, f, ensure_ascii=False, indent=2)
        bayi.simpan(otak)
        terakhir = ("", "")
        return "Maaf, sudah aku lupakan."
    balas = olah(teks)
    if not t.startswith("ajar "):
        terakhir = (t, balas)
    return balas

SAPAAN = {"halo": "Halo! Senang ngobrol sama kamu. Ada yang bisa aku bantu?",
          "hai": "Hai! Lagi ngerjain apa hari ini?",
          "apa kabar": "Aku baik. Kamu sendiri gimana?",
          "siapa kamu": "Aku Misha, asisten yang masih belajar dari kamu.",
          "makasih": "Sama-sama!"}

def olah(teks):
    t = teks.lower().strip(" ?!.")
    if t.startswith("ajar "):               # ajar pertanyaan = jawaban
        tanya, _, balas = teks[5:].partition("=")
        if not balas.strip():
            return "Formatnya: ajar pertanyaan = jawaban"
        ingatan[tanya.lower().strip(" ?!.")] = balas.strip()
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(ingatan, f, ensure_ascii=False, indent=2)
        bayi.belajar(otak, balas)
        bayi.ingat(otak, tanya.strip(), balas.strip(), 3)
        bayi.simpan(otak)
        return "Oke, sudah aku ingat."
    hasil = bayi.paham(otak, teks)
    if hasil:
        bayi.simpan(otak)
        return hasil
    # ----- tambah kemampuan baru di sini -----
    soal = t.split("=")[0].replace("x", "*").replace("×", "*").replace("÷", "/").strip()
    if re.fullmatch(r"[\d\s.+\-*/()]+", soal) and "**" not in soal:
        if re.search(r"\d\s*[+\-*/]", soal):
            try:
                return f"{soal} = {round(eval(soal), 6)}"
            except (SyntaxError, ArithmeticError):
                pass
    if "jam" in t.split():
        return "Sekarang jam " + datetime.now().strftime("%H:%M")
    if "tanggal" in t.split():
        return "Hari ini " + datetime.now().strftime("%d-%m-%Y")
    mirip = difflib.get_close_matches(t, ingatan, n=1, cutoff=0.7)
    if mirip and not bayi.dilarang(otak, t, ingatan[mirip[0]]):
        return ingatan[mirip[0]]
    # cari di ajaran lama milik si bayi
    calon = [(bayi.mirip(t, p), j) for p, j, b in otak["ingatan"]
             if b >= 2 and not bayi.dilarang(otak, t, j)]
    skor, balasan = max(calon, default=(0, ""))
    if skor > 0.5:
        return balasan
    for kunci, balas in SAPAAN.items():
        if t == kunci:
            return balas
    bayi.belajar(otak, teks)
    bayi.simpan(otak)
    return f"Hmm, aku belum paham soal itu. Mau ajari aku? Ketik:\najar {t} = jawabanmu"

# ===== TAMPILAN (mengikuti Board.pdf) =====
RIWAYAT = os.path.join(FOLDER, "riwayat.json")

def kotak(k, x1, y1, x2, y2, r, warna, **opsi):
    r = min(r, (x2-x1)/2, (y2-y1)/2)
    p = [x1+r,y1, x1+r,y1, x2-r,y1, x2-r,y1, x2,y1, x2,y1+r, x2,y1+r, x2,y2-r, x2,y2-r,
         x2,y2, x2-r,y2, x2-r,y2, x1+r,y2, x1+r,y2, x1,y2, x1,y2-r, x1,y2-r,
         x1,y1+r, x1,y1+r, x1,y1]
    return k.create_polygon(p, smooth=True, fill=warna, outline="", **opsi)

def main():
    app = tk.Tk()
    app.title(NAMA)
    app.resizable(False, False)
    k = tk.Canvas(app, width=360, height=640, bg=ATAS, highlightthickness=0)
    k.pack()
    kotak(k, 0, 57, 360, 700, 28, "#C3D0EA")
    kotak(k, 0, 60, 360, 700, 28, LATAR)

    kotak(k, 12, 17, 49, 54, 13, "#B9C9E6", tags="menu")
    kotak(k, 10, 15, 47, 51, 13, "white", tags="menu")
    k.create_text(29, 33, text="☰", fill="black", font=("Sans", -19), tags="menu")

    chat = tk.Canvas(app, bg=LATAR, highlightthickness=0)
    logo = os.path.join(FOLDER, "logo_transparan.png")
    if os.path.exists(logo):
        app.besar = tk.PhotoImage(file=logo).subsample(5)
        app.kecil = tk.PhotoImage(file=logo).subsample(24)

    try:
        with open(RIWAYAT, encoding="utf-8") as f:
            semua = json.load(f)
    except (FileNotFoundError, ValueError):
        semua = []
    data = {"chat": [], "y": 10, "sibuk": False, "menu": None}

    def bawah_sekali():
        chat.config(scrollregion=(0, 0, 344, max(data["y"], 476)))
        chat.yview_moveto(1)

    def gelembung(teks):                      # pesan kamu: kanan
        t = chat.create_text(0, data["y"] + 9, text=teks, anchor="nw", width=220,
                             fill="white", font=("Sans", -14))
        x1, y1, x2, y2 = chat.bbox(t)
        geser = 318 - (x2 - x1)
        chat.move(t, geser, 0)
        kotak(chat, x1+geser-13, y1-8, x2+geser+13, y2+8, 18, BIRU)
        chat.tag_raise(t)
        data["y"] = y2 + 24

    def balasan():                            # pesan Misha: kiri, tanpa kotak
        y = data["y"]
        if hasattr(app, "kecil"):
            chat.create_image(8, y, image=app.kecil, anchor="nw")
        chat.create_text(44, y + 9, text=NAMA, anchor="w", fill=BIRU,
                         font=("Sans", -12, "bold"))
        return chat.create_text(12, y + 26, anchor="nw", width=310, fill=TUA,
                                font=("Sans", -14))

    def isi(t, teks):
        chat.itemconfig(t, text=teks)
        data["y"] = chat.bbox(t)[3] + 18
        bawah_sekali()

    def sambutan():
        chat.place_forget()
        k.delete("sambutan")
        if hasattr(app, "besar"):
            k.create_image(180, 310, image=app.besar, tags="sambutan")
        k.create_text(180, 374, text=f"HALO I'M {NAMA.upper()}", fill=BIRU,
                      font=("Sans", -17), tags="sambutan")

    def buka(pesan):
        if data["sibuk"]:
            return
        tutup_menu()
        chat.delete("all")
        data["chat"], data["y"] = pesan, 10
        if not pesan:
            return sambutan()
        k.delete("sambutan")
        chat.place(x=8, y=68, width=344, height=470)
        for siapa, teks in pesan:
            if siapa == "kamu":
                gelembung(teks)
            else:
                isi(balasan(), teks)
        bawah_sekali()

    def simpan_riwayat():
        if not any(c is data["chat"] for c in semua):
            semua.append(data["chat"])
        with open(RIWAYAT, "w", encoding="utf-8") as f:
            json.dump(semua, f, ensure_ascii=False)

    def tutup_menu():
        if data["menu"]:
            data["menu"].destroy()
            data["menu"] = None

    def buka_menu(event=None):
        if data["menu"]:
            return tutup_menu()
        m = data["menu"] = tk.Frame(app, bg="white")
        m.place(x=0, y=0, width=260, height=640)
        def tombol(teks, aksi, warna=TUA):
            tk.Button(m, text=teks, command=aksi, anchor="w", relief="flat", bd=0,
                      bg="white", fg=warna, font=("Sans", -14), padx=16,
                      pady=8).pack(fill="x")
        tombol("✕  Tutup", tutup_menu)
        tombol("＋  Chat baru", lambda: buka([]), BIRU)
        tk.Label(m, text="Riwayat", bg="white", fg="#6B7A99").pack(anchor="w", padx=16)
        for c in semua[::-1][:12]:
            tombol(c[0][1][:28], lambda c=c: buka(c))

    # ----- kolom ketik -----
    def buka_menu(event=None):
        if data["menu"]:
            return tutup_menu()
        m = data["menu"] = tk.Canvas(app, width=360, height=640, bg="#9AA3B5",
                                     highlightthickness=0)
        m.place(x=0, y=0)
        kotak(m, -30, 0, 310, 640, 28, "#F3F6FC")
        if hasattr(app, "kecil"):
            m.create_image(24, 48, image=app.kecil, anchor="w")
        m.create_text(62, 48, text=NAMA, anchor="w", fill=TUA, font=("Serif", -28, "bold"))
        m.create_text(26, 100, text="Terbaru", anchor="w", fill="#6B7A99", font=("Sans", -14))
        for i, c in enumerate(semua[::-1][:8]):
            y = 138 + i * 48
            tag = f"chat{i}"
            warna = "#E2E9F7" if c is data["chat"] else "#F3F6FC"
            kotak(m, 12, y - 21, 298, y + 21, 14, warna, tags=tag)
            judul = c[0][1]
            if len(judul) > 30:
                judul = judul[:30] + "…"
            m.create_text(26, y, text=judul, anchor="w", fill=TUA,
                          font=("Sans", -15), tags=tag)
            m.tag_bind(tag, "<Button-1>", lambda e, c=c: buka(c))
        m.create_oval(236, 562, 292, 618, fill=TUA, outline="", tags="tulis")
        m.create_text(264, 590, text="✎", fill="white", font=("Sans", -24), tags="tulis")
        m.tag_bind("tulis", "<Button-1>", lambda e: buka([]))
        m.bind("<Button-1>", lambda e: e.x > 310 and tutup_menu())
    kotak(k, 20, 551, 340, 598, 24, "#AFC0DF")
    kotak(k, 20, 547, 340, 594, 24, "white")
    kotak(k, 270, 549, 326, 590, 21, TOMBOL, tags="kirim")
    k.create_text(299, 570, text="➤", fill="black", font=("Sans", -18), tags="kirim")
    k.create_text(41, 570, text="+", fill="black", font=("Sans", -24), tags="baru")
    petunjuk = f"Tanya {NAMA.lower()}"
    kolom = tk.Entry(app, relief="flat", bd=0, highlightthickness=0, bg="white",
                     fg="#6B7A99", font=("Sans", -15))
    kolom.insert(0, petunjuk)
    k.create_window(66, 570, anchor="w", window=kolom, width=196)

    def masuk(event):
        if kolom.get() == petunjuk:
            kolom.delete(0, "end")
            kolom.config(fg=TUA)

    def keluar(event):
        if not kolom.get():
            kolom.config(fg="#6B7A99")
            kolom.insert(0, petunjuk)

    def ketik(t, kata, n):                    # jawaban muncul per kata
        isi(t, " ".join(kata[:n]))
        if n < len(kata):
            app.after(45, ketik, t, kata, n + 1)
        else:
            data["sibuk"] = False

    def pikir(t, teks, n=0):                  # titik-titik "sedang mengetik"
        if n < 4:
            isi(t, "● " * (n % 3 + 1))
            return app.after(180, pikir, t, teks, n + 1)
        balas = jawab(teks)
        data["chat"].append(["misha", balas])
        simpan_riwayat()
        ketik(t, balas.split(" "), 1)

    def kirim(event=None):
        teks = kolom.get().strip()
        if not teks or teks == petunjuk or data["sibuk"]:
            return
        kolom.delete(0, "end")
        if not data["chat"]:
            k.delete("sambutan")
            chat.place(x=8, y=68, width=344, height=470)
        data["chat"].append(["kamu", teks])
        data["sibuk"] = True
        gelembung(teks)
        pikir(balasan(), teks)

    def gulir(arah):
        if data["y"] > 470:
            chat.yview_scroll(arah, "units")

    chat.config(yscrollincrement=30)
    chat.bind("<Button-4>", lambda e: gulir(-1))
    chat.bind("<Button-5>", lambda e: gulir(1))
    k.tag_bind("kirim", "<Button-1>", kirim)
    k.tag_bind("menu", "<Button-1>", buka_menu)
    k.tag_bind("baru", "<Button-1>", lambda e: buka([]))
    kolom.bind("<Return>", kirim)
    kolom.bind("<FocusIn>", masuk)
    kolom.bind("<FocusOut>", keluar)
    sambutan()
    app.mainloop()

if __name__ == "__main__":
    main()
