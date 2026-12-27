# Akış Şeması

```mermaid
flowchart TD
    A([Kullanıcı CLI komutu girer]) --> B{Komut?}
    B -->|create-bucket| C{Bucket var mı?}
    C -->|Evet| E1[/Hata: bucket zaten var/]
    C -->|Hayır| C2[Klasör + JSON kaydı oluştur]
    B -->|upload| D{Bucket ve dosya var mı?}
    D -->|Hayır| E2[/Hata mesajı/]
    D -->|Evet| D2[Sürüm no = mevcut sürüm + 1]
    D2 --> D3[Dosyayı bucket'a kopyala ad.vN]
    D3 --> D4[Boyut, hash, tarih, deleted=false JSON'a yaz]
    B -->|list| F[JSON'u oku ve tablo olarak yazdır]
    B -->|download| G{Nesne ve sürüm var mı?}
    G -->|Hayır| E3[/Hata mesajı/]
    G -->|Evet| G2[Hedefe kopyala] --> G3{Hash eşleşiyor mu?}
    G3 -->|Evet| G4[Doğrulama BAŞARILI]
    G3 -->|Hayır| G5[Doğrulama BAŞARISIZ]
    B -->|delete| H{--permanent?}
    H -->|Hayır| H2[storage/.trash'e taşı, deleted=true]
    H -->|Evet| H3[Dosyaları kalıcı sil, kaydı kaldır]
    B -->|restore| I[.trash'ten geri taşı, deleted=false]
    C2 --> S[(outputs/metadata_index.json)]
    D4 --> S
    H2 --> S
    H3 --> S
    I --> S
```

Görsel dışa aktarım: https://mermaid.live adresine kodu yapıştırıp PNG/SVG indirebilir
veya `npx @mermaid-js/mermaid-cli -i docs/akis_semasi.md -o akis.png` kullanabilirsiniz.
