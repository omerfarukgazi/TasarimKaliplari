# Esnek E-Ticaret Sipariş, Ödeme ve Bildirim Altyapısı Simülasyonu

**Tasarım Kalıpları Dönem Projesi**
Ömer Faruk Gazi · 20222013222

## Durum

Öneri dokümanındaki dört kalıbın tamamı uygulandı:

| Kalıp | Kategori | Durum |
|---|---|---|
| Factory Method | Yaratımsal | ✅ Tamamlandı |
| Decorator | Yapısal | ✅ Tamamlandı |
| Adapter | Yapısal | ✅ Tamamlandı |
| Observer | Davranışsal | ✅ Tamamlandı |

Dil: Python 3.10+. Harici kütüphane kullanılmadı; arayüzler `abc.ABC` ile yazıldı.

## Kurulum

1. Python 3.10 veya üstü kurulu olmalıdır (`python --version` ile kontrol edilebilir).
2. Harici kütüphane yoktur; `pip install` gerekmez.
3. Proje klasörüne girilir:

```bash
cd TasarimKaliplari
python main.py
```

## Testler

Testler Python'un kendi `unittest` modülüyle yazılmıştır (53 test).

```bash
python -m unittest discover -s tests -t . -v
```

| Test dosyası | Neyi test ediyor? |
|---|---|
| `tests/test_factory_method.py` | Her fabrikanın doğru siparişi üretmesi, fiyat kuralları, doğrulama, ön sipariş |
| `tests/test_decorator.py` | Ek hizmet ücretleri, üst üste sarmalama, sıra etkisi, kargosuz siparişe hizmet eklenememesi |
| `tests/test_adapter.py` | İsteğin dış servis biçimine çevrilmesi, hata/istisnaların ortak sonuca dönüşmesi, kur çevrimi |
| `tests/test_observer.py` | Bildirimlerin tetiklenmesi, attach/detach, her kanalın kendi kuralı, geçersiz durum geçişleri |
| `tests/test_integration.py` | Dört kalıbın tek bir sipariş akışında birlikte çalışması (uçtan uca senaryo) |

Kalıpsız (`if/elif` ile yazılmış) sürümle karşılaştırma için:

```bash
python docs/kotu_tasarim/if_else_siparis.py
```

## 1. Factory Method — sipariş türlerinin üretilmesi

**Problem:** Fiziksel, dijital ve abonelik siparişlerinin fiyatlandırması farklı.
Hepsini tek bir fonksiyonda `if/elif` ile üretmek, her yeni sipariş türünde bu
fonksiyonu değiştirmeyi gerektirir.

| Rol | Sınıf |
|---|---|
| Product | `Order` |
| ConcreteProduct | `PhysicalOrder`, `DigitalOrder`, `SubscriptionOrder`, `PreOrder` |
| Creator | `OrderFactory` |
| ConcreteCreator | `PhysicalOrderFactory`, `DigitalOrderFactory`, `SubscriptionOrderFactory`, `PreOrderFactory` |

`place_order()` her tür için aynı olan akıştır (doğrula → numara ver → üret).
Hangi siparişin üretileceğine `_create_order()` metodunu ezen alt sınıf karar verir.

| Sipariş türü | Fiyat kuralı |
|---|---|
| Fiziksel | 500 TL altı 49,90 TL kargo, üstü ücretsiz |
| Dijital | Kargo yok, her adet için lisans anahtarı |
| Abonelik | Aylık ücret × ay; 12 ay ve üzeri %15 indirim |
| Ön sipariş | Kargo ücretsiz; %10 kapora şimdi, kalanı kargoda |

**Genişletilebilirlik örneği:** Ön sipariş türü, ilk üç tür bittikten sonra eklendi.
Bunun için yalnızca iki yeni dosya yazıldı (`orders/pre_order.py`,
`factories/pre_order_factory.py`); `OrderFactory`'ye ve mevcut sipariş sınıflarına
dokunulmadı. Paketlerin `__init__.py` dosyalarına sadece dışa aktarım satırı eklendi.

![Factory Method](docs/uml/1_factory_method.png)

## 2. Decorator — siparişe ek hizmet eklenmesi

**Problem:** Hediye paketi, kargo sigortası ve ekspres teslimat isteğe bağlı ve
birlikte seçilebiliyor. Her kombinasyon için ayrı sınıf yazmak sınıf sayısını
patlatır; siparişe `hediye_var`, `sigorta_var` gibi alanlar eklemek ise her yeni
hizmette sipariş sınıfını değiştirmeyi gerektirir.

| Rol | Sınıf |
|---|---|
| Component | `OrderComponent` |
| ConcreteComponent | `PhysicalOrder`, `DigitalOrder`, `SubscriptionOrder`, `PreOrder` |
| Decorator | `OrderDecorator` |
| ConcreteDecorator | `GiftWrapDecorator`, `InsuranceDecorator`, `ExpressDeliveryDecorator` |

```python
order = ExpressDeliveryDecorator(InsuranceDecorator(GiftWrapDecorator(order)))
```

| Hizmet | Ücret |
|---|---|
| Hediye paketi | 29,90 TL |
| Kargo sigortası | Tutarın %2'si, en az 15 TL |
| Ekspres teslimat | 99,90 TL |

Kargoya bağlı bu hizmetler dijital ve abonelik siparişlerine eklenemez; fiziksel ve ön siparişe eklenebilir.

![Decorator](docs/uml/2_decorator.png)

## 3. Adapter — farklı ödeme altyapılarının tek arayüze bağlanması

**Problem:** Sistem PayTR ve Payoneer ile ödeme alacak, ama iki servisin metot adları,
para birimleri ve hata bildirme biçimleri birbirinden ve sistemimizden farklı. Sipariş
kodu bu farkları bilirse her yeni sağlayıcıda sipariş tarafı da değişmek zorunda kalır.

| Rol | Sınıf |
|---|---|
| Target | `IPaymentProcessor` |
| Adaptee | `PayTRApi`, `PayoneerApi` |
| Adapter | `PayTRAdapter`, `PayoneerAdapter` |

| | Sistemin beklediği | `PayTRApi` | `PayoneerApi` |
|---|---|---|---|
| Metot | `pay(order_id, amount)` | `odeme_baslat(merchant_oid, payment_amount)` | `create_charge(reference, amount_usd)` |
| Tutar | `Money` (TL) | kuruş, tamsayı | dolar, ondalıklı |
| Başarısızlık | `PaymentResult(success=False)` | sözlükte `"status": "failed"` | `PayoneerError` istisnası |

Adaptörler dış servisten türemez, onu içinde tutar (nesne adaptörü). `PayTRApi` ve
`PayoneerApi` gerçek servislere bağlanmaz; arayüz uyumsuzluğunu göstermek için yazılmış
simülasyonlardır.

![Adapter](docs/uml/3_adapter.png)

## 4. Observer — durum değişince bildirim tetiklenmesi

**Problem:** Sipariş durumu değiştiğinde müşteriye e-posta, SMS ve mobil bildirim
gitmeli. Durumu değiştiren kod bu kanalları tek tek çağırırsa, her yeni kanal (ör.
WhatsApp) için sipariş kodu değişir ve kanallar siparişe sıkı bağlanır.

| Rol | Sınıf |
|---|---|
| Subject | `OrderSubject` |
| ConcreteSubject | `OrderStatusTracker` |
| Observer | `IOrderObserver` |
| ConcreteObserver | `EmailNotifier`, `SmsNotifier`, `PushNotifier` |

Durum akışı: Sipariş Alındı → Kargoya Verildi → Teslim Edildi. Durum yalnızca ileri ve
birer adım ilerler; geçersiz geçişte bildirim gitmez. Gözlemciye ihtiyaç duyduğu bilgi
`OrderStatusEvent` ile gönderilir (push modeli). SMS ücretli olduğu için yalnızca kargo
ve teslimat aşamalarında gönderilir; her gözlemci olaya kendi kuralıyla tepki verir.

![Observer](docs/uml/4_observer.png)

## Kalıplar Birbirine Nasıl Bağlanıyor?

```
OrderFactory ──üretir──> Order ──sarmalanır──> OrderDecorator(lar)
                                                     │
                              ┌──────────────────────┴───────────────────┐
                 total_cost() │                                          │ takip edilir
                              ▼                                          ▼
                     IPaymentProcessor                          OrderStatusTracker
                  (PayTR / Payoneer adaptörü)                 ──bildirir──> IOrderObserver(lar)
```

Ortak nokta `OrderComponent` arayüzüdür: ödeme ve takip tarafı, siparişin sade mi
yoksa dekoratörlerle sarmalanmış mı olduğunu bilmez. `main.py` bu akışın tamamını
sırayla gösterir.

## Problem: Kalıpsız Tasarım

`docs/kotu_tasarim/if_else_siparis.py` aynı işi tek bir fonksiyonda `if/elif`
zincirleriyle yapar. Yeni bir sipariş türü, ek hizmet, ödeme sağlayıcı ya da bildirim
kanalı eklemek bu fonksiyonun yeniden açılıp değiştirilmesini gerektirir (dosyada
`DEĞİŞMELİ` yorumlarıyla işaretli). Kalıplı sürümde aynı eklemeler yalnızca yeni bir
sınıf yazılarak yapılır:

| Genişleme noktası | Kalıp | Yeni özellik nasıl eklenir? |
|---|---|---|
| Sipariş türleri | Factory Method | Yeni `Order` + yeni `OrderFactory` alt sınıfı |
| Ek hizmetler | Decorator | Yeni `OrderDecorator` alt sınıfı |
| Ödeme sağlayıcıları | Adapter | Yeni `IPaymentProcessor` adaptörü |
| Bildirim kanalları | Observer | Yeni `IOrderObserver` sınıfı |

## Tasarım Kararları

- **Para tamsayı kuruş olarak tutuluyor (`Money`).** `float` ile `0.1 + 0.2` tam olarak `0.3` etmiyor.
- **Sipariş durumu `OrderComponent`'ta değil, `OrderStatusTracker`'da.** Durum ve abonelik
  metotları sipariş arayüzünde olsaydı her dekoratör bunları da iletmek zorunda kalırdı.
- **Nesne adaptörü (composition).** Adaptörler dış servisten türemez, onu içinde tutar;
  servisin kendi metotları sisteme sızmaz.
- **Sigortada sıra önemli.** Prim sarmaladığı tutarın yüzdesi olduğu için
  `Insurance(GiftWrap(x))` hediye paketini de sigortalar, `GiftWrap(Insurance(x))` sigortalamaz.
- **Öneri dokümanıyla fark:** Öneride ConcreteComponent rolü `BaseOrder` olarak geçiyordu.
  Ortak taban sınıf aynı zamanda Factory Method'un Product'ı olduğu için adı `Order` olarak kaldı.

## SOLID

| İlke | Projede nerede? |
|---|---|
| Single Responsibility | `Money` yalnızca para, fabrika yalnızca üretim, adaptör yalnızca çeviri, tracker yalnızca durum |
| Open/Closed | Dört genişleme noktasının hepsinde yeni özellik = yeni sınıf (ör. `PreOrder`) |
| Liskov Substitution | Her `OrderComponent` (sade ya da sarmalanmış) ödeme ve takipte birbirinin yerine geçer |
| Interface Segregation | `OrderComponent`, `IPaymentProcessor`, `IOrderObserver` küçük ve tek amaçlıdır |
| Dependency Inversion | `main.py` ve tracker somut sınıflara değil soyut arayüzlere bağlıdır |

## Yapay Zekâ Kullanımı

Kod iskeletini oluştururken, testleri yazarken ve diyagramları hazırlarken bir yapay
zekâ asistanından (Claude) destek aldım. Sınıf yapısını ve kalıp seçimlerini öneri
dokümanıma göre belirledim; kodun her parçasını inceleyip çalıştırdım ve anladım.
