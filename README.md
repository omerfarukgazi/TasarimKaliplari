# Esnek E-Ticaret Sipariş, Ödeme ve Bildirim Altyapısı Simülasyonu

**Tasarım Kalıpları Dönem Projesi**
Ömer Faruk Gazi · 20222013222

## Durum

Öneri dokümanındaki dört kalıbın tamamı uygulandı. Proje Değişikliği 1 ile iki kalıp, Proje Değişikliği 2 ile Composite eklendi:

| Kalıp | Kategori | Durum |
|---|---|---|
| Factory Method | Yaratımsal | ✅ Tamamlandı |
| Decorator | Yapısal | ✅ Tamamlandı |
| Adapter | Yapısal | ✅ Tamamlandı |
| Observer | Davranışsal | ✅ Tamamlandı |
| Singleton | Yaratımsal | ✅ Proje Değişikliği 1 |
| Command | Davranışsal | ✅ Proje Değişikliği 1 |
| Composite | Yapısal | ✅ Proje Değişikliği 2 |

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

Testler Python'un kendi `unittest` modülüyle yazılmıştır (86 test). Her `push`'ta GitHub Actions testleri ve `main.py`'yi Python 3.10 ve 3.12 ile otomatik çalıştırır (`.github/workflows/tests.yml`).

```bash
python -m unittest discover -s tests -t . -v
```

| Test dosyası | Neyi test ediyor? |
|---|---|
| `tests/test_factory_method.py` | Her fabrikanın doğru siparişi üretmesi, fiyat kuralları, doğrulama, ön sipariş |
| `tests/test_decorator.py` | Ek hizmet ücretleri, üst üste sarmalama, sıra etkisi, kargosuz siparişe hizmet eklenememesi |
| `tests/test_adapter.py` | İsteğin dış servis biçimine çevrilmesi, hata/istisnaların ortak sonuca dönüşmesi, kur çevrimi |
| `tests/test_observer.py` | Bildirimlerin tetiklenmesi, attach/detach, her kanalın kendi kuralı, geçersiz durum geçişleri |
| `tests/test_singleton.py` | Tek nesne garantisi (iş parçacıkları dahil), kayıt, güncelleme, silme |
| `tests/test_command.py` | Geri alma, yineleme, işlem geçmişi, kupon kuralları, kaydetmenin geri alınması |
| `tests/test_composite.py` | Paket fiyatı, iç içe paket indirimleri, döngü engeli, ağaç görünümü |
| `tests/test_composite_order.py` | Paketin siparişe tek satır olarak girmesi |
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

## 5. Singleton — tek sipariş deposu (Proje Değişikliği 1)

**Problem:** Siparişlere ödeme, bildirim ve sipariş işlemleri gibi farklı yerlerden
ulaşılıyor. Her biri kendi kayıt listesini tutarsa, bir yerde güncellenen sipariş
başka yerde eski haliyle kalır ve aynı numarada iki farklı kayıt oluşabilir.

| Rol | Sınıf |
|---|---|
| Singleton | `OrderRepository` |

- `OrderRepository()` ya da `OrderRepository.instance()` her çağrıldığında **aynı nesne** döner (`__new__` ezildi).
- İlk oluşturma bir kilit (`threading.Lock`) içinde yapılır; aynı anda gelen iki istek iki ayrı depo oluşturamaz (testte 8 iş parçacığıyla denendi).
- Dekoratörle sarmalanan sipariş aynı numarayla kaydedilince eski kaydın yerine geçer; depoda her siparişin son hali durur.

![Singleton](docs/uml/5_singleton.png)

## 6. Command — geri alınabilir sipariş işlemleri (Proje Değişikliği 1)

**Problem:** Müşteri ödemeden önce siparişine hizmet ekleyip çıkarıyor, kupon deniyor,
fikrini değiştiriyor. İşlemler doğrudan çağrılırsa "son işlemi geri al" yapılamaz ve
yapılan işlemlerin kaydı tutulamaz.

| Rol | Sınıf |
|---|---|
| Command | `OrderCommand` |
| ConcreteCommand | `AddServiceCommand`, `ApplyCouponCommand`, `SaveOrderCommand` |
| Invoker | `CommandHistory` (çalıştır / geri al / yinele, işlem geçmişi) |
| Receiver | `OrderSession` (müşterinin üzerinde çalıştığı sipariş), `OrderRepository` |

```python
history = CommandHistory()
history.run(AddServiceCommand(session, "Hediye paketi", GiftWrapDecorator))
history.run(ApplyCouponCommand(session, "YILBASI100", Money.from_lira(100)))
history.undo()   # kupon geri alındı
history.redo()   # kupon tekrar uygulandı
```

- Dekoratörler eski siparişi değiştirmeyip yeni bir sarmal ürettiği için geri almak, bir önceki sipariş nesnesine dönmek kadar basittir.
- Kupon için yeni bir dekoratör (`CouponDecorator`) eklendi; mevcut dekoratörlere dokunulmadı.
- `SaveOrderCommand` siparişi Singleton depoya yazar; geri alınınca depo da önceki haline döner.

![Command](docs/uml/6_command.png)

## 7. Composite — iç içe ürün paketleri (Proje Değişikliği 2)

**Problem:** Mağaza "Oyuncu Seti" (klavye + mouse) gibi paketler, hatta paket içinde
paket ("Yayıncı Paketi" = Oyuncu Seti + mikrofon) satmak istiyor. Sepet ve fiyat kodu
tek ürünle paketi ayrı ayrı ele alırsa her yerde `if isinstance(..., Paket)` kontrolü
ve iç içe döngüler gerekir.

| Rol | Sınıf |
|---|---|
| Component | `ProductComponent` |
| Leaf | `Product` |
| Composite | `ProductBundle` |

```python
gamer_set = ProductBundle("Oyuncu Seti", discount_percent=10).add(keyboard).add(mouse)
streamer = ProductBundle("Yayıncı Paketi", discount_percent=15).add(gamer_set).add(mic)
streamer.price()       # her paket kendi indirimini kendi toplamına uygular (özyinelemeli)
```

- Paket, siparişe tek bir `OrderItem` satırı olarak girer; `Order` ve fabrikalar değişmedi.
- Bir paket kendi içine (doğrudan ya da dolaylı) eklenemez; döngü oluşmasın diye `add()` kontrol eder.

![Composite](docs/uml/7_composite.png)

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
| Sipariş işlemleri | Command | Yeni `OrderCommand` alt sınıfı |
| Ürün paketleri | Composite | Kod değişmez; yeni paket = `ProductBundle().add(...)` |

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
| Open/Closed | Altı genişleme noktasının hepsinde yeni özellik = yeni sınıf (ör. `PreOrder`) |
| Liskov Substitution | Her `OrderComponent` (sade ya da sarmalanmış) ödeme ve takipte birbirinin yerine geçer |
| Interface Segregation | `OrderComponent`, `IPaymentProcessor`, `IOrderObserver` küçük ve tek amaçlıdır |
| Dependency Inversion | `main.py` ve tracker somut sınıflara değil soyut arayüzlere bağlıdır |

## Yapay Zekâ Kullanımı

Kod iskeletini oluştururken, testleri yazarken ve diyagramları hazırlarken bir yapay
zekâ asistanından (Claude) destek aldım. Sınıf yapısını ve kalıp seçimlerini öneri
dokümanıma göre belirledim; kodun her parçasını inceleyip çalıştırdım ve anladım.
