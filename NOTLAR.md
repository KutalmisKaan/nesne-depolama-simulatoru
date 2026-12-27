# Geliştirme Notları

**Ne denedim?** İlk başta her bucket için ayrı bir JSON dosyası ve sürümler için ayrı klasörler düşündüm. Çok karmaşık görünce tek bir `metadata_index.json` ve diskte `ad.v1`, `ad.v2` biçiminde düz dosyalar kullanmaya karar verdim; böylece sunumda anlatması kolay oldu.

**Ne yanlış gitti?** İlk sürümde aynı isimli dosyayı yüklediğimde eskisinin üzerine yazıyordu, sürümleme çalışmıyordu. Ayrıca Windows terminalinde Türkçe karakterler (ş, ı, ğ) bozuk çıktı.

**Nasıl düzelttim?** Sürüm numarasını `len(versions) + 1` ile hesaplayıp her sürümü ayrı dosya adıyla kaydettim, böylece hiçbir şey ezilmiyor. Türkçe karakter sorununu `sys.stdout.reconfigure(encoding="utf-8")` ile çözdüm.

**Silme konusu:** Önce `delete` dosyayı doğrudan siliyordu, yanlışlıkla veri kaybı yaşadım. Bunun üzerine bonus olarak `storage/.trash/` klasörünü ekledim; varsayılan silme artık taşıma işlemi, `--permanent` ise kalıcı silme yapıyor. Geri yükleme (`restore`) da bu sayede mümkün oldu.

**Test:** Her komutu gerçekten çalıştırıp çıktıyı `outputs/ornek_calisma_kaydi.txt` içine kaydettim; indirme sırasında hash doğrulamasının BAŞARILI çıktığını gördüm. Hata durumlarını (olmayan bucket/nesne, tekrar bucket oluşturma) da denedim. Eşzamanlı yazma ve şifreleme gibi konuları bilerek kapsam dışı bıraktım ve README'de sınırlılık olarak yazdım.
