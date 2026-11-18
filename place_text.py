"""Turkish and Arabic descriptions of the places.

Names of places and restaurants are never translated, only the descriptions.
The English description comes from the database (data/places.csv).
"""
from i18n import current_language

# name in places.csv: (Turkish, Arabic)
DESCRIPTIONS = {
    "Hagia Sophia": ("Üst galerisi ziyarete açık Bizans ve Osmanlı yapısı", "معلم بيزنطي وعثماني فيه شرفة علوية للزوّار"),
    "Topkapi Palace": ("Avluları, Harem'i ve Aya İrini Kilisesi ile Osmanlı imparatorluk sarayı", "قصر إمبراطوري عثماني بأفنية وجناح الحريم وكنيسة آيا إيريني"),
    "Basilica Cistern": ("Işıklandırılmış sütunlarıyla yeraltı Bizans su sarnıcı", "صهريج مياه بيزنطي تحت الأرض بأعمدة مضاءة"),
    "Blue Mosque": ("Mavi İznik çinileriyle ünlü imparatorluk camisi", "مسجد إمبراطوري مشهور ببلاط إزنيق الأزرق"),
    "Suleymaniye Mosque": ("Avlusu ve Haliç manzarasıyla Mimar Sinan'ın şaheseri", "تحفة المعماري سنان بفنائها وإطلالتها على القرن الذهبي"),
    "Grand Bazaar": ("Hediyelik eşya ve yerel ürünler için tarihî kapalı çarşı", "سوق تاريخي مسقوف للهدايا والمنتجات المحلية"),
    "Spice Bazaar": ("Baharat, tatlı ve lokum için geleneksel çarşı", "سوق تقليدي للتوابل والحلويات والراحة التركية"),
    "Istanbul Archaeological Museums": ("Kadim medeniyetlere ait eserler sunan üç binalı müze kompleksi", "مجمع متاحف من ثلاثة مبانٍ يضم آثار الحضارات القديمة"),
    "Museum of Turkish and Islamic Arts": ("İbrahim Paşa Sarayı'nda İslam sanatı ve halılar", "الفن الإسلامي والسجاد في قصر إبراهيم باشا"),
    "Gulhane Park": ("Topkapı Sarayı'nın yanında tarihî yeşil park", "حديقة تاريخية خضراء بجوار قصر توبكابي"),
    "Galata Tower": ("Şehrin panoramik manzarasını sunan ortaçağ taş kulesi", "برج حجري من العصور الوسطى بإطلالات بانورامية على المدينة"),
    "Istanbul Modern": ("Galataport'ta Renzo Piano tasarımı modern sanat müzesi", "متحف فن حديث صممه رينزو بيانو في غالاتابورت"),
    "Pera Museum": ("Eski Bristol Oteli'nde Oryantalist tablolar", "لوحات استشراقية في فندق بريستول القديم"),
    "Istiklal Street": ("Dükkânları, kafeleri ve tarihî tramvayıyla işlek yaya caddesi", "شارع مشاة مزدحم فيه متاجر ومقاهٍ وترام تاريخي"),
    "Dolmabahce Palace": ("Boğaz kıyısında süslü 19. yüzyıl Osmanlı sarayı", "قصر عثماني مزخرف من القرن التاسع عشر على البوسفور"),
    "Ortakoy Mosque": ("Boğaz Köprüsü'nün altında, sahilde neo-barok cami", "مسجد على الواجهة البحرية بطراز الباروك الجديد تحت جسر البوسفور"),
    "Yildiz Park": ("Köşkleri ve göletleriyle eski imparatorluk saray bahçeleri", "حدائق قصر إمبراطوري سابق بأجنحة وبحيرات"),
    "Rumeli Fortress": ("Boğaz'ın en dar noktasında 15. yüzyıl kalesi", "قلعة من القرن الخامس عشر عند أضيق نقطة في البوسفور"),
    "Pierre Loti Hill": ("Haliç manzaralı tepe üstü kafe terası", "شرفة مقهى على قمة تل تطل على القرن الذهبي"),
    "Maiden's Tower": ("Anadolu yakası açıklarında küçük bir adacıkta restore edilmiş kule", "برج مرمَّم على جزيرة صغيرة قرب الشاطئ الآسيوي"),
    "Mihrimah Sultan Mosque": ("Üsküdar iskelesinde Sinan'ın camisi", "جامع من تصميم سنان عند مرفأ العبّارات في أسكودار"),
    "Grand Camlica Mosque": ("İstanbul'un en yüksek tepesinde Türkiye'nin en büyük camisi", "أكبر مساجد تركيا على أعلى تلال إسطنبول"),
    "Kuzguncuk": ("Rengârenk ahşap evler ve sakin kafe sokakları", "بيوت خشبية ملونة وشوارع هادئة فيها مقاهٍ"),
    "Moda Coastal Park": ("Gün batımında gözde sahil yürüyüş yolu", "كورنيش بحري محبوب وقت الغروب"),
    "Kadikoy Market Streets": ("Balıkçıları ve şarküterileriyle yaya yemek çarşısı sokakları", "أزقة سوق مشاة للطعام فيها بائعو أسماك ومحال أطعمة"),
    "Karakoy Gulluoglu": ("1949'dan beri ünlü baklava ustası", "محل بقلاوة مشهور منذ عام 1949"),
    "Hafiz Mustafa 1864 Sirkeci": ("24 saat açık tarihî Osmanlı şekerlemecisi", "حلواني عثماني تاريخي يعمل على مدار 24 ساعة"),
    "Mandabatmaz": ("Yoğun Türk kahvesiyle bilinen küçük sokak kafesi", "مقهى صغير في زقاق يشتهر بقهوته التركية الغنية"),
    "Fazil Bey Turkish Coffee": ("Kadıköy'ün klasik kahve kavurucusu ve kafesi", "محمصة ومقهى كلاسيكي في قاضي كوي للقهوة التركية"),
    "Baylan Pastanesi": ("Kup Griye ile ünlü tarihî pastane", "محل حلويات تاريخي مشهور بحلوى كوب غريّيه"),
    "Cakmak Kahvalti Salonu": ("Geleneksel Türk kahvaltısı mekânı", "مكان للفطور التركي التقليدي"),
    "Fish Home Ahirkapi Restaurant": ("Balık ve Türk yemekleri sunan deniz ürünleri restoranı", "مطعم مأكولات بحرية يقدم الأسماك والأطباق التركية"),
    "Sultanahmet Fish House": ("Tuzda balığıyla bilinen deniz ürünleri restoranı", "مطعم مأكولات بحرية مشهور بالسمك المطهو بالملح"),
    "Rainbow Fish and Meat Restaurant": ("Ateş gösterili rahat bir ızgara ve deniz ürünleri restoranı", "مطعم مشويات ومأكولات بحرية بسيط مع عروض النار"),
    "Family Garden Fish Meat Restaurant": ("Aile dostu deniz ürünleri ve ızgara restoranı", "مطعم مأكولات بحرية ومشويات مناسب للعائلات"),
    "Kumkapi Tiryakii": ("Kumkapı'da meze ve deniz ürünleri meyhanesi (yalnızca akşamları)", "حانة مقبلات ومأكولات بحرية في كوم كابي (مساءً فقط)"),
    "Suad Restaurant Kebab Fish Steak House": ("Glütensiz seçeneklerle kebap, deniz ürünleri ve ızgara", "كباب ومأكولات بحرية ومشويات مع خيارات خالية من الغلوتين"),
    "Tarihi Sultanahmet Koftecisi Selim Usta": ("Divanyolu'nda yüzyıllık köfte ocağı", "محل كفتة عمره قرن على شارع ديوان يولو"),
    "Hamdi Restaurant": ("Haliç manzaralı Urfa usulü kebapçı", "مطعم كباب بأسلوب أورفا بإطلالة على القرن الذهبي"),
    "Pandeli Restaurant": ("Mısır Çarşısı'nın üstünde tarihî çinili restoran (yalnızca öğle)", "مطعم تاريخي مبلّط فوق سوق التوابل (للغداء فقط)"),
    "Karakoy Lokantasi": ("Michelin listesinde yer alan meyhane ve lokanta", "حانة ومطعم مدرجان في دليل ميشلان"),
    "Hunkar Etiler": ("Klasik Osmanlı ev yemekleri restoranı", "مطعم للطبخ البيتي العثماني الكلاسيكي"),
    "Ortakoy Kumpir 14": ("Ortaköy sahilinde bol malzemeli kumpir tezgâhı", "كشك بطاطا مشوية محشوة على واجهة أورتاكوي البحرية"),
    "Ciya Sofrasi": ("Şef Musa Dağdeviren'den Anadolu bölgesel yemekleri", "أطباق إقليمية أناضولية من الشيف موسى داغدوفيران"),
    "Kizilkayalar Kadikoy": ("Ünlü ıslak hamburger (ıslak burger) dükkânı", "محل برغر مبلل (إسلاق برغر) مشهور"),
    "Kanaat Lokantasi": ("1933'ten beri tarihî esnaf lokantası", "مطعم تاريخي للتجار منذ عام 1933"),
    "Hodjapasha Culture Center": ("Restore edilmiş hamamda semazen (Sema) töreni", "حفل السِّما للدراويش الدوّارين في حمام مرمَّم"),
    "Galata Mevlevi Lodge Museum": ("İstanbul'un en eski Mevlevi tekkesi, Sema törenleri", "أقدم تكية مولوية في إسطنبول وفيها حفلات السِّما"),
    "Cemberlitas Hamami": ("1584 tarihli Mimar Sinan Türk hamamı", "حمام تركي من تصميم سنان يعود إلى عام 1584"),
    "Kilic Ali Pasa Hamami": ("Birinci sınıf hizmet sunan restore edilmiş Sinan hamamı", "حمام مرمَّم من تصميم سنان بخدمة راقية"),
    "Ataturk Cultural Center (AKM)": ("Taksim Meydanı'nda ana opera, bale ve konser salonu", "المسرح الرئيسي للأوبرا والباليه والحفلات في ميدان تقسيم"),
    "Sureyya Opera House": ("Bahariye Caddesi'nde 1927 tarihli opera binası", "دار أوبرا من عام 1927 في شارع باهارية"),
    "Tupras Stadium": ("Boğaz kıyısında Beşiktaş JK stadyumu", "ملعب فريق بشكتاش على البوسفور"),
    "Istanbul Aquarium": ("Yağmur ormanı bölümlü büyük tematik akvaryum", "حوض أسماك كبير بتصميم موضوعي وقسم للغابات المطيرة"),
    "Bosphorus Short Tour (Sehir Hatlari)": ("Eminönü–Üsküdar–Ortaköy belediye vapuru turu", "جولة بعبّارة البلدية من أمينونو إلى أسكودار وأورتاكوي"),
    "Princes Islands Ferry Trip": ("Yürüyüş ve bisiklet için Büyükada'ya vapurla günübirlik gezi", "رحلة يوم بالعبّارة إلى بيوك أدا للمشي وركوب الدراجات"),
    "Kaleici Old Town": ("Osmanlı evleri, dar sokakları ve eski limanıyla surlarla çevrili eski şehir", "مدينة قديمة محاطة بالأسوار فيها بيوت عثمانية وأزقة والميناء القديم"),
    "Hadrian's Gate": ("Eski şehrin girişinde Roma dönemi üç kemerli kapı", "بوابة رومانية بثلاثة أقواس عند مدخل المدينة القديمة"),
    "Yivli Minaret": ("Antalya'nın simgesi, Selçuklu dönemi yivli minare", "مئذنة سلجوقية مخددة، رمز أنطاليا"),
    "Hidirlik Tower": ("Uçurum üzerinde deniz manzaralı Roma kulesi", "برج روماني على الجرف يطل على البحر"),
    "Antalya Museum": ("Perge ve Side heykelleriyle arkeoloji müzesi", "متحف آثار فيه تماثيل من برغة وسيدا"),
    "Karaalioglu Park": ("Toros Dağları'nın gün batımı manzaralı uçurum üstü park", "حديقة على الجرف بإطلالة غروب على جبال طوروس"),
    "Antalya Old Harbour": ("Falezlerin altında kafeleri ve tekneleriyle küçük marina", "مرسى صغير تحت الجروف فيه مقاهٍ وقوارب"),
    "Lower Duden Waterfall": ("Lara kıyısında denize dökülen şelale", "شلال يصب في البحر على ساحل لارا"),
    "Konyaalti Beach": ("Dağ manzaralı uzun çakıl plajı", "شاطئ حصوي طويل تحيط به الجبال"),
    "Perge Ancient City": ("Stadyumu ve sütunlu caddesiyle Roma kenti", "مدينة رومانية فيها ملعب وشارع مرصوف بالأعمدة"),
    "Old Harbour Boat Tour": ("Eski limandan falezler ve şelaleler boyunca tekne gezisi", "رحلة بالقارب من الميناء القديم على امتداد الجروف والشلالات"),
    "Mermerli Restaurant": ("Eski liman terasında deniz manzaralı restoran", "مطعم على شرفة الميناء القديم بإطلالة على البحر"),
    "Parlak Restaurant": ("Eski şehirde bir avluda ızgara tavuk ve et", "دجاج ولحوم مشوية في فناء داخل المدينة القديمة"),
    "7 Mehmet Restaurant": ("Atatürk Kültür Parkı'nda geniş Türk ve deniz ürünleri restoranı", "مطعم كبير للأطباق التركية والمأكولات البحرية في حديقة أتاتورك الثقافية"),
    "Vanilla Restaurant": ("Eski şehirde modern uluslararası ve Türk yemekleri", "أطباق عالمية وتركية حديثة في المدينة القديمة"),
    "Balikci Meyhanesi Kaleici": ("Eski liman yakınında balık ve meze restoranı", "مطعم أسماك ومقبلات قرب الميناء القديم"),
    "Grand Friends Fish and Steak": ("Vejetaryen seçeneklerle deniz ürünleri ve biftek", "مأكولات بحرية وستيك مع خيارات نباتية"),
    "Konyaalti Balikcisi": ("Konyaaltı plajı yakınında deniz ürünleri restoranı", "مطعم مأكولات بحرية قرب شاطئ كونيالتي"),
    "Hasan Antalya Restaurant": ("Zincirli Han avlusunda Türk yemekleri", "أطباق تركية في فناء خان زنجيرلي"),
    "Seraser Fine Dining": ("Restore edilmiş bir Kaleiçi konağında lüks akşam yemeği", "عشاء راقٍ في قصر مرمَّم في كاليتشي"),
}


def describe(stop):
    """Description of a place in the current language (English if there is none)."""
    pair = DESCRIPTIONS.get(stop.get("name"))
    language = current_language()
    if pair and language == "tr":
        return pair[0]
    if pair and language == "ar":
        return pair[1]
    return stop.get("description", "")
