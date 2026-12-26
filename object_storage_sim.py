#!/usr/bin/env python3
"""Nesne Depolama Simülatörü (S3 benzeri, yerel disk üzerinde).
BTO 221 - Bulut Bilişim ve Yapay Zekâ final projesi. Sadece standart kütüphane kullanır."""
import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

# ---- Kolayca değiştirilebilir sabitler ----
BASE_DIR = Path(__file__).parent / "storage"      # tüm depolama alanı
BUCKETS_DIR = BASE_DIR / "buckets"                # bucket klasörleri
TRASH_DIR = BASE_DIR / ".trash"                   # çöp kutusu (soft delete)
INDEX_FILE = Path(__file__).parent / "outputs" / "metadata_index.json"
HASH_ALGO = "sha256"                              # md5, sha1, sha256 ...

# Not: nesne dosyaları diskte "<ad>.v<sürüm>" adıyla saklanır (stored_name()).


def fail(msg):
    """Temiz Türkçe hata mesajı yazıp çıkar."""
    print(f"HATA: {msg}")
    sys.exit(1)


def load_index():
    """JSON dizinini okur; dosya yoksa boş bir yapı döner."""
    if not INDEX_FILE.exists():
        return {"buckets": {}}
    return json.loads(INDEX_FILE.read_text(encoding="utf-8"))


def save_index(data):
    """JSON dizinini diske yazar."""
    INDEX_FILE.parent.mkdir(parents=True, exist_ok=True)
    INDEX_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def calculate_hash(file_path):
    """Dosyayı 8 KB'lık parçalarla okuyup HASH_ALGO ile özet üretir."""
    h = hashlib.new(HASH_ALGO)
    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()


def stored_name(name, version):
    """Diskteki dosya adı. Sürüm biçimini değiştirmek için burayı düzenle."""
    return f"{name}.v{version}"


def get_bucket(index, bucket):
    """Bucket kaydını döner; yoksa hata verir."""
    if bucket not in index["buckets"]:
        fail(f"'{bucket}' adlı bucket bulunamadı.")
    return index["buckets"][bucket]


def create_bucket(name):
    index = load_index()
    if name in index["buckets"]:
        fail(f"'{name}' adlı bucket zaten var.")
    (BUCKETS_DIR / name).mkdir(parents=True, exist_ok=True)
    index["buckets"][name] = {"created": datetime.now().isoformat(timespec="seconds"), "objects": {}}
    save_index(index)
    print(f"Bucket oluşturuldu: {name}")


def upload_object(bucket, file_path):
    index = load_index()
    objects = get_bucket(index, bucket)["objects"]
    src = Path(file_path)
    if not src.is_file():
        fail(f"Yüklenecek dosya bulunamadı: {file_path}")
    versions = objects.setdefault(src.name, [])
    if versions and versions[-1]["deleted"]:
        fail(f"'{src.name}' çöp kutusunda. Önce 'restore' ile geri yükleyin.")
    version = len(versions) + 1                      # v1, v2, v3 ...
    shutil.copy2(src, BUCKETS_DIR / bucket / stored_name(src.name, version))
    versions.append({
        "name": src.name,
        "version": version,
        "size": src.stat().st_size,
        "hash": calculate_hash(src),
        "date": datetime.now().isoformat(timespec="seconds"),
        "deleted": False,
    })
    save_index(index)
    print(f"Yüklendi: {bucket}/{src.name} (v{version}, {versions[-1]['size']} bayt)")


def list_objects(bucket=None, include_deleted=False):
    index = load_index()
    names = [bucket] if bucket else list(index["buckets"])
    if bucket:
        get_bucket(index, bucket)
    for b in names:
        print(f"[Bucket] {b}")
        print(f"  {'NESNE':<14}{'SÜRÜM':<7}{'BOYUT':<8}{'HASH':<10}{'TARİH':<20}DURUM")
        for versions in index["buckets"][b]["objects"].values():
            for v in versions:
                if v["deleted"] and not include_deleted:
                    continue
                durum = "silindi" if v["deleted"] else "aktif"
                print(f"  {v['name']:<14}{'v' + str(v['version']):<7}{v['size']:<8}"
                      f"{v['hash'][:8]:<10}{v['date']:<20}{durum}")


def download_object(bucket, object_name, dest_path, version=None):
    index = load_index()
    objects = get_bucket(index, bucket)["objects"]
    if object_name not in objects:
        fail(f"'{object_name}' nesnesi '{bucket}' içinde yok.")
    versions = objects[object_name]
    if versions[-1]["deleted"]:
        fail(f"'{object_name}' silinmiş (çöp kutusunda).")
    version = version or len(versions)               # belirtilmezse son sürüm
    if not 1 <= version <= len(versions):
        fail(f"'{object_name}' için v{version} sürümü yok (1-{len(versions)}).")
    src = BUCKETS_DIR / bucket / stored_name(object_name, version)
    dest = Path(dest_path)
    if dest.is_dir():
        dest = dest / object_name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    ok = calculate_hash(dest) == versions[version - 1]["hash"]
    print(f"İndirildi: {dest} (v{version}) - {HASH_ALGO} doğrulaması: {'BAŞARILI' if ok else 'BAŞARISIZ'}")


def delete_object(bucket, object_name, permanent=False):
    index = load_index()
    objects = get_bucket(index, bucket)["objects"]
    if object_name not in objects or objects[object_name][-1]["deleted"]:
        fail(f"'{object_name}' nesnesi '{bucket}' içinde yok.")
    (TRASH_DIR / bucket).mkdir(parents=True, exist_ok=True)
    for v in objects[object_name]:
        f = BUCKETS_DIR / bucket / stored_name(object_name, v["version"])
        if permanent:
            f.unlink(missing_ok=True)                # kalıcı sil
        else:
            shutil.move(f, TRASH_DIR / bucket / f.name)  # çöp kutusuna taşı
        v["deleted"] = True
    if permanent:
        del objects[object_name]                     # dizinden de kaldır
    save_index(index)
    print(f"{'Kalıcı olarak silindi' if permanent else 'Çöp kutusuna taşındı'}: {bucket}/{object_name}")


def restore_object(bucket, object_name):
    index = load_index()
    objects = get_bucket(index, bucket)["objects"]
    if object_name not in objects or not objects[object_name][-1]["deleted"]:
        fail(f"'{object_name}' çöp kutusunda bulunamadı.")
    for v in objects[object_name]:
        name = stored_name(object_name, v["version"])
        shutil.move(TRASH_DIR / bucket / name, BUCKETS_DIR / bucket / name)
        v["deleted"] = False
    save_index(index)
    print(f"Geri yüklendi: {bucket}/{object_name}")


def build_parser():
    p = argparse.ArgumentParser(description="Nesne Depolama Simülatörü")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("create-bucket", help="bucket oluştur").add_argument("name")
    s = sub.add_parser("upload", help="nesne yükle")
    s.add_argument("bucket"); s.add_argument("file")
    s = sub.add_parser("list", help="nesneleri listele")
    s.add_argument("bucket", nargs="?"); s.add_argument("--all", action="store_true", help="silinenleri de göster")
    s = sub.add_parser("download", help="nesne indir")
    s.add_argument("bucket"); s.add_argument("object"); s.add_argument("dest")
    s.add_argument("--version", type=int, help="indirilecek sürüm (varsayılan: son)")
    s = sub.add_parser("delete", help="nesne sil (varsayılan: çöp kutusu)")
    s.add_argument("bucket"); s.add_argument("object")
    s.add_argument("--permanent", action="store_true", help="kalıcı sil")
    s = sub.add_parser("restore", help="çöp kutusundan geri yükle")
    s.add_argument("bucket"); s.add_argument("object")
    return p


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")     # Windows'ta Türkçe karakterler için
    a = build_parser().parse_args()
    if a.cmd == "create-bucket":
        create_bucket(a.name)
    elif a.cmd == "upload":
        upload_object(a.bucket, a.file)
    elif a.cmd == "list":
        list_objects(a.bucket, a.all)
    elif a.cmd == "download":
        download_object(a.bucket, a.object, a.dest, a.version)
    elif a.cmd == "delete":
        delete_object(a.bucket, a.object, a.permanent)
    elif a.cmd == "restore":
        restore_object(a.bucket, a.object)


if __name__ == "__main__":
    main()
