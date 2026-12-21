"""Dialog formulir serbaguna (tambah/ubah data) dengan tema yang sama."""

import tkinter as tk

from views.komponen import normalisasi_angka
from views.tema import WARNA, font
from views.widget import IsianBulat, KartuBulat, PilihanBulat, TombolBulat

PUTIH = WARNA["kartu"]


class DialogForm(tk.Toplevel):
    """Formulir modal yang dibentuk dari daftar `bidang`.

    Setiap bidang adalah dict:
      kunci, label, jenis ('teks' | 'angka' | 'sandi' | 'pilihan'), placeholder,
      opsi (untuk 'pilihan': daftar (label, nilai)), lebar (1 = setengah baris, 2 = penuh), readonly.
    `saat_simpan(nilai: dict)` dipanggil saat tombol Simpan ditekan. Jika ia melempar
    ValueError / PermissionError / RuntimeError, pesannya tampil di formulir dan dialog tetap terbuka.
    """

    def __init__(self, master, judul: str, subjudul: str, bidang: list, nilai_awal: dict,
                 saat_simpan, teks_simpan: str = "Simpan", catatan: str = "") -> None:
        super().__init__(master)
        self.title(judul)
        self.resizable(False, False)
        self.transient(master)
        self.configure(bg=WARNA["latar"])
        self._bidang = bidang
        self._saat_simpan = saat_simpan
        self.variabel: dict = {}
        self._peta_pilihan: dict = {}

        kartu = KartuBulat(self, latar=WARNA["latar"], radius=22, padding=(32, 28))
        kartu.pack(padx=16, pady=16)
        isi = kartu.isi
        tk.Label(isi, text=judul, bg=PUTIH, fg=WARNA["teks"], font=font(16, True)).pack(anchor="w")
        if subjudul:
            tk.Label(isi, text=subjudul, bg=PUTIH, fg=WARNA["teks_redup"], font=font(10)).pack(anchor="w")

        area = tk.Frame(isi, bg=PUTIH)
        area.pack(fill="x", pady=(16, 0))
        area.columnconfigure(0, weight=1, uniform="kolom")
        area.columnconfigure(1, weight=1, uniform="kolom")
        baris = kolom = 0
        pertama = None
        for f in bidang:
            penuh = f.get("lebar", 1) == 2
            if penuh and kolom == 1:
                baris, kolom = baris + 1, 0
            sel = tk.Frame(area, bg=PUTIH)
            sel.grid(row=baris, column=kolom, columnspan=2 if penuh else 1, sticky="ew",
                     padx=(0, 14) if (not penuh and kolom == 0) else 0)
            tk.Label(sel, text=f["label"], bg=PUTIH, fg=WARNA["teks_redup"], font=font(9, True)).pack(anchor="w")
            widget, fokus = self._buat_isian(sel, f, nilai_awal)
            widget.pack(fill="x", pady=(4, 12))
            if pertama is None and fokus is not None and not f.get("readonly"):
                pertama = fokus
            if penuh or kolom == 1:
                baris, kolom = baris + 1, 0
            else:
                kolom = 1

        if catatan:
            tk.Label(isi, text=catatan, bg=PUTIH, fg=WARNA["teks_redup"], font=font(9), wraplength=440,
                     justify="left", anchor="w").pack(fill="x", pady=(0, 6))
        self.label_error = tk.Label(isi, text="", bg=PUTIH, fg=WARNA["bahaya"], font=font(9),
                                    wraplength=440, justify="left", anchor="nw", height=2)
        self.label_error.pack(fill="x")
        tombol = tk.Frame(isi, bg=PUTIH)
        tombol.pack(fill="x", pady=(4, 0))
        TombolBulat(tombol, teks_simpan, self._simpan, gaya="utama", latar=PUTIH).pack(side="right")
        TombolBulat(tombol, "Batal", self.destroy, gaya="garis", latar=PUTIH).pack(side="right", padx=(0, 10))

        self.bind("<Escape>", lambda _e: self.destroy())
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - self.winfo_width()) // 2
        y = master.winfo_rooty() + max((master.winfo_height() - self.winfo_height()) // 3, 0)
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.grab_set()
        if pertama is not None:
            pertama.focus_set()

    def _buat_isian(self, induk, f: dict, nilai_awal: dict):
        kunci, jenis = f["kunci"], f.get("jenis", "teks")
        nilai = nilai_awal.get(kunci)
        var = tk.StringVar()
        self.variabel[kunci] = var
        if jenis == "pilihan":
            peta = {label: isi for label, isi in f.get("opsi", [])}
            self._peta_pilihan[kunci] = peta
            for label, isi in f.get("opsi", []):
                if isi == nilai:
                    var.set(label)
            pilihan = PilihanBulat(induk, var, list(peta), lebar=20, latar=PUTIH, pad_y=8)
            return pilihan, pilihan.combo
        var.set("" if nilai is None else str(nilai))
        isian = IsianBulat(induk, var, placeholder=f.get("placeholder", ""), sembunyi=jenis == "sandi",
                           lebar=20, latar=PUTIH, pad_y=9, readonly=f.get("readonly", False))
        isian.entry.bind("<Return>", lambda _e: self._simpan())
        return isian, isian.entry

    def _kumpulkan(self) -> dict:
        hasil = {}
        for f in self._bidang:
            kunci, jenis = f["kunci"], f.get("jenis", "teks")
            teks = self.variabel[kunci].get()
            if jenis == "pilihan":
                hasil[kunci] = self._peta_pilihan[kunci].get(teks)     # None jika belum dipilih
            elif jenis == "angka":
                hasil[kunci] = normalisasi_angka(teks)
            else:
                hasil[kunci] = teks
        return hasil

    def _simpan(self) -> None:
        try:
            self._saat_simpan(self._kumpulkan())
        except (ValueError, PermissionError, RuntimeError) as err:
            self.label_error.configure(text=str(err))
            return
        self.destroy()
