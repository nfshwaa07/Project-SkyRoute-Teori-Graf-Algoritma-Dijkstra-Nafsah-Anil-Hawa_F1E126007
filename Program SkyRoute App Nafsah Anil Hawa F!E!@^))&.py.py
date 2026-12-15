"""SkyRoute: pencarian rute penerbangan antarbandara (teori graf + Dijkstra).
Nafsah Anil Hawa | F1E126007 | Matematika Diskrit
Jalankan: python skyroute_app.py
"""
import copy
import heapq
import json
import math
import os
import tkinter as tk
from tkinter import ttk, messagebox

BIRU, TUA, LAUT, DARAT, TEPI = "#1f5fa8", "#153e73", "#a9dcf5", "#bfe6a8", "#5f9a57"
KUNING, ORANYE, LANGIT = "#ffc93c", "#ff7a59", "#e3f3fd"
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skyroute_data_v2.json")

# kode: [nama, kota, bujur, lintang]
BANDARA = {
    "CGK": ["Soekarno-Hatta", "Jakarta", 106.7, -6.1],
    "KNO": ["Kualanamu", "Medan", 98.9, 3.6],
    "YIA": ["Yogyakarta International Airport", "Yogyakarta", 110.1, -7.9],
    "SUB": ["Juanda", "Surabaya", 112.8, -7.4],
    "DPS": ["Ngurah Rai", "Bali", 115.2, -8.7],
    "BPN": ["Sepinggan", "Balikpapan", 116.9, -1.3],
    "UPG": ["Sultan Hasanuddin", "Makassar", 119.6, -5.1],
    "MDC": ["Sam Ratulangi", "Manado", 124.9, 1.5],
    "AMQ": ["Pattimura", "Ambon", 128.1, -3.7],
    "SOQ": ["Domine Eduard Osok", "Sorong", 131.3, -.9],
    "DJJ": ["Sentani", "Jayapura", 140.5, -2.6],
    "MKQ": ["Mopah", "Merauke", 140.4, -8.5],
}
JALUR = [["CGK", "KNO", 1390], ["CGK", "YIA", 430], ["KNO", "SUB", 2190],
         ["KNO", "DPS", 2270], ["YIA", "SUB", 290], ["SUB", "DPS", 305],
         ["CGK", "BPN", 1250], ["SUB", "BPN", 815], ["BPN", "UPG", 515], ["SUB", "UPG", 790],
         ["DPS", "UPG", 630], ["UPG", "MDC", 960], ["UPG", "AMQ", 955], ["MDC", "SOQ", 755],
         ["AMQ", "SOQ", 475], ["AMQ", "DJJ", 1385], ["SOQ", "DJJ", 1040], ["DJJ", "MKQ", 660]]

PULAU = [
    [(95.3, 5.6), (97.5, 5.2), (100.4, 2.3), (103.8, .3), (106, -3), (105.8, -5.9), (102, -4), (97, 2.5)],
    [(105.2, -6.1), (108.6, -6.7), (112.8, -7), (114.4, -7.7), (114.4, -8.7), (108.5, -7.8), (105.3, -6.8)],
    [(114.5, -8.1), (115.7, -8.4), (115.2, -8.8), (114.6, -8.4)],
    [(116, -8.4), (119, -8.3), (119, -8.8), (116, -8.9)],
    [(109, 1.8), (113, 3.3), (117, 7), (118, 2), (119, 1), (116, -3.8), (110.2, -2.9), (109, -.5)],
    [(99, 7), (103, 6), (104.2, 1.4), (101, 3)],
    [(119.4, -5.5), (118.8, -2.8), (119.8, .2), (120.8, 1.3), (125.2, 1.7), (124.5, .4), (121, .4), (120.3, -.8),
     (123.3, -.8), (121.5, -1.9), (123, -4.6), (121.6, -4.8), (120.9, -2.8), (120.4, -5.5)],
    [(127.5, 2.1), (128.7, .3), (127.9, .5), (128.3, -.8), (127.6, 0)],
    [(127.9, -3), (130.8, -3.1), (130.7, -3.9), (128, -3.8)],
    [(123.5, -10.3), (127.2, -8.3), (127, -8.9), (124, -10.4)],
    [(131, -.8), (134.2, -.9), (135, -3.3), (138, -1.6), (141, -2.6), (141, -9.2), (138, -7.5), (138.8, -6.5),
     (137, -5), (132.8, -4), (133.8, -2.8), (132, -2.2)],
]


def km(n):
    return f"{n:,} km".replace(",", ".")


class Graf:
    """Graf berbobot tidak berarah (adjacency list)."""

    def __init__(self):
        self.reset()
        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                d = json.load(f)
            self.bandara, self.jalur = d["bandara"], d["jalur"]
        except (OSError, ValueError, KeyError):
            pass

    def reset(self):
        self.bandara = copy.deepcopy(BANDARA)
        self.jalur = copy.deepcopy(JALUR)

    def simpan(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({"bandara": self.bandara, "jalur": self.jalur}, f)

    def adj(self):
        g = {k: {} for k in self.bandara}
        for u, v, w in self.jalur:
            g[u][v] = g[v][u] = w
        return g

    def hapus(self, u, v):
        self.jalur = [j for j in self.jalur if {j[0], j[1]} != {u, v}]

    def dijkstra(self, asal, tujuan):
        g = self.adj()
        jarak = {k: math.inf for k in g}
        jarak[asal] = 0
        sebelum, selesai, langkah = {}, set(), []
        antrean = [(0, asal)]
        while antrean:
            d, u = heapq.heappop(antrean)
            if u in selesai:
                continue
            selesai.add(u)
            ubah = []
            for v, w in g[u].items():
                if v not in selesai and d + w < jarak[v]:
                    jarak[v], sebelum[v] = d + w, u
                    heapq.heappush(antrean, (d + w, v))
                    ubah.append(f"{v}={km(d + w)}")
            langkah.append((len(langkah) + 1, u, km(d), ", ".join(ubah) or "-"))
            if u == tujuan:
                break
        if jarak[tujuan] == math.inf:
            return None, None, langkah
        rute = [tujuan]
        while rute[0] != asal:
            rute.insert(0, sebelum[rute[0]])
        return rute, jarak[tujuan], langkah

    def semua_rute(self, asal, tujuan):
        g, hasil = self.adj(), []

        def dfs(u, rute, d):
            if len(hasil) >= 200:
                return
            if u == tujuan:
                hasil.append((d, rute))
                return
            for v, w in g[u].items():
                if v not in rute:
                    dfs(v, rute + [v], d + w)

        dfs(asal, [asal], 0)
        return sorted(hasil)


class Aplikasi(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SkyRoute")
        self.geometry("1180x780")
        self.configure(bg=LANGIT)
        self.graf = Graf()
        self.rute, self.langkah, self.riwayat = [], [], []
        self.zoom, self.ox, self.oy = 0.4, 0, 40
        self.tekan, self.geser, self.posisi_baru, self.anim = None, False, None, None
        self.asal, self.tujuan = tk.StringVar(value="CGK"), tk.StringVar(value="DPS")
        self.klik_ke = self.asal
        self.buat_tampilan()
        self.cari(catat=False)

    # ---------- tampilan ----------
    def buat_tampilan(self):
        tk.Label(self, text="✈  SkyRoute", font=("Segoe UI", 26, "bold"), bg=LANGIT, fg=BIRU).pack()
        tk.Label(self, text="Sistem pemetaan dan pencarian rute penerbangan menggunakan teori graf",
                 bg=LANGIT, fg=TUA).pack()
        atas = tk.Frame(self, bg=LANGIT)
        atas.pack(fill="both", expand=True, padx=10, pady=6)
        self.peta = tk.Canvas(atas, width=750, height=430, bg=LAUT, highlightthickness=3,
                              highlightbackground="#b7d8f5")
        self.peta.pack(side="left", fill="both", expand=True)
        self.peta.bind("<ButtonPress-1>", self.mulai_geser)
        self.peta.bind("<B1-Motion>", self.saat_geser)
        self.peta.bind("<ButtonRelease-1>", self.klik)
        self.peta.bind("<MouseWheel>", lambda e: self.perbesar(1.15 if e.delta > 0 else .87))

        kanan = tk.Frame(atas, bg="white", padx=12, pady=12)
        kanan.pack(side="right", fill="y", padx=(10, 0))
        self.kotak = []
        for teks, var in (("Bandara asal", self.asal), ("Bandara tujuan", self.tujuan)):
            tk.Label(kanan, text=teks, bg="white", fg=TUA).pack(anchor="w")
            c = ttk.Combobox(kanan, textvariable=var, state="readonly", width=28)
            c.pack(pady=(0, 6))
            self.kotak.append(c)
        for teks, aksi in (("Cari rute terpendek", self.cari), ("⇄ Tukar", self.tukar),
                           ("Perbesar +", lambda: self.perbesar(1.2)),
                           ("Perkecil −", lambda: self.perbesar(.83)),
                           ("Atur ulang peta", self.atur_ulang_peta)):
            tk.Button(kanan, text=teks, command=aksi, bg=KUNING if teks.startswith("Cari") else LANGIT,
                      fg=TUA, relief="flat").pack(fill="x", pady=2)
        self.hasil = tk.Label(kanan, bg="white", fg=TUA, justify="left", wraplength=230,
                              font=("Segoe UI", 11, "bold"))
        self.hasil.pack(anchor="w", pady=8)

        tab = ttk.Notebook(self, height=220)
        tab.pack(fill="x", padx=10, pady=(0, 10))
        self.t_bandara = self.tabel(tab, "Bandara", ("Kode", "Nama", "Kota", "Derajat"))
        self.t_jalur = self.tabel(tab, "Jalur", ("Dari", "Ke", "Jarak"))
        self.t_langkah = self.tabel(tab, "Langkah Dijkstra", ("Iterasi", "Simpul", "Jarak", "Diperbarui"))
        self.t_semua = self.tabel(tab, "Semua rute", ("Rute", "Total", "Selisih"))
        self.teori = tk.Text(tab, font=("Consolas", 10))
        tab.add(self.teori, text="Teori graf")
        self.form_kelola(tab)
        self.t_riwayat = self.tabel(tab, "Riwayat", ("Pencarian", "Rute", "Jarak"))

    def tabel(self, tab, judul, kolom):
        t = ttk.Treeview(tab, columns=kolom, show="headings")
        for k in kolom:
            t.heading(k, text=k)
            t.column(k, width=150)
        tab.add(t, text=judul)
        return t

    def form_kelola(self, tab):
        f = tk.Frame(tab, padx=10, pady=10)
        tab.add(f, text="Kelola graf")
        self.isian = {}
        baris = (("Jalur:", ("Dari", "Ke", "Jarak")), ("Bandara baru:", ("Kode", "Nama", "Kota")))
        for r, (judul, nama) in enumerate(baris):
            tk.Label(f, text=judul).grid(row=r, column=0, sticky="w")
            for i, n in enumerate(nama):
                tk.Label(f, text=n).grid(row=r, column=i * 2 + 1, padx=4)
                e = ttk.Entry(f, width=14)
                e.grid(row=r, column=i * 2 + 2, pady=4)
                self.isian[n] = e
        tk.Button(f, text="Simpan jalur", command=self.simpan_jalur).grid(row=0, column=7, padx=4)
        tk.Button(f, text="Hapus jalur", command=self.hapus_jalur).grid(row=0, column=8)
        tk.Button(f, text="Pilih posisi di peta", command=self.tambah_bandara).grid(row=1, column=7, padx=4)
        tk.Button(f, text="Kembalikan data awal", command=self.reset).grid(row=2, column=1, columnspan=3, pady=8)

    # ---------- peta ----------
    def xy(self, bujur, lintang):
        return ((bujur - 94.5) * 40 * self.zoom + self.ox, (7 - lintang) * 40 * self.zoom + self.oy)

    def titik(self, kode):
        return self.xy(*self.graf.bandara[kode][2:])

    def gambar(self):
        p = self.peta
        p.delete("all")
        for y in range(40, 700, 80):
            for x in range(40 + (y % 160) // 2, 1900, 160):
                p.create_line(x, y, x + 10, y - 7, x + 20, y, x + 30, y - 7, smooth=True, fill="white", width=2)
        for pulau in PULAU:
            pts = [c for titik in pulau for c in self.xy(*titik)]
            p.create_polygon(pts, fill=DARAT, outline=TEPI, width=3)
        # gunung dan kompas
        for g in ((101, -.5), (113, 0), (115.5, 2)):
            x, y = self.xy(*g)
            p.create_polygon(x - 16, y + 12, x, y - 16, x + 16, y + 12, fill=TEPI)
            p.create_polygon(x - 6, y - 5, x, y - 16, x + 6, y - 5, fill="white")
        p.create_oval(30, 330, 100, 400, fill="white", outline=BIRU, width=4)
        p.create_polygon(65, 336, 73, 365, 57, 365, fill=ORANYE)
        p.create_polygon(65, 394, 73, 365, 57, 365, fill=BIRU)
        p.create_text(65, 318, text="U", fill=TUA, font=("Segoe UI", 11, "bold"))

        dipakai = [{a, b} for a, b in zip(self.rute, self.rute[1:])]
        for u, v, w in sorted(self.graf.jalur, key=lambda j: {j[0], j[1]} in dipakai):
            (x1, y1), (x2, y2) = self.titik(u), self.titik(v)
            aktif = {u, v} in dipakai
            p.create_line(x1, y1, x2, y2, fill=ORANYE if aktif else BIRU,
                          width=6 if aktif else 2, dash=() if aktif else (8, 6))
            self.label((x1 + x2) / 2, (y1 + y2) / 2, km(w))
        for kode in self.graf.bandara:
            x, y = self.titik(kode)
            warna = KUNING if kode == self.asal.get()[:3] else ORANYE if kode == self.tujuan.get()[:3] else "white"
            p.create_polygon(x, y, x - 10, y - 20, x + 10, y - 20, fill=BIRU)
            p.create_oval(x - 13, y - 38, x + 13, y - 12, fill=warna, outline=BIRU, width=3)
            self.label(x, y + 13, kode)

    def label(self, x, y, teks):
        t = self.peta.create_text(x, y, text=teks, fill=TUA, font=("Segoe UI", 9, "bold"))
        kotak = self.peta.create_rectangle(self.peta.bbox(t), fill="white", outline="white")
        self.peta.tag_raise(t, kotak)

    def terbang(self, i=0, f=0.0):
        self.peta.delete("pesawat")
        if len(self.rute) < 2:
            return
        if i >= len(self.rute) - 1:
            i, f = len(self.rute) - 2, 1.0
        (x1, y1), (x2, y2) = self.titik(self.rute[i]), self.titik(self.rute[i + 1])
        x, y = x1 + (x2 - x1) * f, y1 + (y2 - y1) * f
        self.peta.create_text(x, y, text="✈", font=("Segoe UI Symbol", 26), fill=TUA,
                              angle=-math.degrees(math.atan2(y2 - y1, x2 - x1)), tags="pesawat")
        if i < len(self.rute) - 2 or f < 1:
            lanjut = (i, f + .04) if f < 1 else (i + 1, 0.0)
            self.anim = self.after(35, self.terbang, *lanjut)

    def segarkan_peta(self):
        if self.anim:
            self.after_cancel(self.anim)
            self.anim = None
        self.gambar()

    def perbesar(self, faktor):
        baru = max(.3, min(2.5, self.zoom * faktor))
        r = baru / self.zoom
        cx, cy = self.peta.winfo_width() / 2, self.peta.winfo_height() / 2
        self.ox, self.oy, self.zoom = cx - (cx - self.ox) * r, cy - (cy - self.oy) * r, baru
        self.segarkan_peta()

    def atur_ulang_peta(self):
        self.zoom, self.ox, self.oy = .4, 0, 40
        self.segarkan_peta()

    def mulai_geser(self, e):
        self.tekan, self.geser = (e.x, e.y), False

    def saat_geser(self, e):
        dx, dy = e.x - self.tekan[0], e.y - self.tekan[1]
        if self.geser or abs(dx) + abs(dy) > 5:
            self.geser, self.tekan = True, (e.x, e.y)
            self.ox, self.oy = self.ox + dx, self.oy + dy
            self.segarkan_peta()

    def klik(self, e):
        if self.geser:
            return
        if self.posisi_baru:
            kode, nama, kota = self.posisi_baru
            bujur = (e.x - self.ox) / (40 * self.zoom) + 94.5
            lintang = 7 - (e.y - self.oy) / (40 * self.zoom)
            self.graf.bandara[kode] = [nama, kota, bujur, lintang]
            self.posisi_baru = None
            self.ubah_graf()
            return
        for kode in self.graf.bandara:
            x, y = self.titik(kode)
            if math.hypot(e.x - x, e.y - (y - 18)) < 24:
                self.klik_ke.set(kode)
                if self.klik_ke is self.asal:
                    self.klik_ke, self.rute, self.langkah = self.tujuan, [], []
                    self.hasil["text"] = "Sekarang klik bandara tujuan."
                    self.segarkan_peta()
                else:
                    self.klik_ke = self.asal
                    self.cari()
                return

    # ---------- aksi ----------
    def cari(self, catat=True):
        daftar = [f"{k} - {v[1]}" for k, v in self.graf.bandara.items()]
        for kotak, var in zip(self.kotak, (self.asal, self.tujuan)):
            kotak["values"] = daftar
            var.set(next(d for d in daftar if d.startswith(var.get()[:3])))
        a, t = self.asal.get()[:3], self.tujuan.get()[:3]
        self.rute, self.langkah = [], []
        if a == t:
            self.hasil["text"] = "Asal dan tujuan sama. Pilih tujuan lain."
        else:
            rute, total, self.langkah = self.graf.dijkstra(a, t)
            if rute is None:
                self.hasil["text"] = "Belum ada jalur. Tambahkan di tab Kelola graf."
            else:
                self.rute = rute
                transit = len(rute) - 2
                menit = round(total / 750 * 60) + (len(rute) - 1) * 30 + transit * 45
                self.hasil["text"] = (f"{' → '.join(rute)}\nTotal jarak: {km(total)}\nTransit: {transit} kali\n"
                                      f"Perkiraan: {menit // 60} jam {menit % 60} menit (simulasi)")
                if catat:
                    self.riwayat.insert(0, (f"{a} ke {t}", " → ".join(rute), km(total)))
        self.segarkan_peta()
        self.isi_tabel(a, t)
        self.terbang()

    def isi(self, tabel, baris):
        tabel.delete(*tabel.get_children())
        for b in baris:
            tabel.insert("", "end", values=b)

    def isi_tabel(self, a, t):
        g = self.graf.adj()
        self.isi(self.t_bandara, [(k, v[0], v[1], len(g[k])) for k, v in self.graf.bandara.items()])
        self.isi(self.t_jalur, [(u, v, km(w)) for u, v, w in self.graf.jalur])
        self.isi(self.t_langkah, self.langkah)
        semua = self.graf.semua_rute(a, t) if a != t else []
        self.isi(self.t_semua, [(" → ".join(r), km(d), "terpendek" if d == semua[0][0] else "+" + km(d - semua[0][0]))
                                for d, r in semua])
        self.isi(self.t_riwayat, self.riwayat)
        kode = list(g)
        teks = (f"Bandara = simpul (vertex), jalur = sisi (edge), jarak = bobot (weight).\n"
                f"|V| = {len(kode)}, |E| = {len(self.graf.jalur)}, jumlah derajat = {2 * len(self.graf.jalur)}\n\n"
                "Matriks ketetanggaan berbobot:\n     " + "".join(f"{k:>7}" for k in kode) + "\n")
        for u in kode:
            teks += f"{u:<5}" + "".join(f"{g[u].get(v, 0):>7}" for v in kode) + "\n"
        self.teori.delete("1.0", "end")
        self.teori.insert("1.0", teks)

    def tukar(self):
        a, t = self.asal.get(), self.tujuan.get()
        self.asal.set(t)
        self.tujuan.set(a)
        self.cari()

    def ubah_graf(self):
        self.graf.simpan()
        self.cari(catat=False)

    def pasangan(self):
        u, v = self.isian["Dari"].get().strip().upper(), self.isian["Ke"].get().strip().upper()
        if u in self.graf.bandara and v in self.graf.bandara and u != v:
            return u, v
        messagebox.showwarning("SkyRoute", "Isi dua kode bandara yang berbeda dan terdaftar.")

    def simpan_jalur(self):
        p, w = self.pasangan(), self.isian["Jarak"].get().strip()
        if not p:
            return
        if not w.isdecimal() or int(w) == 0:
            messagebox.showwarning("SkyRoute", "Jarak harus angka bulat lebih dari 0.")
            return
        self.graf.hapus(*p)
        self.graf.jalur.append([*p, int(w)])
        self.ubah_graf()

    def hapus_jalur(self):
        p = self.pasangan()
        if p:
            self.graf.hapus(*p)
            self.ubah_graf()

    def tambah_bandara(self):
        kode, nama, kota = (self.isian[n].get().strip() for n in ("Kode", "Nama", "Kota"))
        kode = kode.upper()
        if len(kode) != 3 or not kode.isalpha() or not nama or not kota or kode in self.graf.bandara:
            messagebox.showwarning("SkyRoute", "Isi kode 3 huruf yang belum dipakai, nama, dan kota.")
            return
        self.posisi_baru = (kode, nama, kota)
        self.hasil["text"] = f"Klik lokasi {kode} di peta."

    def reset(self):
        self.graf.reset()
        self.posisi_baru = None
        self.asal.set("CGK")
        self.tujuan.set("DPS")
        self.ubah_graf()


if __name__ == "__main__":
    Aplikasi().mainloop()
