LANGS = {"fa": "فارسی 🇮🇷", "tr": "Türkçe 🇹🇷", "en": "English 🇬🇧"}

CHOOSE_LANG = "زبان را انتخاب کنید\nDil seçin\nChoose a language"

TEXTS = {
    "btn_menu": ("🍽 منو", "🍽 Menü", "🍽 Menu"),
    "btn_cart": ("🛒 سبد خرید", "🛒 Sepet", "🛒 Cart"),
    "btn_orders": ("📦 سفارش‌های من", "📦 Siparişlerim", "📦 My orders"),
    "btn_contact": ("☎️ تماس", "☎️ İletişim", "☎️ Contact"),
    "btn_lang": ("🌐 زبان", "🌐 Dil", "🌐 Language"),
    "btn_admin": ("⚙️ پنل مدیریت", "⚙️ Yönetim paneli", "⚙️ Admin panel"),
    "btn_cancel": ("✖️ انصراف", "✖️ Vazgeç", "✖️ Cancel"),
    "btn_skip": ("⏭ رد کردن", "⏭ Atla", "⏭ Skip"),
    "btn_phone": ("📱 ارسال شماره من", "📱 Numaramı gönder", "📱 Share my number"),
    "btn_back": ("↩️ بازگشت", "↩️ Geri", "↩️ Back"),
    "btn_checkout": ("✅ ثبت سفارش", "✅ Siparişi tamamla", "✅ Checkout"),
    "btn_clear": ("🗑 خالی کردن سبد", "🗑 Sepeti boşalt", "🗑 Empty cart"),
    "btn_confirm": ("✅ تأیید و ارسال", "✅ Onayla ve gönder", "✅ Confirm and send"),
    "btn_add": ("➕ افزودن به سبد", "➕ Sepete ekle", "➕ Add to cart"),

    "welcome": ("به {shop} خوش آمدید. از منوی پایین سفارش بدهید.",
                "{shop} hoş geldiniz. Aşağıdaki menüden sipariş verebilirsiniz.",
                "Welcome to {shop}. Use the menu below to order."),
    "demo": ("این ربات نمونه است. سفارش واقعی ثبت نمی‌شود، پس اطلاعات واقعی وارد نکنید. "
             "با «⚙️ پنل مدیریت» بخش صاحب فروشگاه را هم امتحان کنید.",
             "Bu bir demo bottur. Gerçek sipariş alınmaz, lütfen gerçek bilgilerinizi yazmayın. "
             "«⚙️ Yönetim paneli» ile işletme tarafını da deneyebilirsiniz.",
             "This is a demo bot. No real orders are taken, so please don't enter real details. "
             "Try the shop owner's side with “⚙️ Admin panel”."),
    "main_menu": ("منوی اصلی", "Ana menü", "Main menu"),
    "choose_category": ("یک دسته را انتخاب کنید:", "Bir kategori seçin:", "Choose a category:"),
    "choose_product": ("یک مورد را انتخاب کنید:", "Bir ürün seçin:", "Choose an item:"),
    "empty_category": ("فعلاً چیزی در این دسته نیست.", "Bu kategoride şu an ürün yok.",
                       "Nothing here right now."),
    "in_cart": ("در سبد: {qty}", "Sepette: {qty}", "In cart: {qty}"),
    "unavailable": ("این مورد الان موجود نیست.", "Bu ürün şu an mevcut değil.",
                    "This item is not available right now."),
    "cart_title": ("سبد خرید", "Sepetiniz", "Your cart"),
    "cart_empty": ("سبد خرید خالی است.", "Sepetiniz boş.", "Your cart is empty."),
    "total": ("جمع", "Toplam", "Total"),
    "ask_name": ("نام شما؟", "Adınız?", "Your name?"),
    "ask_phone": ("شماره تلفن؟ می‌توانید دکمه پایین را بزنید.",
                  "Telefon numaranız? Aşağıdaki düğmeyi kullanabilirsiniz.",
                  "Your phone number? You can use the button below."),
    "bad_phone": ("شماره درست نیست. مثال: +905551234567",
                  "Numara geçersiz. Örnek: +905551234567",
                  "That number doesn't look right. Example: +905551234567"),
    "ask_address": ("آدرس تحویل؟", "Teslimat adresi?", "Delivery address?"),
    "ask_note": ("توضیحی برای سفارش دارید؟", "Sipariş notunuz var mı?", "Any note for the order?"),
    "bad_text": ("لطفاً متن بفرستید، حداکثر {max} نویسه.",
                 "Lütfen en fazla {max} karakterlik bir metin gönderin.",
                 "Please send text, up to {max} characters."),
    "check_order": ("سفارش را بررسی کنید:", "Siparişinizi kontrol edin:", "Check your order:"),
    "order_sent": ("سفارش #{id} ثبت شد. وضعیتش را همین‌جا خبر می‌دهیم.",
                   "#{id} numaralı siparişiniz alındı. Durumunu buradan bildireceğiz.",
                   "Order #{id} has been placed. We'll send you updates here."),
    "cart_changed": ("سبد یا قیمت‌ها تغییر کرده است. لطفاً دوباره بررسی کنید.",
                     "Sepet veya fiyatlar değişti. Lütfen tekrar kontrol edin.",
                     "Your cart or the prices have changed. Please check again."),
    "cancelled": ("لغو شد.", "İptal edildi.", "Cancelled."),
    "no_orders": ("سفارشی نیست.", "Sipariş yok.", "No orders."),
    "contact": ("تماس با ما: {contact}", "Bize ulaşın: {contact}", "Contact us: {contact}"),
    "status_changed": ("سفارش #{id}: {status}", "Sipariş #{id}: {status}", "Order #{id}: {status}"),

    "st_new": ("🆕 جدید", "🆕 Yeni", "🆕 New"),
    "st_confirmed": ("👨‍🍳 تأیید شد", "👨‍🍳 Onaylandı", "👨‍🍳 Confirmed"),
    "st_delivered": ("✅ تحویل شد", "✅ Teslim edildi", "✅ Delivered"),
    "st_cancelled": ("❌ لغو شد", "❌ İptal edildi", "❌ Cancelled"),
    "do_confirmed": ("👨‍🍳 تأیید", "👨‍🍳 Onayla", "👨‍🍳 Confirm"),
    "do_delivered": ("✅ تحویل شد", "✅ Teslim edildi", "✅ Mark delivered"),
    "do_cancelled": ("❌ لغو", "❌ İptal et", "❌ Cancel order"),

    "order": ("سفارش", "Sipariş", "Order"),
    "name": ("نام", "Ad", "Name"),
    "phone": ("تلفن", "Telefon", "Phone"),
    "address": ("آدرس", "Adres", "Address"),
    "note": ("توضیح", "Not", "Note"),

    "admin_title": ("پنل مدیریت", "Yönetim paneli", "Admin panel"),
    "admin_demo": ("حالت نمونه: فقط سفارش‌های خودتان را می‌بینید و منو قابل تغییر نیست.",
                   "Demo modu: Yalnızca kendi siparişlerinizi görürsünüz, menü değiştirilemez.",
                   "Demo mode: you only see your own orders, and the menu can't be changed."),
    "adm_new": ("🆕 سفارش‌های جدید", "🆕 Yeni siparişler", "🆕 New orders"),
    "adm_all": ("📋 آخرین سفارش‌ها", "📋 Son siparişler", "📋 Recent orders"),
    "adm_products": ("🍽 محصولات", "🍽 Ürünler", "🍽 Products"),
    "adm_stats": ("📊 آمار", "📊 İstatistikler", "📊 Statistics"),
    "adm_export": ("📄 خروجی CSV", "📄 CSV indir", "📄 CSV export"),
    "adm_add": ("➕ محصول جدید", "➕ Yeni ürün", "➕ New product"),
    "adm_price": ("💰 تغییر قیمت", "💰 Fiyatı değiştir", "💰 Change price"),
    "adm_hide": ("🚫 ناموجود کن", "🚫 Satışı kapat", "🚫 Mark unavailable"),
    "adm_show": ("✅ موجود کن", "✅ Satışa aç", "✅ Mark available"),
    "adm_delete": ("🗑 حذف", "🗑 Sil", "🗑 Delete"),
    "adm_delete_sure": ("«{name}» حذف شود؟", "«{name}» silinsin mi?", "Delete “{name}”?"),
    "adm_yes_delete": ("بله، حذف کن", "Evet, sil", "Yes, delete"),
    "read_only": ("در حالت نمونه غیرفعال است.", "Demo modunda kapalıdır.",
                  "Not available in demo mode."),
    "ask_category": ("در کدام دسته؟", "Hangi kategoride?", "Which category?"),
    "ask_name_fa": ("نام فارسی محصول؟", "Ürünün Farsça adı?", "Product name in Persian?"),
    "ask_name_tr": ("نام ترکی محصول؟", "Ürünün Türkçe adı?", "Product name in Turkish?"),
    "ask_name_en": ("نام انگلیسی محصول؟", "Ürünün İngilizce adı?", "Product name in English?"),
    "ask_price": ("قیمت به {currency}؟ فقط عدد.", "Fiyat ({currency})? Yalnızca sayı.",
                  "Price in {currency}? Numbers only."),
    "bad_price": ("قیمت باید یک عدد بزرگ‌تر از صفر باشد.", "Fiyat sıfırdan büyük bir sayı olmalı.",
                  "The price must be a number above zero."),
    "saved": ("ذخیره شد.", "Kaydedildi.", "Saved."),
    "stat_day": ("۲۴ ساعت گذشته", "Son 24 saat", "Last 24 hours"),
    "stat_month": ("۳۰ روز گذشته", "Son 30 gün", "Last 30 days"),
    "stat_orders": ("سفارش", "sipariş", "orders"),
    "stat_top": ("پرفروش‌ها", "En çok satanlar", "Best sellers"),
    "stale": ("این دکمه دیگر معتبر نیست.", "Bu düğme artık geçerli değil.",
              "This button is no longer valid."),
}

_INDEX = {"fa": 0, "tr": 1, "en": 2}


def t(lang, key, **kwargs):
    text = TEXTS[key][_INDEX[lang]]
    return text.format(**kwargs) if kwargs else text


def every(key):
    return set(TEXTS[key])


def money(amount, currency):
    return f"{amount:,} {currency}"
