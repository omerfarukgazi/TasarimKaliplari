"""Esnek E-Ticaret Sipariş, Ödeme ve Bildirim Altyapısı Simülasyonu.

Bu aşamada bulunan paketler:
    core        Kalıp dışı yardımcılar (Money, IdGenerator)
    orders      Sipariş ailesi   -> Factory Method ürünleri, Decorator bileşenleri
    factories   Sipariş üretimi  -> Factory Method
    decorators  Ek hizmetler     -> Decorator

Sonraki aşamalarda eklenecek:
    payment       Ödeme altyapıları  -> Adapter
    notification  Durum bildirimleri -> Observer
"""
