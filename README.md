# Nesne Depolama Simülatörü

BTO 221 – Bulut Bilişim ve Yapay Zekâ final projesi (Konu #3).

## Problem ve Amaç
Bulut sağlayıcıların (Amazon S3, Google Cloud Storage) kullandığı **nesne depolama** mantığı dışarıdan bir "kara kutu" gibi görünür. Bu proje, aynı fikri yerel diskte, tek bir Python dosyasıyla simüle eder: bucket oluşturma, sürümlü nesne yükleme, hash ile bütünlük doğrulama, çöp kutusu (soft delete) ve geri yükleme.

## Dosya, Blok ve Nesne Depolama

| Özellik | Dosya Depolama | Blok Depolama | Nesne Depolama |
|---|---|---|---|
| Veri düzeni | Klasör/dosya hiyerarşisi | Sabit boyutlu bloklar | Düz bucket + nesne (veri + metadata + ID) |
| Erişim | NFS/SMB yolu | Disk gibi bağlanır (iSCSI) | HTTP API |
| Güçlü yanı | Paylaşım, alışıldık kullanım | Düşük gecikme, veritabanı | Çok büyük ölçek, ucuz, sürümleme |
| Gerçek örnek | Ağ paylaşımı (NAS) | AWS EBS diski | Amazon S3 |

- **Dosya:** Ortak bir ağ klasöründe Word belgesi saklamak.
- **Blok:** Bir sunucuya takılan diskin üzerinde veritabanı çalıştırmak.
- **Nesne:** Fotoğrafı S3'e yükleyip bir URL ile sunmak; her nesnenin metadata'sı (boyut, hash, tarih) vardır.

Bu simülatör nesne depolamayı taklit eder: nesneler `bucket/ad` ile adreslenir, her biri metadata (JSON) taşır.

## Kurulum ve Çalıştırma
Gereksinim: Python 3.10+. Harici paket yok (`pip install` gerekmez).

```bash
python object_storage_sim.py create-bucket odev
python object_storage_sim.py upload odev sample_files/not.txt
python object_storage_sim.py list odev
python object_storage_sim.py list odev --all            # silinenler dahil
python object_storage_sim.py download odev not.txt indirilen.txt --version 1
python object_storage_sim.py download odev not.txt indirilen.txt   # son sürüm
python object_storage_sim.py delete odev not.txt                   # çöp kutusuna
python object_storage_sim.py delete odev not.txt --permanent       # kalıcı sil
python object_storage_sim.py restore odev not.txt
```

## Örnek Çıktı
(Tam kayıt: `outputs/ornek_calisma_kaydi.txt`, dizin: `outputs/metadata_index.json`)

```
[Bucket] odev
  NESNE         SÜRÜM  BOYUT   HASH      TARİH               DURUM
  not.txt       v1     79      b3b72c96  2026-12-26T12:33:25 aktif
  not.txt       v2     121     41149b11  2026-12-26T12:33:26 aktif
```

## Sınırlılıklar
1. Gerçek ağ/HTTP API yok; her şey yerel diskte çalışır.
2. Eşzamanlı yazma kilidi yok; iki işlem aynı anda JSON'u yazarsa kayıt bozulabilir.
3. Kimlik doğrulama, yetkilendirme ve şifreleme yok.
4. Çoğaltma (replikasyon) ve hata toleransı yok; disk bozulursa veri kaybolur.
5. Silme ve geri yükleme nesnenin tüm sürümlerine birlikte uygulanır.

## Akış Şeması
Bkz. [docs/akis_semasi.md](docs/akis_semasi.md) (Mermaid).

## Kaynaklar
- Python resmi belgeleri (argparse, hashlib, pathlib, shutil, json): https://docs.python.org/3/ — erişim tarihi: 26 Aralık 2026
