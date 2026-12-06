"""KÖTÜ TASARIM ÖRNEĞİ - Projede KULLANILMAZ, yalnızca karşılaştırma içindir.

Çalıştırmak için:  python docs/kotu_tasarim/if_else_siparis.py

Aynı işi tasarım kalıpları olmadan, tek bir fonksiyon ve if/elif
zincirleriyle yapan sürüm. Öneri dokümanındaki problem tanımının koda
dökülmüş halidir.

"DEĞİŞMELİ" yazan her satır, sisteme yeni bir özellik eklendiğinde bu
fonksiyonun yeniden açılıp düzenlenmesi gereken yerdir. Kalıplı sürümde
aynı eklemeler yalnızca YENİ BİR SINIF yazılarak yapılır.
"""


def siparis_isle(
    musteri,
    siparis_turu,
    urun_toplami,
    ay_sayisi=1,
    hediye_paketi=False,
    sigorta=False,
    ekspres=False,
    odeme_saglayici="paytr",
    eposta=None,
    telefon=None,
):
    # --- Sipariş türü ---------------------------------------------------
    if siparis_turu == "fiziksel":
        toplam = urun_toplami + (0 if urun_toplami >= 500 else 49.90)
        aciklama = "Fiziksel Ürün Siparişi"
    elif siparis_turu == "dijital":
        toplam = urun_toplami
        aciklama = "Dijital Ürün Siparişi"
    elif siparis_turu == "abonelik":
        toplam = urun_toplami * ay_sayisi
        if ay_sayisi >= 12:
            toplam = toplam * 0.85
        aciklama = f"Abonelik Siparişi ({ay_sayisi} ay)"
    # DEĞİŞMELİ: yeni sipariş türü (ön sipariş vb.) -> buraya yeni elif
    else:
        raise ValueError("Bilinmeyen sipariş türü")

    # --- Ek hizmetler ---------------------------------------------------
    # Her hizmet için ayrı bir parametre ve ayrı bir if. Çift kat hediye
    # paketi istenirse ifade edilemez. Hangi hizmetin hangi sipariş türüne
    # uygun olduğu kontrolü de buraya yazılmak zorunda.
    if hediye_paketi:
        if siparis_turu != "fiziksel":
            raise ValueError("Hediye paketi yalnızca fiziksel siparişe eklenir")
        toplam += 29.90
        aciklama += " + Hediye Paketi"
    if sigorta:
        if siparis_turu != "fiziksel":
            raise ValueError("Sigorta yalnızca fiziksel siparişe eklenir")
        toplam += max(toplam * 0.02, 15)
        aciklama += " + Kargo Sigortası"
    if ekspres:
        if siparis_turu != "fiziksel":
            raise ValueError("Ekspres teslimat yalnızca fiziksel siparişe eklenir")
        toplam += 99.90
        aciklama += " + Ekspres Teslimat"
    # DEĞİŞMELİ: yeni ek hizmet -> yeni parametre + yeni if

    # --- Ödeme ----------------------------------------------------------
    # Her sağlayıcının kendine özgü kuralları iş mantığının ortasına gömülü.
    if odeme_saglayici == "paytr":
        kurus = round(toplam * 100)
        odeme_ok = kurus <= 5_000_000
        odeme_mesaji = "PayTR: " + ("onaylandı" if odeme_ok else "limit aşıldı")
    elif odeme_saglayici == "payoneer":
        dolar = round(toplam / 42.50, 2)
        odeme_ok = dolar <= 2000
        odeme_mesaji = "Payoneer: " + (f"onaylandı ({dolar} USD)" if odeme_ok else "limit aşıldı")
    # DEĞİŞMELİ: yeni ödeme sağlayıcı -> buraya yeni elif
    else:
        raise ValueError("Bilinmeyen ödeme sağlayıcı")

    # --- Bildirim -------------------------------------------------------
    # Sipariş kodu, e-posta ve SMS gönderen kodu doğrudan tanıyor.
    bildirimler = []
    if odeme_ok:
        if eposta:
            bildirimler.append(f"[E-POSTA -> {eposta}] Siparişiniz alındı")
        if telefon:
            bildirimler.append(f"[SMS -> {telefon}] Siparişiniz alındı")
        # DEĞİŞMELİ: yeni bildirim kanalı -> yeni parametre + yeni if

    return aciklama, round(toplam, 2), odeme_mesaji, bildirimler


if __name__ == "__main__":
    aciklama, toplam, odeme, bildirimler = siparis_isle(
        "Ayşe Yılmaz",
        "fiziksel",
        1690,
        hediye_paketi=True,
        sigorta=True,
        ekspres=True,
        eposta="ayse@example.com",
        telefon="+90 555 000 00 00",
    )
    print(aciklama)
    print(f"Toplam: {toplam} TL")
    print(odeme)
    for bildirim in bildirimler:
        print(bildirim)

    print("\nFloat ile para hesabının sorunu:  0.1 + 0.2 =", 0.1 + 0.2)
