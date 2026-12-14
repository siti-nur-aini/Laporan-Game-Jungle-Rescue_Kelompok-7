import pygame
import sys
import os
import random

FOLDER_SCRIPT = os.path.dirname(os.path.abspath(__file__))
os.chdir(FOLDER_SCRIPT)

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
FONT_KECIL = pygame.font.SysFont("arial", 20, bold=True)
FONT_SEDANG = pygame.font.SysFont("arial", 26, bold=True)

pygame.mixer.init()

LEBAR, TINGGI = 960, 540
LAYAR = pygame.display.set_mode((LEBAR, TINGGI), pygame.SCALED | pygame.FULLSCREEN)
pygame.display.set_caption("Jungle Rescue")
FPS = 60

PUTIH = (255, 255, 255)
KREM = (255, 248, 225)
HITAM = (25, 25, 25)
HIJAU = (46, 139, 87)
COKLAT = (139, 69, 19)
COKLAT_MUDA = (181, 101, 29)
COKLAT_TUA = (68, 34, 12)
MERAH = (215, 55, 65)
EMAS = (255, 210, 45)
BIRU = (52, 152, 219)
ABU = (100, 100, 100)

def normalisasi_nama(teks):
    return "".join(teks.lower().split())


def cari_file_aset(ekstensi, *daftar_kata_kunci):
    semua_file = [f for f in os.listdir(".") if f.lower().endswith(ekstensi)]
    for kata in daftar_kata_kunci:
        kata_bersih = normalisasi_nama(kata)
        for nama_file in semua_file:
            if kata_bersih in normalisasi_nama(nama_file):
                return nama_file
    return None


def muat_gambar(nama_file, ukuran=None, warna_cadangan=HIJAU, flip_x=False, rotasi=0, tajam=False):
    file_ketemu = nama_file if os.path.exists(nama_file) else cari_file_aset(".png", nama_file.replace(".png", ""))
    if file_ketemu and os.path.exists(file_ketemu):
        img = pygame.image.load(file_ketemu).convert_alpha()
        if ukuran:
            img = pygame.transform.scale(img, ukuran) if tajam else pygame.transform.smoothscale(img, ukuran)
        if flip_x:
            img = pygame.transform.flip(img, True, False)
        if rotasi != 0:
            img = pygame.transform.rotate(img, rotasi)
        return img
    else:
        surf = pygame.Surface(ukuran if ukuran else (50, 50), pygame.SRCALPHA)
        surf.fill(warna_cadangan)
        return surf


def muat_tombol_menu(ukuran, *daftar_kata_kunci):
    nama_file = cari_file_aset(".png", *daftar_kata_kunci)
    if not nama_file:
        return None
    img = pygame.image.load(nama_file).convert_alpha()
    area_isi = img.get_bounding_rect()
    if area_isi.width > 0 and area_isi.height > 0:
        img = img.subsurface(area_isi)
    return pygame.transform.smoothscale(img, ukuran)


def gambar_ikon_gembok(permukaan, pusat):
    cx, cy = pusat
    pygame.draw.arc(permukaan, EMAS, (cx - 12, cy - 22, 24, 24), 0, 3.14, 4)
    badan = pygame.Rect(cx - 15, cy - 10, 30, 24)
    pygame.draw.rect(permukaan, EMAS, badan, border_radius=5)
    pygame.draw.rect(permukaan, COKLAT_TUA, badan, 2, border_radius=5)
    pygame.draw.circle(permukaan, COKLAT_TUA, (cx, cy + 1), 3)


def gambar_teks_bungkus(permukaan, teks, font, warna, x_tengah, y_mulai, lebar_maks=740, jarak_baris=26):
    kata_kata = teks.split(" ")
    baris_list = []
    baris_saat_ini = ""

    for kata in kata_kata:
        uji_baris = f"{baris_saat_ini} {kata}".strip()
        if font.size(uji_baris)[0] <= lebar_maks:
            baris_saat_ini = uji_baris
        else:
            baris_list.append(baris_saat_ini)
            baris_saat_ini = kata
    if baris_saat_ini:
        baris_list.append(baris_saat_ini)

    for idx, baris in enumerate(baris_list):
        surf = font.render(baris, True, warna)
        rect = surf.get_rect(center=(x_tengah, y_mulai + idx * jarak_baris))
        permukaan.blit(surf, rect)


class PengelolaAudio:
    def __init__(self):
        self.sfx_klik = self.muat_suara(".ogg", "klik", "button") or self.muat_suara(".wav", "klik")
        self.sfx_lompat = self.muat_suara(".wav", "lompat")
        self.sfx_jalan = self.muat_suara(".wav", "jalan")
        self.sfx_koin = self.muat_suara(".wav", "koin", "dapet")
        self.sfx_kalah = self.muat_suara(".wav", "kalah")

        if self.sfx_jalan:
            self.sfx_jalan.set_volume(0.35)
        if self.sfx_klik:
            self.sfx_klik.set_volume(0.7)
        self.timer_jalan = 0

    def muat_suara(self, ekstensi, *kata_kunci):
        nama_file = cari_file_aset(ekstensi, *kata_kunci)
        if nama_file and os.path.exists(nama_file):
            try:
                return pygame.mixer.Sound(nama_file)
            except pygame.error:
                return None
        return None

    def mainkan_klik(self):
        if self.sfx_klik:
            self.sfx_klik.play()

    def mainkan_lompat(self):
        if self.sfx_lompat:
            self.sfx_lompat.play()

    def mainkan_koin(self):
        if self.sfx_koin:
            self.sfx_koin.play()

    def mainkan_kalah(self):
        if self.sfx_kalah:
            self.sfx_kalah.play()

    def mainkan_langkah(self):
        if self.sfx_jalan:
            self.timer_jalan += 1
            if self.timer_jalan >= 16:
                self.timer_jalan = 0
                self.sfx_jalan.play()


class Tombol:
    def __init__(self, x, y, lebar, tinggi, teks="", warna=COKLAT, gambar=None):
        self.rect = pygame.Rect(x, y, lebar, tinggi)
        self.teks = teks
        self.warna = warna
        self.gambar_aset = gambar
        self.terkunci = False

    def gambar(self, permukaan):
        if self.gambar_aset:
            permukaan.blit(self.gambar_aset, self.rect)
        else:
            pygame.draw.rect(permukaan, COKLAT_TUA, self.rect.move(0, 3), border_radius=14)
            pygame.draw.rect(permukaan, self.warna, self.rect, border_radius=14)
            pygame.draw.rect(permukaan, KREM, self.rect, 2, border_radius=14)

        if self.teks:
            teks_surf = FONT_SEDANG.render(self.teks, True, PUTIH)
            teks_rect = teks_surf.get_rect(center=self.rect.center)
            permukaan.blit(teks_surf, teks_rect)

        if self.terkunci:
            lapisan_gelap = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            lapisan_gelap.fill((0, 0, 0, 150))
            permukaan.blit(lapisan_gelap, self.rect.topleft)
            gambar_ikon_gembok(permukaan, self.rect.center)

    def diklik(self, pos_mouse):
        if self.terkunci:
            return False
        return self.rect.collidepoint(pos_mouse)


class Karakter(pygame.sprite.Sprite):
    def __init__(self, x, y, gender="laki", audio=None):
        super().__init__()
        self.gender = gender
        self.audio = audio
        self.muat_animasi()

        self.arah_kanan = True
        self.indeks_animasi = 0
        self.timer_animasi = 0
        self.status = "idle"

        self.image = self.anim_idle[0]
        self.rect = self.image.get_rect(topleft=(x, y))

        self.vel_y = 0
        self.kecepatan = 5
        self.di_tanah = False
        self.maks_nyawa = 5
        self.nyawa = 5
        self.skor = 0
        self.mati = False

    def muat_animasi(self):
        ukuran_kar = (56, 70)
        if self.gender == "laki":
            self.anim_idle = [muat_gambar("idle laki.png", ukuran_kar, BIRU)]
            self.anim_run = [muat_gambar(f"rl {i}.png", ukuran_kar, BIRU) for i in range(1, 11)]
            self.anim_jump = [muat_gambar(f"jump laki {i}.png", ukuran_kar, BIRU) for i in range(1, 7)]
            self.anim_dead = [muat_gambar(f"dead laki {i}.png", ukuran_kar, MERAH) for i in range(1, 11)]
        else:
            self.anim_idle = [muat_gambar("idle perempuan.png", ukuran_kar, MERAH)]
            self.anim_run = [muat_gambar(f"rp {i}.png", ukuran_kar, MERAH) for i in range(1, 7)]
            self.anim_jump = [muat_gambar(f"jump perempuan {i}.png", ukuran_kar, MERAH) for i in range(1, 8)]
            self.anim_dead = [muat_gambar(f"dead perempuan {i}.png", ukuran_kar, MERAH) for i in range(1, 11)]

    def gerak(self, kiri, kanan, lompat, lebar_dunia):
        if self.mati:
            self.status = "dead"
            self.update_frame()
            return

        dx = 0
        if kiri:
            dx = -self.kecepatan
            self.arah_kanan = False
        if kanan:
            dx = self.kecepatan
            self.arah_kanan = True
        if lompat and self.di_tanah:
            self.vel_y = -15
            self.di_tanah = False
            if self.audio:
                self.audio.mainkan_lompat()

        self.vel_y += 0.8
        if self.vel_y > 12:
            self.vel_y = 12

        self.rect.x += dx
        self.rect.y += self.vel_y

        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > lebar_dunia:
            self.rect.right = lebar_dunia

        if not self.di_tanah:
            self.status = "jump"
        elif dx != 0:
            self.status = "run"
            if self.audio:
                self.audio.mainkan_langkah()
        else:
            self.status = "idle"

        self.update_frame()

    def update_frame(self):
        self.timer_animasi += 1
        if self.timer_animasi >= 5:
            self.timer_animasi = 0
            self.indeks_animasi += 1

        daftar_frame = {
            "idle": self.anim_idle,
            "run": self.anim_run,
            "jump": self.anim_jump,
            "dead": self.anim_dead
        }[self.status]

        if self.status == "dead" and self.indeks_animasi >= len(daftar_frame):
            self.indeks_animasi = len(daftar_frame) - 1
        else:
            self.indeks_animasi %= len(daftar_frame)

        frame = daftar_frame[self.indeks_animasi]
        if not self.arah_kanan:
            frame = pygame.transform.flip(frame, True, False)
        self.image = frame

    def cek_pijakan(self, daftar_pijakan):
        self.di_tanah = False
        for pijakan in daftar_pijakan:
            if self.rect.colliderect(pijakan.rect):
                if self.vel_y > 0 and self.rect.bottom <= pijakan.rect.bottom:
                    self.rect.bottom = pijakan.rect.top
                    self.vel_y = 0
                    self.di_tanah = True
                    if pijakan.gerak_x != 0:
                        self.rect.x += pijakan.gerak_x


class Pijakan(pygame.sprite.Sprite):
    def __init__(self, x, y, lebar, tinggi, file_img="2.png", berbahaya=False, gerak_x=0, batas_gerak=0):
        super().__init__()
        self.berbahaya = berbahaya
        self.image = muat_gambar(file_img, (lebar, tinggi), HIJAU if not berbahaya else BIRU)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.x_awal = x
        self.gerak_x = gerak_x
        self.batas_gerak = batas_gerak

    def update(self):
        if self.gerak_x != 0:
            self.rect.x += self.gerak_x
            if abs(self.rect.x - self.x_awal) >= self.batas_gerak:
                self.gerak_x *= -1


class Dekorasi(pygame.sprite.Sprite):
    def __init__(self, x, y_bawah, lebar, tinggi, file_img):
        super().__init__()
        self.image = muat_gambar(file_img, (lebar, tinggi), HIJAU)
        self.rect = self.image.get_rect(bottomleft=(x, y_bawah))


class Koin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = muat_gambar("koin.png", (30, 30), EMAS)
        self.rect = self.image.get_rect(center=(x, y))


class Jamur(pygame.sprite.Sprite):
    def __init__(self, x, y_bawah, batas_kiri, batas_kanan, tipe=1, kecepatan=2):
        super().__init__()
        nama_file = "Mushroom_1.png" if tipe == 1 else "Mushroom_2.png"
        self.img_asli = muat_gambar(nama_file, (42, 42), MERAH)
        self.img_penyet = pygame.transform.scale(self.img_asli, (50, 14))

        self.image = self.img_asli
        self.rect = self.image.get_rect(bottomleft=(x, y_bawah))
        self.batas_kiri = batas_kiri
        self.batas_kanan = batas_kanan
        self.arah = kecepatan

        self.penyet = False
        self.timer_penyet = 0
        self.vel_y = 0

    def update(self):
        if not self.penyet:
            self.rect.x += self.arah
            if self.rect.left <= self.batas_kiri or self.rect.right >= self.batas_kanan:
                self.arah *= -1
        else:
            self.timer_penyet += 1
            if self.timer_penyet > 12:
                self.vel_y += 1.2
                self.rect.y += self.vel_y
            if self.rect.top > TINGGI:
                self.kill()

    def injak(self):
        if not self.penyet:
            self.penyet = True
            bawah = self.rect.bottom
            self.image = self.img_penyet
            self.rect = self.image.get_rect(bottom=bawah, x=self.rect.x)


class Raksasa(pygame.sprite.Sprite):
    def __init__(self, x, y_bawah):
        super().__init__()
        self.image = muat_gambar("raksasa.png", (110, 130), ABU)
        self.rect = self.image.get_rect(bottomleft=(x, y_bawah))
        self.sudah_ditanya = False


class GameJungleRescue:
    def __init__(self):
        self.clock = pygame.time.Clock()
        self.audio = PengelolaAudio()
        self.state = "COVER"
        self.level = 1
        self.level_terbuka = 1
        self.gender_pilihan = "laki"
        self.menang = False

        self.kamera_x = 0
        self.lebar_dunia = 1900
        self.titik_aman = (45, 300)

        self.bg_cover = muat_gambar("cover.png")
        self.bg_arena = muat_gambar("BG.png", (LEBAR, TINGGI), (180, 230, 255))
        self.papan_skor = muat_gambar("pencatatan skor.png", (440, 340), COKLAT, tajam=True)
        self.ikon_hati = muat_gambar("hati.png", (26, 26), MERAH)
        self.ikon_koin = muat_gambar("koin.png", (26, 26), EMAS)
        self.ikon_bintang = muat_gambar("star (2).png", (40, 40), EMAS)

        img_panah_kanan = muat_gambar("panah (2).png", (58, 58), ABU)
        img_panah_kiri = muat_gambar("panah (2).png", (58, 58), ABU, flip_x=True)
        img_panah_atas = muat_gambar("panah (2).png", (58, 58), ABU, rotasi=90)

        self.btn_kiri = Tombol(25, TINGGI - 74, 58, 58, gambar=img_panah_kiri)
        self.btn_kanan = Tombol(94, TINGGI - 74, 58, 58, gambar=img_panah_kanan)
        self.btn_atas = Tombol(LEBAR - 84, TINGGI - 74, 58, 58, gambar=img_panah_atas)

        self.siapkan_tombol_ui()

    def siapkan_tombol_ui(self):
        img_lvl = muat_tombol_menu((240, 70), "opsilevel", "level")
        img_kar = muat_tombol_menu((240, 70), "opsicaracter", "opsikarakter", "opsipaneh", "caracter", "karakter")
        img_quit = muat_tombol_menu((240, 70), "opsiquit", "quit")

        self.btn_pilih_level = Tombol(
            LEBAR // 2 - 120, 145, 240, 70,
            teks="" if img_lvl else "LEVEL", gambar=img_lvl
        )
        self.btn_karakter = Tombol(
            LEBAR // 2 - 120, 235, 240, 70,
            teks="" if img_kar else "CARACTER", gambar=img_kar
        )
        self.btn_quit = Tombol(
            LEBAR // 2 - 120, 325, 240, 70,
            teks="" if img_quit else "QUIT", gambar=img_quit
        )

        self.tombol_level = []
        for i in range(5):
            img_lvl_num = muat_gambar(f"level {i+1}.png", (100, 100), COKLAT)
            x = 165 + i * 132
            btn = Tombol(x, 220, 100, 100, teks="", gambar=img_lvl_num)
            self.tombol_level.append(btn)

        self.btn_laki = Tombol(LEBAR // 2 - 220, 305, 190, 52, "Laki-Laki", BIRU)
        self.btn_perempuan = Tombol(LEBAR // 2 + 30, 305, 190, 52, "Perempuan", MERAH)

        img_replay = muat_gambar("replay.png", (54, 54), MERAH)
        img_home = muat_gambar("home.png", (54, 54), BIRU)
        self.btn_ulang = Tombol(LEBAR // 2 - 140, 345, 54, 54, gambar=img_replay)
        self.btn_home = Tombol(LEBAR // 2 + 86, 345, 54, 54, gambar=img_home)

    def selesaikan_permainan(self, menang):
        self.menang = menang
        if menang:
            if self.level >= self.level_terbuka and self.level < 5:
                self.level_terbuka = self.level + 1
        else:
            self.pemain.mati = True
            self.audio.mainkan_kalah()
        self.state = "SELESAI"

    def buat_arena_level(self, level):
        self.pemain = Karakter(45, 300, self.gender_pilihan, self.audio)
        self.kamera_x = 0
        self.titik_aman = (45, 300)

        self.grup_pijakan = pygame.sprite.Group()
        self.grup_dekor = pygame.sprite.Group()
        self.grup_jamur = pygame.sprite.Group()
        self.grup_koin = pygame.sprite.Group()

        if level == 1:
            self.lebar_dunia = 1900
            self.grup_pijakan.add(Pijakan(0, 450, 480, 90, "2.png"))
            self.grup_pijakan.add(Pijakan(480, 474, 140, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(620, 450, 520, 90, "3.png"))
            self.grup_pijakan.add(Pijakan(1140, 474, 150, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(1290, 450, 610, 90, "2.png"))

            self.grup_pijakan.add(Pijakan(340, 340, 150, 28, "14.png"))
            self.grup_pijakan.add(Pijakan(820, 330, 160, 28, "15.png"))
            self.grup_pijakan.add(Pijakan(1135, 345, 140, 28, "14.png"))

            self.grup_dekor.add(Dekorasi(20, 450, 42, 42, "Sign_2.png"))
            self.grup_dekor.add(Dekorasi(130, 450, 95, 120, "Tree_2.png"))
            self.grup_dekor.add(Dekorasi(680, 450, 50, 50, "Crate.png"))
            self.grup_dekor.add(Dekorasi(1340, 450, 95, 125, "Tree_3.png"))

            for kx in [370, 430, 860, 920, 1180, 1230]:
                self.grup_koin.add(Koin(kx, 290))

            self.grup_jamur.add(Jamur(240, 450, 140, 460, tipe=1, kecepatan=2))
            self.grup_jamur.add(Jamur(720, 450, 630, 1120, tipe=2, kecepatan=2))
            self.grup_jamur.add(Jamur(960, 450, 630, 1120, tipe=1, kecepatan=-2))
            self.grup_jamur.add(Jamur(1420, 450, 1310, 1720, tipe=2, kecepatan=2))
            self.grup_jamur.add(Jamur(1600, 450, 1310, 1720, tipe=1, kecepatan=-2))

            self.raksasa = Raksasa(1760, 450)

        elif level == 2:
            self.lebar_dunia = 2400
            self.grup_pijakan.add(Pijakan(0, 450, 420, 90, "1.png"))
            self.grup_pijakan.add(Pijakan(420, 474, 240, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(660, 450, 480, 90, "2.png"))
            self.grup_pijakan.add(Pijakan(1140, 474, 280, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(1420, 450, 440, 90, "3.png"))
            self.grup_pijakan.add(Pijakan(1860, 474, 160, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(2020, 450, 380, 90, "2.png"))

            self.grup_pijakan.add(Pijakan(470, 355, 130, 28, "14.png"))
            self.grup_pijakan.add(Pijakan(850, 330, 150, 28, "15.png"))
            self.grup_pijakan.add(Pijakan(1200, 345, 135, 28, "14.png", gerak_x=2, batas_gerak=45))
            self.grup_pijakan.add(Pijakan(1600, 320, 140, 28, "13.png"))

            self.grup_dekor.add(Dekorasi(110, 450, 95, 120, "Tree_3.png"))
            self.grup_dekor.add(Dekorasi(700, 450, 60, 40, "Stone.png"))
            self.grup_dekor.add(Dekorasi(1460, 450, 65, 42, "Bush (2).png"))

            for kx, ky in [(510, 310), (900, 280), (1260, 290), (1650, 270), (1920, 350)]:
                self.grup_koin.add(Koin(kx, ky))

            self.grup_jamur.add(Jamur(210, 450, 120, 410, tipe=1, kecepatan=2))
            self.grup_jamur.add(Jamur(740, 450, 670, 1130, tipe=2, kecepatan=3))
            self.grup_jamur.add(Jamur(980, 450, 670, 1130, tipe=1, kecepatan=-2))
            self.grup_jamur.add(Jamur(860, 330, 850, 1000, tipe=2, kecepatan=2))
            self.grup_jamur.add(Jamur(1500, 450, 1430, 1850, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(1720, 450, 1430, 1850, tipe=2, kecepatan=-3))
            self.grup_jamur.add(Jamur(2060, 450, 2030, 2230, tipe=1, kecepatan=2))

            self.raksasa = Raksasa(2260, 450)

        elif level == 3:
            self.lebar_dunia = 2900
            self.grup_pijakan.add(Pijakan(0, 450, 360, 90, "7.png"))
            self.grup_pijakan.add(Pijakan(360, 474, 460, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(820, 395, 420, 145, "8.png"))
            self.grup_pijakan.add(Pijakan(1240, 474, 520, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(1760, 450, 440, 90, "11.png"))
            self.grup_pijakan.add(Pijakan(2200, 474, 320, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(2520, 450, 380, 90, "2.png"))

            self.grup_pijakan.add(Pijakan(390, 365, 125, 26, "14.png"))
            self.grup_pijakan.add(Pijakan(580, 305, 130, 26, "15.png", gerak_x=2, batas_gerak=40))
            self.grup_pijakan.add(Pijakan(1280, 330, 125, 26, "13.png"))
            self.grup_pijakan.add(Pijakan(1480, 265, 130, 26, "14.png", gerak_x=-2, batas_gerak=45))
            self.grup_pijakan.add(Pijakan(2270, 355, 135, 26, "14.png"))

            self.grup_dekor.add(Dekorasi(90, 450, 55, 42, "Tree_1.png"))
            self.grup_dekor.add(Dekorasi(850, 395, 46, 46, "Crate.png"))
            self.grup_dekor.add(Dekorasi(1800, 450, 95, 120, "Tree_2.png"))

            for kx, ky in [(440, 320), (640, 255), (1020, 340), (1330, 285), (1540, 215), (2330, 305)]:
                self.grup_koin.add(Koin(kx, ky))

            self.grup_jamur.add(Jamur(180, 450, 100, 350, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(880, 395, 830, 1230, tipe=2, kecepatan=3))
            self.grup_jamur.add(Jamur(1080, 395, 830, 1230, tipe=1, kecepatan=-3))
            self.grup_jamur.add(Jamur(1285, 330, 1280, 1405, tipe=2, kecepatan=2))
            self.grup_jamur.add(Jamur(1840, 450, 1770, 2190, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(2040, 450, 1770, 2190, tipe=2, kecepatan=-3))
            self.grup_jamur.add(Jamur(2275, 355, 2270, 2405, tipe=1, kecepatan=2))
            self.grup_jamur.add(Jamur(2550, 450, 2530, 2730, tipe=2, kecepatan=3))
            self.grup_jamur.add(Jamur(2660, 450, 2530, 2730, tipe=1, kecepatan=-2))

            self.raksasa = Raksasa(2760, 450)

        elif level == 4:
            self.lebar_dunia = 3350
            self.grup_pijakan.add(Pijakan(0, 450, 320, 90, "1.png"))
            self.grup_pijakan.add(Pijakan(320, 474, 720, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(1040, 430, 460, 110, "3.png"))
            self.grup_pijakan.add(Pijakan(1500, 474, 780, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(2280, 450, 420, 90, "2.png"))
            self.grup_pijakan.add(Pijakan(2700, 474, 290, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(2990, 450, 360, 90, "2.png"))

            self.grup_pijakan.add(Pijakan(350, 365, 115, 26, "14.png"))
            self.grup_pijakan.add(Pijakan(535, 295, 120, 26, "14.png", gerak_x=2, batas_gerak=45))
            self.grup_pijakan.add(Pijakan(760, 345, 125, 26, "15.png"))
            self.grup_pijakan.add(Pijakan(1540, 355, 115, 26, "13.png"))
            self.grup_pijakan.add(Pijakan(1735, 275, 120, 26, "14.png", gerak_x=3, batas_gerak=40))
            self.grup_pijakan.add(Pijakan(1960, 330, 125, 26, "15.png"))
            self.grup_pijakan.add(Pijakan(2760, 350, 125, 26, "14.png", gerak_x=-2, batas_gerak=35))

            self.grup_dekor.add(Dekorasi(80, 450, 95, 125, "Tree_3.png"))
            self.grup_dekor.add(Dekorasi(1080, 430, 60, 40, "Stone.png"))
            self.grup_dekor.add(Dekorasi(2320, 450, 65, 42, "Bush (4).png"))

            for kx, ky in [(400, 315), (590, 245), (815, 295), (1250, 375), (1590, 305), (1790, 225), (2015, 280), (2815, 300)]:
                self.grup_koin.add(Koin(kx, ky))

            self.grup_jamur.add(Jamur(160, 450, 90, 310, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(765, 345, 760, 885, tipe=2, kecepatan=2))
            self.grup_jamur.add(Jamur(1100, 430, 1050, 1490, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(1280, 430, 1050, 1490, tipe=2, kecepatan=-3))
            self.grup_jamur.add(Jamur(1410, 430, 1050, 1490, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(1965, 330, 1960, 2085, tipe=2, kecepatan=2))
            self.grup_jamur.add(Jamur(2340, 450, 2290, 2690, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(2540, 450, 2290, 2690, tipe=2, kecepatan=-3))
            self.grup_jamur.add(Jamur(3010, 450, 3000, 3190, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(3120, 450, 3000, 3190, tipe=2, kecepatan=-3))
            self.grup_jamur.add(Jamur(240, 450, 90, 310, tipe=2, kecepatan=-2))

            self.raksasa = Raksasa(3210, 450)

        else:
            self.lebar_dunia = 3800
            self.grup_pijakan.add(Pijakan(0, 450, 290, 90, "2.png"))
            self.grup_pijakan.add(Pijakan(290, 474, 820, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(1110, 410, 440, 130, "8.png"))
            self.grup_pijakan.add(Pijakan(1550, 474, 880, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(2430, 450, 420, 90, "11.png"))
            self.grup_pijakan.add(Pijakan(2850, 474, 560, 66, "17.png", berbahaya=True))
            self.grup_pijakan.add(Pijakan(3410, 450, 390, 90, "2.png"))

            self.grup_pijakan.add(Pijakan(320, 370, 105, 25, "14.png"))
            self.grup_pijakan.add(Pijakan(490, 295, 110, 25, "14.png", gerak_x=3, batas_gerak=45))
            self.grup_pijakan.add(Pijakan(695, 225, 115, 25, "15.png"))
            self.grup_pijakan.add(Pijakan(885, 305, 115, 25, "14.png", gerak_x=-3, batas_gerak=45))

            self.grup_pijakan.add(Pijakan(1585, 345, 110, 25, "13.png"))
            self.grup_pijakan.add(Pijakan(1775, 265, 110, 25, "14.png", gerak_x=3, batas_gerak=45))
            self.grup_pijakan.add(Pijakan(1985, 205, 115, 25, "15.png"))
            self.grup_pijakan.add(Pijakan(2195, 295, 115, 25, "14.png", gerak_x=-3, batas_gerak=40))

            self.grup_pijakan.add(Pijakan(2900, 365, 110, 25, "14.png", gerak_x=3, batas_gerak=40))
            self.grup_pijakan.add(Pijakan(3140, 315, 115, 25, "15.png", gerak_x=-3, batas_gerak=40))

            self.grup_dekor.add(Dekorasi(75, 450, 95, 120, "Tree_2.png"))
            self.grup_dekor.add(Dekorasi(1140, 410, 48, 48, "Crate.png"))
            self.grup_dekor.add(Dekorasi(2470, 450, 95, 125, "Tree_3.png"))
            self.grup_dekor.add(Dekorasi(3430, 450, 42, 42, "Sign_1.png"))

            for kx, ky in [(370, 320), (545, 245), (750, 175), (940, 255), (1640, 295), (2040, 155), (2955, 315), (3195, 265)]:
                self.grup_koin.add(Koin(kx, ky))

            self.grup_jamur.add(Jamur(140, 450, 80, 280, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(220, 450, 80, 280, tipe=2, kecepatan=-3))
            self.grup_jamur.add(Jamur(700, 225, 695, 810, tipe=1, kecepatan=2))
            self.grup_jamur.add(Jamur(1160, 410, 1120, 1540, tipe=2, kecepatan=4))
            self.grup_jamur.add(Jamur(1320, 410, 1120, 1540, tipe=1, kecepatan=-3))
            self.grup_jamur.add(Jamur(1450, 410, 1120, 1540, tipe=2, kecepatan=3))
            self.grup_jamur.add(Jamur(1990, 205, 1985, 2100, tipe=1, kecepatan=2))
            self.grup_jamur.add(Jamur(2480, 450, 2440, 2840, tipe=2, kecepatan=4))
            self.grup_jamur.add(Jamur(2640, 450, 2440, 2840, tipe=1, kecepatan=-3))
            self.grup_jamur.add(Jamur(2760, 450, 2440, 2840, tipe=2, kecepatan=3))
            self.grup_jamur.add(Jamur(3440, 450, 3420, 3630, tipe=1, kecepatan=3))
            self.grup_jamur.add(Jamur(3540, 450, 3420, 3630, tipe=2, kecepatan=-3))
            self.grup_jamur.add(Jamur(1220, 410, 1120, 1540, tipe=1, kecepatan=2))
            self.grup_jamur.add(Jamur(2550, 450, 2440, 2840, tipe=2, kecepatan=2))

            self.raksasa = Raksasa(3660, 450)

    def siapkan_soal_hots(self):
        bank_soal = [
            {
                "cerita": (
                    "Raksasa lagi pusing menghitung pasukannya: 'Tadi pagi ada 15 jamur di depan goa. "
                    "Lalu 6 jamur pergi beli es cendol, 4 jamur balik lagi bawa teman kembarnya (jadi datang 2 orang), "
                    "dan 3 jamur malah ketiduran di balik batu.' Berapa jamur yang masih melek di depan goa?"
                ),
                "opsi": ["8 jamur", "11 jamur", "10 jamur"],
                "benar": 0
            },
            {
                "cerita": (
                    "Tupai dan Monyet lomba panen pisang. Tupai punya 12 pisang. Monyet bilang, "
                    "'Pisangku setengah dari pisangmu, ditambah 5 biji, tapi tadi 2 biji sudah kumakan kulitnya eh isinya.' "
                    "Kalau pisang mereka digabung sekarang, ada berapa total pisangnya?"
                ),
                "opsi": ["21 pisang", "23 pisang", "19 pisang"],
                "benar": 0
            },
            {
                "cerita": (
                    "Raksasa membeli 1 paket sandal raksasa seharga 45 koin dan 2 topi daun yang harganya sama. "
                    "Ia membayar dengan 100 koin dan mendapat kembalian 15 koin. "
                    "Berapa harga SATU buah topi daun itu?"
                ),
                "opsi": ["40 koin", "20 koin", "25 koin"],
                "benar": 1
            },
            {
                "cerita": (
                    "Di sungai hutan ada 4 perahu daun. Tiap perahu maksimal diisi 3 kodok. "
                    "Sekarang semua perahu penuh, tapi di perahu terakhir ada 1 penumpang gelap berupa kecebong "
                    "yang ikut nyempil tanpa dihitung sebagai kodok. Berapa total penghuni di semua perahu?"
                ),
                "opsi": ["12 penghuni", "13 penghuni", "11 penghuni"],
                "benar": 1
            },
            {
                "cerita": (
                    "Raksasa mau membuat ramuan awet muda: butuh 3 tetes embun tiap 2 menit. "
                    "Ia mulai meneteskan embun tepat pukul 08.00 dan berhenti pukul 08.10. "
                    "Sayangnya di menit terakhir botolnya tumpah 4 tetes. Berapa tetes embun yang tersisa?"
                ),
                "opsi": ["11 tetes", "15 tetes", "26 tetes"],
                "benar": 0
            }
        ]
        self.soal_aktif = bank_soal[(self.level - 1) % len(bank_soal)]
        self.tombol_jawaban = []
        for idx, teks_opsi in enumerate(self.soal_aktif["opsi"]):
            btn = Tombol(LEBAR // 2 - 175, 255 + idx * 60, 350, 48, teks_opsi, COKLAT_MUDA)
            self.tombol_jawaban.append(btn)

    def gambar_latar_scrolling(self):
        offset_bg = int(self.kamera_x * 0.4) % LEBAR
        LAYAR.blit(self.bg_arena, (-offset_bg, 0))
        LAYAR.blit(self.bg_arena, (LEBAR - offset_bg, 0))

    def jalankan(self):
        while True:
            self.clock.tick(FPS)
            pos_mouse = pygame.mouse.get_pos()
            klik_mouse = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    klik_mouse = True

            if self.state == "COVER":
                LAYAR.fill((118, 175, 215))
                lebar_asli, tinggi_asli = self.bg_cover.get_size()
                skala = min(LEBAR / lebar_asli, TINGGI / tinggi_asli)
                ukuran_baru = (int(lebar_asli * skala), int(tinggi_asli * skala))
                cover_tajam = pygame.transform.smoothscale(self.bg_cover, ukuran_baru)
                LAYAR.blit(cover_tajam, cover_tajam.get_rect(center=(LEBAR // 2, TINGGI // 2)))

                if klik_mouse:
                    self.audio.mainkan_klik()
                    self.state = "MENU"

            elif self.state == "MENU":
                LAYAR.blit(self.bg_arena, (0, 0))

                self.btn_pilih_level.gambar(LAYAR)
                self.btn_karakter.gambar(LAYAR)
                self.btn_quit.gambar(LAYAR)

                if klik_mouse:
                    if self.btn_pilih_level.diklik(pos_mouse):
                        self.audio.mainkan_klik()
                        self.state = "PILIH_LEVEL"
                    elif self.btn_karakter.diklik(pos_mouse):
                        self.audio.mainkan_klik()
                        self.state = "PILIH_KARAKTER"
                    elif self.btn_quit.diklik(pos_mouse):
                        self.audio.mainkan_klik()
                        pygame.quit()
                        sys.exit()

            elif self.state == "PILIH_LEVEL":
                LAYAR.blit(self.bg_arena, (0, 0))

                for idx, btn_lvl in enumerate(self.tombol_level):
                    nomor_level = idx + 1
                    btn_lvl.terkunci = nomor_level > self.level_terbuka
                    btn_lvl.gambar(LAYAR)

                    if klik_mouse and btn_lvl.diklik(pos_mouse):
                        self.audio.mainkan_klik()
                        self.level = nomor_level
                        self.buat_arena_level(self.level)
                        self.state = "MAIN"

            elif self.state == "PILIH_KARAKTER":
                LAYAR.blit(self.bg_arena, (0, 0))

                img_laki = muat_gambar("idle laki.png", (105, 135), BIRU)
                img_perempuan = muat_gambar("idle perempuan.png", (105, 135), MERAH)
                LAYAR.blit(img_laki, (LEBAR // 2 - 178, 150))
                LAYAR.blit(img_perempuan, (LEBAR // 2 + 72, 150))

                self.btn_laki.gambar(LAYAR)
                self.btn_perempuan.gambar(LAYAR)

                if klik_mouse:
                    if self.btn_laki.diklik(pos_mouse):
                        self.audio.mainkan_klik()
                        self.gender_pilihan = "laki"
                        self.state = "MENU"
                    elif self.btn_perempuan.diklik(pos_mouse):
                        self.audio.mainkan_klik()
                        self.gender_pilihan = "perempuan"
                        self.state = "MENU"

            elif self.state == "MAIN":
                keys = pygame.key.get_pressed()
                mouse_tekan = pygame.mouse.get_pressed()[0]

                kiri = keys[pygame.K_LEFT] or (mouse_tekan and self.btn_kiri.diklik(pos_mouse))
                kanan = keys[pygame.K_RIGHT] or (mouse_tekan and self.btn_kanan.diklik(pos_mouse))
                lompat = keys[pygame.K_UP] or keys[pygame.K_SPACE] or (mouse_tekan and self.btn_atas.diklik(pos_mouse))

                self.grup_pijakan.update()
                self.pemain.gerak(kiri, kanan, lompat, self.lebar_dunia)
                self.pemain.cek_pijakan([p for p in self.grup_pijakan if not p.berbahaya])
                self.grup_jamur.update()

                if self.pemain.di_tanah:
                    self.titik_aman = (max(30, self.pemain.rect.x - 40), self.pemain.rect.y - 10)

                target_kamera = self.pemain.rect.centerx - LEBAR // 3
                self.kamera_x = max(0, min(target_kamera, self.lebar_dunia - LEBAR))

                self.gambar_latar_scrolling()

                koin_terambil = pygame.sprite.spritecollide(self.pemain, self.grup_koin, True)
                if koin_terambil:
                    self.audio.mainkan_koin()
                    self.pemain.skor += 50 * len(koin_terambil)

                for p in self.grup_pijakan:
                    if p.berbahaya and self.pemain.rect.colliderect(p.rect):
                        self.pemain.nyawa -= 1
                        self.pemain.rect.topleft = self.titik_aman
                        self.pemain.vel_y = 0
                        if self.pemain.nyawa <= 0:
                            self.selesaikan_permainan(menang=False)
                          


                for jamur in self.grup_jamur:
                    if not jamur.penyet and self.pemain.rect.colliderect(jamur.rect):
                        if self.pemain.vel_y > 0 and self.pemain.rect.bottom <= jamur.rect.centery + 15:
                            jamur.injak()
                            self.audio.mainkan_koin()
                            self.pemain.vel_y = -11
                            self.pemain.skor += 100
                        else:
                            self.pemain.nyawa -= 1
                            self.pemain.rect.x = max(10, self.pemain.rect.x - 65)
                            if self.pemain.nyawa <= 0:
                                self.selesaikan_permainan(menang=False)

                if self.pemain.rect.colliderect(self.raksasa.rect) and not self.raksasa.sudah_ditanya:
                    self.raksasa.sudah_ditanya = True
                    self.audio.mainkan_klik()
                    self.siapkan_soal_hots()
                    self.state = "SOAL_HOTS"

                for dekor in self.grup_dekor:
                    LAYAR.blit(dekor.image, dekor.rect.move(-self.kamera_x, 0))
                for pijakan in self.grup_pijakan:
                    LAYAR.blit(pijakan.image, pijakan.rect.move(-self.kamera_x, 0))
                for koin in self.grup_koin:
                    LAYAR.blit(koin.image, koin.rect.move(-self.kamera_x, 0))
                for jamur in self.grup_jamur:
                    LAYAR.blit(jamur.image, jamur.rect.move(-self.kamera_x, 0))

                LAYAR.blit(self.raksasa.image, self.raksasa.rect.move(-self.kamera_x, 0))
                LAYAR.blit(self.pemain.image, self.pemain.rect.move(-self.kamera_x, 0))

                for i in range(max(0, self.pemain.nyawa)):
                    LAYAR.blit(self.ikon_hati, (18 + i * 30, 18))

                LAYAR.blit(self.ikon_koin, (185, 18))
                persen_jarak = min(100, int((self.pemain.rect.x / max(1, self.raksasa.rect.x)) * 100))
                teks_hud = FONT_SEDANG.render(f"{self.pemain.skor}  |  {self.level}/5 ({persen_jarak}%)", True, HITAM)
                LAYAR.blit(teks_hud, (218, 16))

                self.btn_kiri.gambar(LAYAR)
                self.btn_kanan.gambar(LAYAR)
                self.btn_atas.gambar(LAYAR)

            elif self.state == "SOAL_HOTS":
                self.gambar_latar_scrolling()
                kotak_soal = pygame.Rect(65, 55, LEBAR - 130, 430)
                pygame.draw.rect(LAYAR, COKLAT_TUA, kotak_soal.move(0, 5), border_radius=18)
                pygame.draw.rect(LAYAR, COKLAT, kotak_soal, border_radius=18)
                pygame.draw.rect(LAYAR, EMAS, kotak_soal, 4, border_radius=18)

                gambar_teks_bungkus(
                    LAYAR,
                    self.soal_aktif["cerita"],
                    FONT_KECIL,
                    KREM,
                    LEBAR // 2,
                    115,
                    lebar_maks=760,
                    jarak_baris=26
                )

                for idx, btn in enumerate(self.tombol_jawaban):
                    btn.gambar(LAYAR)
                    if klik_mouse and btn.diklik(pos_mouse):
                        if idx == self.soal_aktif["benar"]:
                            self.audio.mainkan_koin()
                            self.pemain.skor += 300
                            self.selesaikan_permainan(menang=True)
                        else:
                            self.pemain.nyawa -= 1
                            if self.pemain.nyawa > 0:
                                self.audio.mainkan_klik()
                                self.selesaikan_permainan(menang=True)
                            else:
                                self.selesaikan_permainan(menang=False)

            elif self.state == "SELESAI":
                self.gambar_latar_scrolling()

                rect_papan = self.papan_skor.get_rect(center=(LEBAR // 2, TINGGI // 2 - 10))
                LAYAR.blit(self.papan_skor, rect_papan)

                lbl_skor = FONT_SEDANG.render(f"Skor : {self.pemain.skor}", True, PUTIH)
                lbl_hati = FONT_SEDANG.render(f"Hati : {max(0, self.pemain.nyawa)} / 5", True, PUTIH)
                LAYAR.blit(lbl_skor, lbl_skor.get_rect(center=(LEBAR // 2, 238)))
                LAYAR.blit(lbl_hati, lbl_hati.get_rect(center=(LEBAR // 2, 278)))

                self.btn_ulang.gambar(LAYAR)
              
                self.btn_home.gambar(LAYAR)

                if klik_mouse:
                    if self.btn_ulang.diklik(pos_mouse):
                        self.audio.mainkan_klik()
                        self.buat_arena_level(self.level)
                        self.state = "MAIN"
                        self.audio.mainkan_klik()
                        self.level = self.level + 1 if self.level < 5 else 1
                        self.buat_arena_level(self.level)
                        self.state = "MAIN"

                    elif self.btn_home.diklik(pos_mouse):
                        self.audio.mainkan_klik()
                        self.state = "MENU"

            pygame.display.flip()


if __name__ == "__main__":
    game = GameJungleRescue()
    game.jalankan()
