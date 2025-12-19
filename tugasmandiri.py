from abc import ABC, abstractmethod
import logging

# [Perintah 2] Konfigurasi Logging Dasar
# Mengatur konfigurasi logging agar pesan INFO ke atas ditampilkan
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(name)s - %(message)s'
)
# [Perintah 2] Buat logger khusus
LOGGER = logging.getLogger('RegistrationService')

# Implementasi DIP/OCP: Abstraksi dan Kelas Konkrit

# [Perintah 1] Docstring untuk IValidationRule
class IValidationRule(ABC):
    """Abstraksi (Kontrak) untuk semua aturan validasi pendaftaran mahasiswa. (DIP)"""
    @abstractmethod
    def validate(self, data: dict) -> bool:
        """Melakukan validasi terhadap data registrasi.

        Args:
            data (dict): Dictionary yang berisi data registrasi mahasiswa,
                         termasuk 'mahasiswa' dan 'kursus_terpilih'.

        Returns:
            bool: True jika validasi berhasil, False jika gagal.
        """
        pass

# [Perintah 2] Mengganti print() dengan logging di SksLimitRule
class SksLimitRule(IValidationRule):
    """Aturan konkrit untuk memvalidasi batas SKS maksimum yang boleh diambil mahasiswa. (OCP)"""
    def validate(self, data: dict) -> bool:
        """Memeriksa apakah total SKS kursus terpilih melebihi batas SKS mahasiswa."""
        mahasiswa = data.get("mahasiswa", {})
        kursus_terpilih = data.get("kursus_terpilih", [])
        
        sks_terpilih = sum(k.get('sks', 0) for k in kursus_terpilih)
        batas_sks = mahasiswa.get("max_sks", 24)
        
        if sks_terpilih > batas_sks:
            LOGGER.warning(f"❌ GAGAL VALIDASI SKS: Total SKS {sks_terpilih} melebihi batas {batas_sks}.")
            return False 
            
        LOGGER.info("✅ Lolos Validasi SKS.")
        return True

# [Perintah 2] Mengganti print() dengan logging di PrerequisiteRule
class PrerequisiteRule(IValidationRule):
    """Aturan konkrit untuk memvalidasi prasyarat kursus yang harus dipenuhi. (OCP)"""
    def validate(self, data: dict) -> bool:
        """Memeriksa apakah mahasiswa telah lulus prasyarat untuk semua kursus terpilih."""
        mahasiswa = data.get("mahasiswa", {})
        kursus_terpilih = data.get("kursus_terpilih", []) 
        riwayat_lulus = set(mahasiswa.get("riwayat_kursus", []))
        
        for kursus in kursus_terpilih:
            prasyarat = kursus.get("prasyarat")
            if prasyarat and prasyarat not in riwayat_lulus:
                LOGGER.warning(
                    f"❌ GAGAL VALIDASI PRASYARAT: Kursus '{kursus['nama']}' memerlukan '{prasyarat}' yang belum lulus."
                )
                return False
        
        LOGGER.info("✅ Lolos Validasi Prasyarat.")
        return True
    
# Implementasi SRP: Kelas Koordinator (RegistrationService) 

# [Perintah 1] Docstring untuk RegistrationService
class RegistrationService:
    """Bertanggung jawab tunggal untuk mengkoordinasikan eksekusi validasi pendaftaran. (SRP)
    
    Menerima aturan validasi (IValidationRule) melalui Dependency Injection
    sehingga mudah diperluas (OCP).
    """
    
    def __init__(self, validation_rules: list[IValidationRule]):
        """Menginisialisasi layanan pendaftaran dengan daftar aturan validasi.

        Args:
            validation_rules (list[IValidationRule]): Daftar objek aturan validasi
                                                     yang mengimplementasikan IValidationRule.
        """
        # Dependency Injection (DIP): Menerima daftar abstraksi (IValidationRule)
        self.rules = validation_rules
        
    def register_student(self, data: dict) -> bool:
        """Menjalankan semua aturan validasi yang ada secara berurutan.

        Args:
            data (dict): Data registrasi mahasiswa.

        Returns:
            bool: True jika semua validasi berhasil, False jika ada yang gagal.
        """
        # [Perintah 2] Mengganti print() dengan logging di RegistrationService
        LOGGER.info(f"\n--- Memulai Validasi Registrasi untuk {data['mahasiswa']['nama']} ---")
        
        for rule in self.rules:
            # Polymorphism: Memanggil validate() pada objek apapun yang
            # mengimplementasikan IValidationRule
            if not rule.validate(data):
                LOGGER.warning(
                    f"⚠️ REGISTRASI GAGAL karena aturan {rule.__class__.__name__} tidak terpenuhi."
                )
                return False
                
        LOGGER.info("🎉 REGISTRASI BERHASIL: Semua aturan validasi terpenuhi.")
        return True
    
# Challenge: Pembuktian OCP (JadwalBentrokRule)

# [Perintah 2] Mengganti print() dengan logging di JadwalBentrokRule
class JadwalBentrokRule(IValidationRule):
    """Aturan konkrit untuk memvalidasi bentrokan jadwal kursus terpilih.
    
    Aturan baru ditambahkan tanpa memodifikasi RegistrationService. (OCP)
    """
    def validate(self, data: dict) -> bool:
        """Memeriksa apakah ada jadwal kursus yang bentrok."""
        kursus_terpilih = data.get("kursus_terpilih", [])
        jadwal = set()
        
        for kursus in kursus_terpilih:
            waktu = kursus.get("jadwal")
            if waktu and waktu in jadwal:
                LOGGER.warning(f"❌ GAGAL VALIDASI JADWAL: Jadwal {waktu} bentrok.")
                return False
            if waktu:
                 jadwal.add(waktu)
                 
        LOGGER.info("✅ Lolos Validasi Jadwal Bentrok.")
        return True
        
# PROGRAM UTAMA & DEMONSTRASI
data_mahasiswa_valid = {
    "mahasiswa": {"nama": "Budi", "max_sks": 24, "riwayat_kursus": ["DASPRO", "ALGORITMA"]},
    "kursus_terpilih": [
        {"nama": "STRUKTUR DATA", "sks": 4, "prasyarat": "ALGORITMA", "jadwal": "SENIN 10:00"},
        {"nama": "JARINGAN KOMPUTER", "sks": 4, "prasyarat": None, "jadwal": "SELASA 08:00"}
    ]
}

# 1. Skenario Sukses (Semua Lolos)
aturan_lengkap = [
    SksLimitRule(),
    PrerequisiteRule(),
    JadwalBentrokRule() # Rule baru disuntikkan di sini (OCP)
]
registration_service = RegistrationService(aturan_lengkap)
registration_service.register_student(data_mahasiswa_valid)

# Skenario Gagal (Batas SKS)
data_mahasiswa_gagal_sks = {
    "mahasiswa": {"nama": "Andi", "max_sks": 8, "riwayat_kursus": ["DASPRO", "ALGORITMA"]},
    "kursus_terpilih": [
        {"nama": "STRUKTUR DATA", "sks": 4, "prasyarat": "ALGORITMA", "jadwal": "SENIN 10:00"},
        {"nama": "JARINGAN KOMPUTER", "sks": 4, "prasyarat": None, "jadwal": "SELASA 08:00"},
        {"nama": "BASIS DATA", "sks": 4, "prasyarat": None, "jadwal": "RABU 13:00"} # Total 12 SKS
    ]
}
registration_service.register_student(data_mahasiswa_gagal_sks)