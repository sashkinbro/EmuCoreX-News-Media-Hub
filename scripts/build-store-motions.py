#!/usr/bin/env python3
"""EmuCore Store: in-game menu open/close animations (kind "motion").

An animation is pure data (motion.json); the previews are computed from that data with the same maths the app
uses (EmuCoreX ui/emulation/GameMenuMotionTransitions.kt): a slide by a fraction of the menu layer, a scale about
its centre and a fade, timed by Compose tweens (FastOutSlowIn, LinearOutSlowIn, FastOutLinearIn, linear) or a
spring (dampingRatio = 1 - bounce, stiffness = 200 * (320 / durationMs)^2). The fade runs 0.72 x the duration
(0.5 x for springs) with FastOutSlowIn.

Writes (idempotent, deterministic; the listing.json files and categories.json come from the data in this script):
  store/motion/categories.json
  store/motion/src/<id>/listing.json
  store/motion/dist/<id>/item.ecxmotion    deterministic flat ZIP containing only motion.json
  store/motion/dist/<id>/cover.webp        640x360: four frames of the opening, timed by the real curve
  store/motion/dist/<id>/gallery-1.webp    1280x720: film strips, opening on top and closing below (t = 0..100%)
  store/motion/dist/<id>/gallery-2.webp    1280x720: onion-skin of the opening path with the timing curves
  store/motion/dist/<id>/build.json        {"sourceSha256": hash(listing + this script)}

  python scripts/build-store-motions.py                 # build everything that changed
  python scripts/build-store-motions.py --force         # rebuild all
  python scripts/build-store-motions.py --only a,b      # selected ids
  python scripts/build-store-motions.py --sheet out.png # also write a contact sheet of covers
  python scripts/build-store-motions.py --retranslate   # overwrite stored translations with the built-in ones
"""
import argparse
import hashlib
import io
import json
import math
import random
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HUB = Path(__file__).resolve().parents[1]
ROOT = HUB / "store" / "motion"
PUBLISHED = "2026-12-17T12:00:00Z"
LOCALES = ["en", "ar", "cs", "de", "es", "fa", "fr", "hi", "id", "it", "ja", "ko", "pl", "pt", "ru", "tr", "uk", "zh"]
PACKAGE_VERSION = 1
MAX_PACKAGE = 16 * 1024
F32 = np.float32
FROMS = ("side", "opposite", "top", "bottom", "none")
EASINGS = ("standard", "decelerate", "accelerate", "linear", "spring")


def part(frm="side", distance=1.0, fade=True, scale=1.0, ms=170, easing="standard", bounce=0.0):
    return {"from": frm, "distance": distance, "fade": fade, "scale": scale, "durationMs": ms, "easing": easing, "bounce": bounce}


# ----------------------------------------------------------------------------- catalogue data
# Built-ins in the app: slide, fade, zoom (.88), rise (bottom .14), drop (top .14), spring (side, .35), instant.
# Every Store animation has its own character: direction, scale, easing and duration all differ.
# id, enter, exit, category, Pro, accent, featured
MOTIONS = [
    ("motion-swoop", part("opposite", 0.55, True, 0.96, 300, "decelerate"), part("opposite", 0.35, True, 0.98, 170, "accelerate"), "playful", False, "#FF8A65", False),
    ("motion-rocket", part("side", 1.0, False, 1.0, 230, "accelerate"), part("side", 1.0, False, 1.0, 280, "decelerate"), "playful", False, "#FFB74D", False),
    ("motion-float-up", part("bottom", 0.45, True, 0.9, 380, "decelerate"), part("bottom", 0.2, True, 0.95, 170, "accelerate"), "subtle", False, "#81C784", False),
    ("motion-drift", part("side", 0.3, True, 0.98, 460, "decelerate"), part("side", 0.15, True, 1.0, 280, "linear"), "subtle", False, "#4DD0E1", False),
    ("motion-curtain", part("top", 1.0, False, 1.0, 360, "decelerate"), part("top", 1.0, False, 1.0, 240, "accelerate"), "cinematic", False, "#E57373", False),
    ("motion-elastic", part("side", 1.0, True, 1.0, 380, "spring", 0.6), part("side", 1.0, True, 1.0, 140, "accelerate"), "playful", True, "#FFD54F", True),
    ("motion-pop", part("none", 0.0, True, 0.6, 300, "spring", 0.5), part("none", 0.0, True, 0.8, 120, "accelerate"), "playful", True, "#F06292", False),
    ("motion-trampoline", part("bottom", 1.0, False, 1.0, 440, "spring", 0.5), part("bottom", 1.0, False, 1.0, 180, "accelerate"), "playful", True, "#AED581", False),
    ("motion-cinematic", part("none", 0.0, True, 1.1, 560, "decelerate"), part("none", 0.0, True, 1.1, 380, "standard"), "cinematic", True, "#FFCA28", False),
    ("motion-punch", part("none", 0.0, False, 1.25, 150, "accelerate"), part("none", 0.0, True, 0.8, 110, "accelerate"), "cinematic", True, "#FF5252", False),
    ("motion-dive", part("top", 0.3, True, 1.15, 300, "decelerate"), part("bottom", 0.25, True, 0.9, 200, "accelerate"), "cinematic", True, "#29B6F6", False),
]

CATEGORIES = ["subtle", "playful", "cinematic"]
CAT_LABELS = {
    "subtle": dict(en="Subtle", ar="هادئة", cs="Nenápadné", de="Dezent", es="Sutiles", fa="ملایم", fr="Discrètes", hi="सूक्ष्म", id="Halus", it="Discrete", ja="控えめ", ko="은은함", pl="Subtelne", pt="Sutis", ru="Сдержанные", tr="Sade", uk="Стримані", zh="低调"),
    "playful": dict(en="Playful", ar="مرحة", cs="Hravé", de="Verspielt", es="Divertidas", fa="بازیگوش", fr="Ludiques", hi="चंचल", id="Ceria", it="Giocose", ja="ポップ", ko="발랄함", pl="Zabawne", pt="Divertidas", ru="Игривые", tr="Eğlenceli", uk="Грайливі", zh="趣味"),
    "cinematic": dict(en="Cinematic", ar="سينمائية", cs="Filmové", de="Filmisch", es="Cinematográficas", fa="سینمایی", fr="Cinéma", hi="सिनेमाई", id="Sinematik", it="Cinematografiche", ja="シネマティック", ko="시네마틱", pl="Filmowe", pt="Cinematográficas", ru="Кино", tr="Sinematik", uk="Кіно", zh="电影感"),
}
SCENE_KIND = {"subtle": "dusk", "playful": "pixel", "cinematic": "city"}

TEXT = {
    "motion-swoop": {
        "en": ("Swoop", "The menu swoops in from the far side of the screen and fades into place."),
        "ar": ("انقضاض", "تنقض القائمة من الجهة المقابلة للشاشة وتظهر تدريجياً في مكانها."),
        "cs": ("Přelet", "Nabídka přiletí z protější strany obrazovky a plynule se usadí na místo."),
        "de": ("Schwung", "Das Menü schwingt von der gegenüberliegenden Bildschirmseite herein und blendet sich an seinen Platz."),
        "es": ("Vuelo", "El menú entra en picado desde el otro lado de la pantalla y aparece en su sitio con un fundido."),
        "fa": ("پرواز", "منو از سمت مقابل صفحه پروازکنان وارد می‌شود و با محوشدنی نرم سر جایش می‌نشیند."),
        "fr": ("Envolée", "Le menu fond depuis l'autre côté de l'écran et se pose en douceur à sa place."),
        "hi": ("झपट्टा", "मेनू स्क्रीन के दूसरे छोर से झपटकर आता है और धीरे से अपनी जगह उभरता है।"),
        "id": ("Sambar", "Menu melesat dari sisi seberang layar lalu memudar masuk ke tempatnya."),
        "it": ("Planata", "Il menu plana dal lato opposto dello schermo e compare al suo posto in dissolvenza."),
        "ja": ("スウープ", "メニューが画面の反対側から舞い込み、フェードしながら定位置に収まります。"),
        "ko": ("스우프", "메뉴가 화면 반대편에서 날아들어 서서히 제자리에 나타납니다."),
        "pl": ("Przelot", "Menu nadlatuje z przeciwnej strony ekranu i płynnie pojawia się na swoim miejscu."),
        "pt": ("Rasante", "O menu chega num rasante do outro lado da tela e surge no lugar com um esmaecer."),
        "ru": ("Взмах", "Меню влетает с противоположной стороны экрана и плавно проявляется на своём месте."),
        "tr": ("Süzülüş", "Menü ekranın karşı tarafından süzülerek gelir ve yavaşça yerine oturur."),
        "uk": ("Змах", "Меню залітає з протилежного боку екрана й плавно проявляється на своєму місці."),
        "zh": ("掠入", "菜单从屏幕另一侧掠过而来，渐显落位。"),
    },
    "motion-rocket": {
        "en": ("Rocket", "Launches in from the edge, speeding up all the way, then drifts out slowly when closing."),
        "ar": ("صاروخ", "تنطلق القائمة من الحافة متسارعة طوال الطريق، ثم تنجرف ببطء عند الإغلاق."),
        "cs": ("Raketa", "Vystřelí od okraje a celou cestu zrychluje, při zavření pak pomalu odpluje."),
        "de": ("Rakete", "Schießt vom Rand herein und wird dabei immer schneller; beim Schließen gleitet es langsam hinaus."),
        "es": ("Cohete", "Despega desde el borde acelerando todo el camino y, al cerrarse, se aleja despacio."),
        "fa": ("موشک", "از لبه با سرعتی فزاینده وارد می‌شود و هنگام بسته‌شدن آرام بیرون می‌رود."),
        "fr": ("Fusée", "Surgit du bord en accélérant jusqu'au bout, puis repart lentement à la fermeture."),
        "hi": ("रॉकेट", "किनारे से लगातार रफ़्तार पकड़ते हुए आता है और बंद होते समय धीरे-धीरे बाहर सरकता है।"),
        "id": ("Roket", "Meluncur dari tepi dengan kecepatan terus bertambah, lalu melayang keluar perlahan saat ditutup."),
        "it": ("Razzo", "Parte dal bordo accelerando fino in fondo e, alla chiusura, si allontana lentamente."),
        "ja": ("ロケット", "端から加速し続けながら飛び込み、閉じるときはゆっくり流れ出ます。"),
        "ko": ("로켓", "가장자리에서 점점 빨라지며 들어오고, 닫을 때는 천천히 빠져나갑니다."),
        "pl": ("Rakieta", "Wystrzeliwuje od krawędzi, przyspieszając do samego końca, a przy zamykaniu powoli odpływa."),
        "pt": ("Foguete", "Dispara da borda acelerando o caminho todo e, ao fechar, sai devagar."),
        "ru": ("Ракета", "Влетает от края, разгоняясь до самого конца, а при закрытии медленно уплывает."),
        "tr": ("Roket", "Kenardan sürekli hızlanarak fırlar, kapanırken yavaşça süzülüp gider."),
        "uk": ("Ракета", "Влітає від краю, розганяючись до самого кінця, а під час закриття повільно відпливає."),
        "zh": ("火箭", "从边缘一路加速冲入，关闭时再缓缓滑出。"),
    },
    "motion-float-up": {
        "en": ("Float Up", "The menu floats up from well below while gently growing into view."),
        "ar": ("طفو", "تطفو القائمة من أسفل بعيد وهي تكبر بلطف حتى تظهر."),
        "cs": ("Vznášení", "Nabídka vyplouvá zhluboka zespodu a přitom se jemně zvětšuje."),
        "de": ("Aufschweben", "Das Menü schwebt von weit unten herauf und wächst dabei sanft ins Bild."),
        "es": ("Flotar", "El menú flota desde bastante abajo mientras crece suavemente hasta aparecer."),
        "fa": ("شناور", "منو از پایین‌دست شناور بالا می‌آید و آرام‌آرام بزرگ می‌شود تا نمایان شود."),
        "fr": ("Flottement", "Le menu remonte en flottant depuis le bas tout en grandissant doucement."),
        "hi": ("ऊपर तैरना", "मेनू काफ़ी नीचे से तैरता हुआ ऊपर आता है और धीरे-धीरे बड़ा होकर दिखता है।"),
        "id": ("Mengapung", "Menu mengapung naik dari jauh di bawah sambil perlahan membesar."),
        "it": ("Fluttuare", "Il menu sale fluttuando dal basso mentre cresce dolcemente."),
        "ja": ("フロートアップ", "メニューが下の方からふわりと浮かび上がり、やさしく大きくなって現れます。"),
        "ko": ("플로트 업", "메뉴가 한참 아래에서 둥실 떠오르며 부드럽게 커집니다."),
        "pl": ("Wypłynięcie", "Menu wypływa z dołu ekranu, łagodnie się przy tym powiększając."),
        "pt": ("Flutuar", "O menu flutua de bem de baixo enquanto cresce suavemente."),
        "ru": ("Всплытие", "Меню всплывает издалека снизу, плавно увеличиваясь."),
        "tr": ("Yükseliş", "Menü epey aşağıdan süzülerek yükselir ve yavaşça büyüyerek belirir."),
        "uk": ("Спливання", "Меню спливає здалеку знизу, плавно збільшуючись."),
        "zh": ("浮升", "菜单从较远的下方缓缓浮起，同时轻柔放大显现。"),
    },
    "motion-drift": {
        "en": ("Drift", "A slow, short drift from the edge that feels calm and weightless."),
        "ar": ("انجراف", "انجراف بطيء وقصير من الحافة يبدو هادئاً وخفيفاً كأنه بلا وزن."),
        "cs": ("Unášení", "Pomalé, krátké připlutí od okraje, klidné a jakoby bez tíže."),
        "de": ("Treiben", "Ein langsames, kurzes Hereintreiben vom Rand, ruhig und schwerelos."),
        "es": ("Deriva", "Una deriva lenta y corta desde el borde, tranquila y casi ingrávida."),
        "fa": ("رانش", "رانشی آهسته و کوتاه از لبه که آرام و بی‌وزن به نظر می‌رسد."),
        "fr": ("Dérive", "Une dérive lente et courte depuis le bord, calme et comme en apesanteur."),
        "hi": ("बहाव", "किनारे से धीमा, छोटा बहाव, जो शांत और भारहीन लगता है।"),
        "id": ("Hanyut", "Hanyut pelan dan singkat dari tepi yang terasa tenang dan ringan tanpa bobot."),
        "it": ("Deriva", "Una deriva lenta e breve dal bordo, calma e quasi senza peso."),
        "ja": ("ドリフト", "端からゆっくり少しだけ漂うように入る、穏やかで重さを感じない動き。"),
        "ko": ("드리프트", "가장자리에서 천천히 살짝 흘러 들어오는, 차분하고 가벼운 움직임."),
        "pl": ("Dryf", "Powolny, krótki dryf od krawędzi — spokojny i jakby nieważki."),
        "pt": ("Deriva", "Uma deriva lenta e curta a partir da borda, calma e quase sem peso."),
        "ru": ("Дрейф", "Медленный короткий сдвиг от края — спокойный и словно невесомый."),
        "tr": ("Sürüklenme", "Kenardan yavaş ve kısa bir sürüklenme; sakin ve ağırlıksız hissettirir."),
        "uk": ("Дрейф", "Повільний короткий зсув від краю — спокійний і ніби невагомий."),
        "zh": ("漂移", "从边缘缓慢漂入一小段，平静而轻盈。"),
    },
    "motion-curtain": {
        "en": ("Curtain", "The whole menu drops from the top like a curtain and lifts back up to close."),
        "ar": ("ستارة", "تنسدل القائمة كاملة من الأعلى كالستارة وترتفع مجدداً عند الإغلاق."),
        "cs": ("Opona", "Celá nabídka sjede shora jako opona a při zavření se zase zvedne."),
        "de": ("Vorhang", "Das ganze Menü fällt wie ein Vorhang von oben herab und hebt sich zum Schließen wieder."),
        "es": ("Telón", "El menú entero baja desde arriba como un telón y vuelve a subir al cerrarse."),
        "fa": ("پرده", "کل منو مثل پرده از بالا پایین می‌آید و برای بسته‌شدن دوباره بالا می‌رود."),
        "fr": ("Rideau", "Tout le menu descend d'en haut comme un rideau et remonte pour se fermer."),
        "hi": ("पर्दा", "पूरा मेनू पर्दे की तरह ऊपर से गिरता है और बंद होते समय वापस ऊपर उठ जाता है।"),
        "id": ("Tirai", "Seluruh menu turun dari atas seperti tirai dan naik kembali saat ditutup."),
        "it": ("Sipario", "L'intero menu scende dall'alto come un sipario e risale per chiudersi."),
        "ja": ("カーテン", "メニュー全体が幕のように上から降り、閉じるときは上へ戻ります。"),
        "ko": ("커튼", "메뉴 전체가 커튼처럼 위에서 내려오고, 닫을 때 다시 올라갑니다."),
        "pl": ("Kurtyna", "Całe menu opada z góry jak kurtyna i unosi się z powrotem przy zamykaniu."),
        "pt": ("Cortina", "O menu inteiro desce do topo como uma cortina e sobe de volta ao fechar."),
        "ru": ("Занавес", "Всё меню опускается сверху, как занавес, и поднимается обратно при закрытии."),
        "tr": ("Perde", "Menünün tamamı perde gibi yukarıdan iner, kapanırken yeniden yukarı çekilir."),
        "uk": ("Завіса", "Усе меню опускається згори, мов завіса, і піднімається назад під час закриття."),
        "zh": ("幕布", "整个菜单如幕布般从顶部落下，关闭时再收回上方。"),
    },
    "motion-elastic": {
        "en": ("Elastic", "Slides in from the edge and wobbles past its spot like a stretched rubber band."),
        "ar": ("مطاطي", "تنزلق القائمة من الحافة وتتأرجح متجاوزةً مكانها كشريط مطاطي مشدود."),
        "cs": ("Pružina", "Vyjede od okraje a zhoupne se za své místo jako napnutá gumička."),
        "de": ("Elastisch", "Gleitet vom Rand herein und federt wie ein gespanntes Gummiband über seinen Platz hinaus."),
        "es": ("Elástico", "Entra desde el borde y se pasa de su sitio oscilando como una goma estirada."),
        "fa": ("کشسان", "از لبه وارد می‌شود و مثل کش کشیده‌شده از جایش رد می‌شود و تاب می‌خورد."),
        "fr": ("Élastique", "Glisse depuis le bord et dépasse sa place en oscillant comme un élastique tendu."),
        "hi": ("लचीला", "किनारे से सरककर आता है और खिंचे रबर बैंड की तरह अपनी जगह से आगे झूलता है।"),
        "id": ("Elastis", "Meluncur dari tepi dan bergoyang melewati tempatnya seperti karet yang ditarik."),
        "it": ("Elastico", "Scorre dal bordo e oscilla oltre la sua posizione come un elastico teso."),
        "ja": ("エラスティック", "端からスライドし、張ったゴムのように定位置を越えて揺れます。"),
        "ko": ("일래스틱", "가장자리에서 밀려 들어와 당긴 고무줄처럼 제자리를 지나쳐 출렁입니다."),
        "pl": ("Sprężystość", "Wysuwa się od krawędzi i przeskakuje swoje miejsce, kołysząc się jak napięta gumka."),
        "pt": ("Elástico", "Desliza da borda e passa do ponto oscilando como um elástico esticado."),
        "ru": ("Резинка", "Выезжает от края и пружинит за своё место, словно натянутая резинка."),
        "tr": ("Esnek", "Kenardan kayarak gelir ve gerilmiş bir lastik gibi yerini aşıp salınır."),
        "uk": ("Гумка", "Виїжджає від краю й пружинно стає на місце, наче натягнута гумка."),
        "zh": ("弹力", "从边缘滑入，像拉紧的橡皮筋般越过原位来回晃动。"),
    },
    "motion-pop": {
        "en": ("Pop", "Pops out of the centre with a bouncy overshoot and shrinks away to close."),
        "ar": ("فرقعة", "تقفز القائمة من المنتصف بارتداد نابض ثم تنكمش عند الإغلاق."),
        "cs": ("Puk", "Vyskočí ze středu s pružným přestřelením a při zavření se zase scvrkne."),
        "de": ("Plopp", "Ploppt federnd aus der Mitte auf und schrumpft zum Schließen wieder zusammen."),
        "es": ("Pop", "Surge desde el centro con un rebote elástico y se encoge al cerrarse."),
        "fa": ("پاپ", "با جهشی فنری از مرکز بیرون می‌پرد و هنگام بسته‌شدن کوچک می‌شود."),
        "fr": ("Pop", "Surgit du centre avec un rebond élastique puis rétrécit pour se fermer."),
        "hi": ("पॉप", "उछलते ओवरशूट के साथ बीच से उभरता है और बंद होते समय सिकुड़ जाता है।"),
        "id": ("Letup", "Melompat dari tengah dengan pantulan kenyal dan mengecil saat ditutup."),
        "it": ("Pop", "Spunta dal centro con un rimbalzo elastico e si rimpicciolisce per chiudersi."),
        "ja": ("ポップ", "中央から弾むように飛び出し、閉じるときは縮んで消えます。"),
        "ko": ("팝", "가운데에서 통통 튀며 튀어나오고, 닫을 때는 작아지며 사라집니다."),
        "pl": ("Pyk", "Wyskakuje ze środka ze sprężystym odbiciem i kurczy się przy zamykaniu."),
        "pt": ("Pop", "Salta do centro com um quique elástico e encolhe ao fechar."),
        "ru": ("Хлоп", "Выпрыгивает из центра с упругим отскоком и сжимается при закрытии."),
        "tr": ("Pıt", "Ortadan zıplayarak fırlar, kapanırken küçülerek kaybolur."),
        "uk": ("Хлоп", "Вистрибує з центру з пружним відскоком і стискається під час закриття."),
        "zh": ("弹出", "从中心弹跳而出并略微过冲，关闭时缩小消失。"),
    },
    "motion-trampoline": {
        "en": ("Trampoline", "Springs up from the bottom of the screen and bounces before it settles."),
        "ar": ("ترامبولين", "تقفز القائمة من أسفل الشاشة وترتد قبل أن تستقر."),
        "cs": ("Trampolína", "Vyskočí ze spodní části obrazovky a odpruží, než se usadí."),
        "de": ("Trampolin", "Federt vom unteren Bildschirmrand herauf und hüpft nach, bevor es zur Ruhe kommt."),
        "es": ("Trampolín", "Salta desde la parte inferior de la pantalla y rebota antes de asentarse."),
        "fa": ("ترامپولین", "از پایین صفحه بالا می‌جهد و پیش از آرام‌گرفتن بالا و پایین می‌پرد."),
        "fr": ("Trampoline", "Bondit depuis le bas de l'écran et rebondit avant de se stabiliser."),
        "hi": ("ट्रैम्पोलिन", "स्क्रीन के नीचे से उछलकर आता है और टिकने से पहले उछलता है।"),
        "id": ("Trampolin", "Melenting dari bawah layar dan memantul sebelum diam di tempatnya."),
        "it": ("Trampolino", "Balza su dal fondo dello schermo e rimbalza prima di fermarsi."),
        "ja": ("トランポリン", "画面の下から跳ね上がり、弾んでから落ち着きます。"),
        "ko": ("트램펄린", "화면 아래에서 튀어 올라 통통 튄 뒤 자리 잡습니다."),
        "pl": ("Trampolina", "Wyskakuje z dołu ekranu i odbija się, zanim się uspokoi."),
        "pt": ("Trampolim", "Salta da parte de baixo da tela e quica antes de se acomodar."),
        "ru": ("Батут", "Подпрыгивает снизу экрана и пружинит, прежде чем замереть."),
        "tr": ("Trambolin", "Ekranın altından fırlar ve yerine oturmadan önce seker."),
        "uk": ("Батут", "Підстрибує знизу екрана й пружинить, перш ніж завмерти."),
        "zh": ("蹦床", "从屏幕底部弹起，回弹几下后才停稳。"),
    },
    "motion-cinematic": {
        "en": ("Cinematic", "A slow, dramatic fade in from slightly larger, like a film title card."),
        "ar": ("سينمائي", "ظهور بطيء ومثير من حجم أكبر قليلاً، كبطاقة عنوان في فيلم."),
        "cs": ("Filmový", "Pomalé, dramatické prolnutí z mírně většího měřítka jako filmový titulek."),
        "de": ("Filmreif", "Ein langsames, dramatisches Einblenden aus leicht größerem Maßstab wie eine Filmtitelkarte."),
        "es": ("Cinemático", "Un fundido lento y dramático desde un tamaño algo mayor, como un rótulo de película."),
        "fa": ("سینمایی", "ظاهرشدنی آهسته و نمایشی از اندازه‌ای کمی بزرگ‌تر، مثل تیتراژ فیلم."),
        "fr": ("Cinématique", "Un fondu lent et spectaculaire depuis une taille un peu plus grande, comme un carton de film."),
        "hi": ("सिनेमाई", "फ़िल्म के टाइटल कार्ड जैसा, थोड़े बड़े आकार से धीमा और नाटकीय फ़ेड-इन।"),
        "id": ("Sinematik", "Pudaran masuk yang lambat dan dramatis dari ukuran sedikit lebih besar, seperti kartu judul film."),
        "it": ("Cinematico", "Una dissolvenza lenta e scenografica da una scala un po' più grande, come un titolo di film."),
        "ja": ("シネマティック", "映画のタイトルカードのように、少し大きめからゆっくり劇的にフェードイン。"),
        "ko": ("시네마틱", "영화 타이틀 카드처럼 약간 큰 크기에서 천천히 극적으로 나타납니다."),
        "pl": ("Kinowy", "Powolne, dramatyczne pojawienie się z nieco większej skali, jak plansza tytułowa filmu."),
        "pt": ("Cinematográfico", "Um esmaecer lento e dramático a partir de um tamanho um pouco maior, como um letreiro de filme."),
        "ru": ("Кинематограф", "Медленное эффектное проявление с лёгкого увеличения, как титр в кино."),
        "tr": ("Sinematik", "Film jeneriği gibi, biraz büyükten başlayan yavaş ve dramatik bir beliriş."),
        "uk": ("Кінематограф", "Повільне ефектне проявлення з легкого збільшення, як титр у кіно."),
        "zh": ("电影感", "从略大的尺寸缓慢而富有戏剧性地淡入，宛如电影片头字幕。"),
    },
    "motion-punch": {
        "en": ("Punch", "Slams in from oversized to full size with a hard, punchy stop."),
        "ar": ("لكمة", "تندفع القائمة من حجم كبير إلى حجمها الكامل وتتوقف بضربة حاسمة."),
        "cs": ("Úder", "Vrazí dovnitř z nadměrné velikosti na plnou a zastaví se tvrdým úderem."),
        "de": ("Wumms", "Knallt aus Übergröße auf volle Größe herein und stoppt hart und kraftvoll."),
        "es": ("Puñetazo", "Irrumpe desde un tamaño enorme hasta su tamaño real con una parada seca y contundente."),
        "fa": ("ضربه", "از اندازه‌ای بزرگ‌تر با شدت به اندازه کامل می‌کوبد و محکم می‌ایستد."),
        "fr": ("Impact", "Débarque en force d'une taille surdimensionnée à sa taille normale et s'arrête net."),
        "hi": ("पंच", "बड़े आकार से पूरे आकार में ज़ोर से आता है और झटके के साथ रुक जाता है।"),
        "id": ("Hantam", "Menghantam masuk dari ukuran besar ke ukuran penuh dan berhenti dengan tegas."),
        "it": ("Pugno", "Irrompe da una dimensione maggiorata a quella piena con un arresto secco e deciso."),
        "ja": ("パンチ", "大きなサイズから原寸へ叩きつけるように入り、ピタッと止まります。"),
        "ko": ("펀치", "큰 크기에서 원래 크기로 쾅 하고 들어와 단단히 멈춥니다."),
        "pl": ("Cios", "Wpada z przesadnie dużego rozmiaru do pełnego i zatrzymuje się twardo, z impetem."),
        "pt": ("Soco", "Entra com tudo de um tamanho exagerado ao normal e para de forma seca e marcante."),
        "ru": ("Удар", "Влетает с увеличенного размера до нормального и резко, мощно останавливается."),
        "tr": ("Yumruk", "Büyük boyuttan tam boyuta çarparak gelir ve sert, güçlü bir şekilde durur."),
        "uk": ("Удар", "Влітає зі збільшеного розміру до звичайного й різко, потужно зупиняється."),
        "zh": ("重拳", "从放大状态猛然砸回原尺寸，干脆有力地定住。"),
    },
    "motion-dive": {
        "en": ("Dive", "Dives in from above toward you, then sinks away below when closing."),
        "ar": ("غطس", "تغطس القائمة من الأعلى نحوك، ثم تهبط إلى الأسفل عند الإغلاق."),
        "cs": ("Ponor", "Vrhne se k vám shora a při zavření se ponoří dolů."),
        "de": ("Sturzflug", "Stürzt von oben auf dich zu und versinkt beim Schließen nach unten."),
        "es": ("Picado", "Se lanza desde arriba hacia ti y se hunde hacia abajo al cerrarse."),
        "fa": ("شیرجه", "از بالا به سمت شما شیرجه می‌زند و هنگام بسته‌شدن به پایین فرو می‌رود."),
        "fr": ("Plongeon", "Plonge vers vous depuis le haut, puis s'enfonce vers le bas à la fermeture."),
        "hi": ("गोता", "ऊपर से आपकी ओर गोता लगाता है और बंद होते समय नीचे डूब जाता है।"),
        "id": ("Menukik", "Menukik dari atas ke arah Anda, lalu tenggelam ke bawah saat ditutup."),
        "it": ("Tuffo", "Si tuffa dall'alto verso di te e sprofonda verso il basso quando si chiude."),
        "ja": ("ダイブ", "上からこちらへ飛び込み、閉じるときは下へ沈んでいきます。"),
        "ko": ("다이브", "위에서 나를 향해 뛰어들고, 닫을 때는 아래로 가라앉습니다."),
        "pl": ("Nurkowanie", "Nurkuje z góry w twoją stronę, a przy zamykaniu opada w dół."),
        "pt": ("Mergulho", "Mergulha de cima em sua direção e afunda para baixo ao fechar."),
        "ru": ("Пике", "Пикирует сверху прямо на тебя, а при закрытии уходит вниз."),
        "tr": ("Dalış", "Yukarıdan size doğru dalar, kapanırken aşağıya doğru batar."),
        "uk": ("Піке", "Пікірує згори просто на тебе, а під час закриття йде вниз."),
        "zh": ("俯冲", "从上方朝你俯冲而来，关闭时向下沉去。"),
    },
}


# ----------------------------------------------------------------------------- motion maths (mirrors the app)
EASE = {"standard": (0.4, 0.0, 0.2, 1.0), "decelerate": (0.0, 0.0, 0.2, 1.0), "accelerate": (0.4, 0.0, 1.0, 1.0)}


def cubic(x1, y1, x2, y2, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(60):
        s = (lo + hi) / 2
        bx = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3
        if bx < x:
            lo = s
        else:
            hi = s
    s = (lo + hi) / 2
    return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3


def ease(name, x):
    if name == "linear":
        return min(1.0, max(0.0, x))
    return cubic(*EASE[name], x)


_springs = {}


def spring_track(pt):
    """Simulated Compose spring from 0 to 1: (times ms, values, settle time ms)."""
    key = (pt["durationMs"], pt["bounce"])
    if key in _springs:
        return _springs[key]
    k = min(10000.0, max(50.0, 200.0 * (320.0 / max(pt["durationMs"], 80)) ** 2))
    z = min(1.0, max(0.2, 1.0 - pt["bounce"]))
    c = 2 * z * math.sqrt(k)
    x, v, dt = 0.0, 0.0, 0.0005
    ts, xs, settle = [0.0], [0.0], None
    t = 0.0
    while t < 3.0:
        for _ in range(2):
            a = -k * (x - 1) - c * v
            v += a * dt
            x += v * dt
            t += dt
        ts.append(t * 1000)
        xs.append(x)
        if settle is None and abs(x - 1) < 0.003 and abs(v) < 0.05:
            settle = t * 1000
            break
    _springs[key] = (np.array(ts), np.array(xs), settle or t * 1000)
    return _springs[key]


def fade_ms(pt):
    if pt["easing"] == "spring":
        return max(60, round(pt["durationMs"] * 0.5))
    return max(1, round(pt["durationMs"] * 0.72))


def total_ms(pt):
    if pt["durationMs"] <= 0:
        return 0.0
    move = spring_track(pt)[2] if pt["easing"] == "spring" else pt["durationMs"]
    return max(move, fade_ms(pt) if pt["fade"] else 0)


def progress(pt, t):
    """Movement progress 0..1 (springs overshoot) at t ms."""
    if pt["durationMs"] <= 0:
        return 1.0
    if pt["easing"] == "spring":
        ts, xs, _ = spring_track(pt)
        return float(np.interp(t, ts, xs))
    return ease(pt["easing"], t / pt["durationMs"])


def state(pt, t, entering):
    """(dx, dy) as fractions of the layer, scale, alpha at t ms."""
    p = progress(pt, t)
    off = {"side": (1, 0), "opposite": (-1, 0), "top": (0, -1), "bottom": (0, 1), "none": (0, 0)}[pt["from"]]
    a = ease("standard", t / fade_ms(pt)) if pt["fade"] else 1.0
    k = (1 - p) if entering else p
    dx, dy = off[0] * pt["distance"] * k, off[1] * pt["distance"] * k
    if entering:
        return dx, dy, pt["scale"] + (1 - pt["scale"]) * p, a
    return dx, dy, 1 + (pt["scale"] - 1) * p, (1 - a) if pt["fade"] else 1.0


def cover_times(pt):
    """Four instants that show the character of an opening: three points along the move and the end."""
    T = total_ms(pt)
    grid = np.linspace(0, T, 600)
    moving = pt["from"] != "none" or pt["scale"] != 1.0
    q = np.array([progress(pt, t) if moving else ease("standard", t / fade_ms(pt)) for t in grid])
    picks = []
    for level in (0.18, 0.5, 0.82):
        idx = int(np.argmax(q >= level))
        picks.append(float(grid[idx]))
    if pt["easing"] == "spring" and q.max() > 1.02:
        picks[2] = float(grid[int(np.argmax(q))])
    return picks + [T]


# ----------------------------------------------------------------------------- preview art
# Mock game screens: one construction per scene kind (landscape, 8-bit platformer, race track, synthwave grid,
# deep space, night city), each with a few palettes. All procedural, darkened so the foreground reads.
_scenes = {}


class _BlendDraw:
    """ImageDraw on an RGBA image replaces pixels; this blends each shape over the image instead."""

    def __init__(self, img):
        self.img = img

    def __getattr__(self, name):
        def call(*a, **k):
            ov = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
            getattr(ImageDraw.Draw(ov), name)(*a, **k)
            self.img.alpha_composite(ov)
        return call


def bdraw(img):
    return ImageDraw.Draw(img, "RGBA") if img.mode == "RGB" else _BlendDraw(img)


def _mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def _vgrad(w, h, stops):
    t = np.linspace(0, 1, h, dtype=F32)
    cols = np.stack([np.interp(t, [s for s, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)
    return Image.fromarray(np.repeat(cols[:, None, :], w, 1).astype(np.uint8), "RGB")


def _scene_dusk(v, rnd):
    top, mid, sun = [((22, 18, 60), (255, 120, 90), (255, 220, 150)), ((14, 30, 40), (60, 150, 130), (230, 240, 190)),
                     ((16, 30, 62), (60, 160, 210), (250, 245, 220))][v % 3]
    Wd, Hd = 1280, 720
    im = _vgrad(Wd, Hd, [(0, top), (0.62, mid), (1, _mix(mid, (0, 0, 0), 0.5))])
    d = bdraw(im)
    sx, sy = int(Wd * (0.25 + 0.3 * rnd.random())), int(Hd * 0.42)
    for r, a in ((190, 30), (120, 55), (70, 255)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=sun + (a,))
    for layer in range(3):
        base = Hd * (0.52 + 0.1 * layer)
        pts, y = [(0, Hd)], base
        for x in range(0, Wd + 41, 40):
            y = min(base + 40, max(base - 90, y + rnd.uniform(-34, 34)))
            pts.append((x, y))
        pts.append((Wd, Hd))
        d.polygon(pts, fill=_mix(top, (0, 0, 0), 0.25 + layer * 0.22) + (255,))
    return im.filter(ImageFilter.GaussianBlur(7))


def _scene_pixel(v, rnd):
    sky, hill, ground, brick = [((92, 148, 252), (60, 160, 90), (200, 120, 60), (150, 80, 40)),
                                ((40, 36, 90), (70, 60, 140), (90, 90, 110), (60, 60, 80)),
                                ((250, 170, 110), (180, 110, 70), (120, 160, 70), (90, 60, 40))][v % 3]
    lw, lh = 320, 180
    im = Image.new("RGB", (lw, lh), sky)
    d = ImageDraw.Draw(im)
    for i, k in enumerate((0.0, 0.12, 0.24)):
        d.rectangle([0, i * 22, lw, i * 22 + 21], fill=_mix(sky, (255, 255, 255), k))
    for cx in (40, 150, 250):
        cy = rnd.randrange(18, 50)
        for dx, dy, w in ((0, 4, 24), (6, 0, 12), (14, 2, 10)):
            d.rectangle([cx + dx, cy + dy, cx + dx + w, cy + dy + 6], fill=(255, 255, 255))
    x = 0
    while x < lw:
        w, h = rnd.choice([24, 32, 40]), rnd.choice([28, 36, 48, 56])
        for step in range(0, w // 2, 4):
            d.rectangle([x + step, 140 - h + step, x + w - step, 140], fill=_mix(hill, (0, 0, 0), 0.15 * (step % 8 == 0)))
        x += w - 4
    d.rectangle([0, 140, lw, lh], fill=ground)
    d.rectangle([0, 140, lw, 143], fill=_mix(hill, (255, 255, 255), 0.2))
    for y in range(148, lh, 8):
        off = 0 if (y // 8) % 2 else 8
        for bx in range(-off, lw, 16):
            d.rectangle([bx, y, bx + 14, y + 6], fill=brick)
    for px, py, n in ((70, 96, 5), (180, 80, 4), (250, 104, 3)):
        for k in range(n):
            d.rectangle([px + k * 8, py, px + k * 8 + 7, py + 7], fill=brick)
            d.rectangle([px + k * 8, py, px + k * 8 + 7, py + 1], fill=_mix(brick, (255, 255, 255), 0.3))
        for k in range(n - 1):
            d.rectangle([px + 3 + k * 8, py - 12, px + 6 + k * 8, py - 6], fill=(255, 215, 0))
    return im.resize((1280, 720), Image.NEAREST)


def _scene_road(v, rnd):
    sky, hills, grass, sun = [((20, 30, 70), (40, 50, 90), (20, 60, 40), (255, 190, 120)),
                              ((60, 20, 30), (80, 40, 50), (40, 50, 30), (255, 140, 90)),
                              ((10, 40, 60), (30, 70, 90), (30, 80, 60), (230, 240, 255))][v % 3]
    Wd, Hd, hz = 1280, 720, 330
    im = _vgrad(Wd, Hd, [(0, sky), (hz / Hd, _mix(sky, sun, 0.45)), (hz / Hd + 0.001, grass), (1, _mix(grass, (0, 0, 0), 0.4))])
    d = bdraw(im)
    d.ellipse([820, hz - 120, 980, hz + 40], fill=sun + (200,))
    pts, y = [(0, hz)], hz - 40
    for x in range(0, Wd + 41, 40):
        y = min(hz - 10, max(hz - 90, y + rnd.uniform(-20, 20)))
        pts.append((x, y))
    d.polygon(pts + [(Wd, hz)], fill=hills + (255,))
    vx = Wd * 0.5
    d.polygon([(vx - 14, hz), (vx + 14, hz), (Wd + 380, Hd), (-380, Hd)], fill=(34, 36, 42, 255))
    for k in range(14):
        t0, t1 = (k / 14) ** 2, ((k + 0.5) / 14) ** 2
        y0, y1 = hz + (Hd - hz) * t0, hz + (Hd - hz) * t1
        w0, w1 = 2 + 10 * t0, 2 + 10 * t1
        d.polygon([(vx - w0, y0), (vx + w0, y0), (vx + w1, y1), (vx - w1, y1)], fill=(235, 235, 220, 230))
        for side in (-1, 1):
            e0, e1 = vx + side * (14 + (Wd * 0.5 + 380 - 14) * t0), vx + side * (14 + (Wd * 0.5 + 380 - 14) * t1)
            col = (220, 40, 40, 255) if k % 2 else (240, 240, 240, 255)
            d.polygon([(e0, y0), (e0 + side * (3 + 40 * t0), y0), (e1 + side * (3 + 40 * t1), y1), (e1, y1)], fill=col)
    for k in range(1, 7):
        t = (k / 7) ** 2
        for side in (-1, 1):
            x = vx + side * (40 + (Wd * 0.75) * t)
            y = hz + (Hd - hz) * t
            hgt = 20 + 260 * t
            d.line([(x, y), (x, y - hgt)], fill=(60, 62, 70, 255), width=max(1, int(2 + 6 * t)))
            d.ellipse([x - 4 - 10 * t, y - hgt - 3 - 6 * t, x + 4 + 10 * t, y - hgt + 3 + 6 * t], fill=(255, 230, 160, 230))
    return im.filter(ImageFilter.GaussianBlur(2))


def _scene_synth(v, rnd):
    top, horizon, grid = [((10, 8, 40), (255, 80, 140), (60, 230, 255)), ((6, 14, 40), (255, 140, 60), (255, 70, 200)),
                          ((4, 20, 30), (60, 220, 200), (255, 220, 80))][v % 3]
    Wd, Hd, hz = 1280, 720, 400
    im = _vgrad(Wd, Hd, [(0, top), (hz / Hd, horizon), (hz / Hd + 0.001, (8, 6, 20)), (1, (14, 8, 30))])
    d = bdraw(im)
    cx, cy, r = 640, hz - 40, 170
    sun = Image.new("L", (Wd, Hd), 0)
    ImageDraw.Draw(sun).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    sd = ImageDraw.Draw(sun)
    for k in range(7):
        y = cy - 70 + k * 18
        sd.rectangle([0, y, Wd, y + 2 + k * 1.6], fill=0)
    sun_col = _vgrad(Wd, Hd, [(0, (255, 240, 140)), ((cy + r) / Hd, horizon), (1, horizon)])
    sd.rectangle([0, hz, Wd, Hd], fill=0)
    im.paste(sun_col, (0, 0), sun)
    pts, y = [(0, hz)], hz - 30
    for x in range(0, Wd + 41, 32):
        y = min(hz - 4, max(hz - 120, y + rnd.uniform(-30, 30)))
        pts.append((x, y))
    d.polygon(pts + [(Wd, hz)], fill=(12, 8, 30, 255))
    lines = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    for k in range(1, 16):
        y = hz + (Hd - hz) * (k / 15) ** 2
        ld.line([(0, y), (Wd, y)], fill=grid + (220,), width=2)
    for k in range(-14, 15):
        ld.line([(cx + k * 12, hz), (cx + k * 150, Hd)], fill=grid + (200,), width=2)
    glow = lines.filter(ImageFilter.GaussianBlur(6))
    im = im.convert("RGBA")
    im.alpha_composite(glow)
    im.alpha_composite(lines)
    return im.convert("RGB").filter(ImageFilter.GaussianBlur(1.2))


def _scene_space(v, rnd):
    top, neb, planet = [((6, 8, 24), (60, 120, 255), (230, 140, 90)), ((10, 6, 18), (255, 90, 140), (120, 200, 255)),
                        ((4, 14, 18), (40, 210, 170), (240, 210, 120))][v % 3]
    Wd, Hd = 1280, 720
    im = _vgrad(Wd, Hd, [(0, top), (1, (0, 0, 0))]).convert("RGBA")
    cloud = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cloud)
    for _ in range(7):
        x, y, rw, rh = rnd.randrange(0, Wd), rnd.randrange(0, Hd), rnd.randrange(160, 380), rnd.randrange(90, 220)
        c = _mix(neb, (255, 255, 255), rnd.random() * 0.3)
        cd.ellipse([x - rw, y - rh, x + rw, y + rh], fill=c + (70,))
    im.alpha_composite(cloud.filter(ImageFilter.GaussianBlur(70)))
    im = im.convert("RGB")
    d = bdraw(im)
    for _ in range(650):
        x, y = rnd.randrange(Wd), rnd.randrange(Hd)
        a = rnd.randrange(80, 255)
        s = 1 if rnd.random() < 0.9 else 2
        d.rectangle([x, y, x + s - 1, y + s - 1], fill=(255, 255, 255, a))
    pcx, pcy, R = 1000, 610, 230
    ys, xs = np.mgrid[0:Hd, 0:Wd].astype(F32)
    nx, ny = (xs - pcx) / R, (ys - pcy) / R
    rr = nx * nx + ny * ny
    inside = rr < 1
    nz = np.sqrt(np.clip(1 - rr, 0, 1))
    lit = np.clip(nx * 0.55 - ny * 0.6 + nz * 0.58, 0, 1)
    band = 0.85 + 0.15 * np.sin(ny * 18 + np.sin(nx * 5))
    pc = np.array(planet, F32)[None, None, :] * (0.15 + 0.85 * lit)[..., None] * band[..., None]
    rim = np.clip(1 - np.abs(np.sqrt(rr) - 1) * 40, 0, 1) * np.clip(nx * 0.7 - ny * 0.7, 0, 1)
    alpha = np.clip((1 - np.sqrt(rr)) * R, 0, 1)
    layer = np.dstack([np.clip(pc + 255 * rim[..., None] * 0.6, 0, 255), alpha[..., None] * 255]).astype(np.uint8)
    im = im.convert("RGBA")
    im.alpha_composite(Image.fromarray(layer, "RGBA"))
    d = bdraw(im)
    d.ellipse([pcx - 430, pcy - 70, pcx + 430, pcy + 70], outline=_mix(planet, (255, 255, 255), 0.4) + (150,), width=5)
    return im.convert("RGB").filter(ImageFilter.GaussianBlur(1.0))


def _scene_city(v, rnd):
    top, mid, win = [((8, 10, 30), (40, 50, 100), (255, 210, 120)), ((20, 8, 20), (90, 40, 70), (255, 170, 90)),
                     ((4, 18, 24), (30, 80, 90), (180, 240, 255))][v % 3]
    Wd, Hd = 1280, 720
    im = _vgrad(Wd, Hd, [(0, top), (0.75, mid), (1, _mix(mid, (0, 0, 0), 0.4))])
    d = bdraw(im)
    mx = rnd.randrange(800, 1100)
    for r, a in ((110, 25), (70, 45), (44, 255)):
        d.ellipse([mx - r, 140 - r, mx + r, 140 + r], fill=(235, 235, 220, a))
    for layer, (dark, hmin, hmax, wmin, wmax) in enumerate(((0.35, 200, 380, 50, 100), (0.62, 130, 320, 70, 150))):
        x = -20
        while x < Wd:
            w, h = rnd.randrange(wmin, wmax), rnd.randrange(hmin, hmax)
            col = _mix(top, (0, 0, 0), dark)
            d.rectangle([x, Hd - h - (60 if layer == 0 else 0), x + w, Hd], fill=col + (255,))
            if layer == 1:
                for wy in range(Hd - h + 14, Hd - 10, 22):
                    for wx in range(x + 8, x + w - 10, 16):
                        if rnd.random() < 0.38:
                            d.rectangle([wx, wy, wx + 7, wy + 10], fill=win + (210,))
            x += w + rnd.randrange(0, 12)
    return im.filter(ImageFilter.GaussianBlur(1.6))


SCENE_BUILDERS = {"dusk": _scene_dusk, "pixel": _scene_pixel, "road": _scene_road, "synth": _scene_synth,
                  "space": _scene_space, "city": _scene_city}


def game_scene(kind, variant):
    """A darkened mock game screen (1280 x 720), deterministic per kind and variant."""
    key = (kind, variant % 3)
    if key not in _scenes:
        im = SCENE_BUILDERS[kind](variant % 3, random.Random(sum(map(ord, kind)) * 31 + variant % 3))
        _scenes[key] = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (0, 0, 0)), 0.3)
    return _scenes[key].copy()


def scene_crop(scene, w, h, side="right"):
    """The right (or left) part of a scene at the size of a w x h screen crop."""
    sc = game_scene(*scene)
    cw = int(round(720 * w / h))
    box = (1280 - cw, 0, 1280, 720) if side == "right" else (0, 0, cw, 720)
    return sc.crop(box).resize((w, h), Image.LANCZOS)


def backdrop(w, h, c0, c1):
    a = np.array([int(c0[i:i + 2], 16) for i in (1, 3, 5)], F32)
    b = np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)], F32)
    ys, xs = np.mgrid[0:h, 0:w].astype(F32)
    t = np.clip((xs / w) * 0.45 + (ys / h) * 0.55, 0, 1)[..., None]
    img = a + (b - a) * t
    g = np.exp(-(((xs - w * 0.5) / (w * 0.5)) ** 2 + ((ys - h * 0.45) / (h * 0.6)) ** 2))[..., None]
    img = img + 30 * g
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def rounded_mask(size, r):
    m = Image.new("L", (size[0] * 3, size[1] * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] * 3 - 1, size[1] * 3 - 1], r * 3, fill=255)
    return m.resize(size, Image.LANCZOS)


def drop_shadow(canvas, box, r, blur=14, alpha=150, dy=8):
    sh = Image.new("L", canvas.size, 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + dy, x1, y1 + dy], r, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    black = Image.new("RGBA", canvas.size, (0, 0, 0, 255))
    black.putalpha(sh)
    canvas.alpha_composite(black)


def chevrons(img, x, cy, size, n=2, alpha=150, gap=None):
    d = bdraw(img)
    gap = gap or size * 0.9
    for i in range(n):
        cx = x - i * gap
        a = int(alpha * (1 - 0.4 * i))
        w = max(2, int(size * 0.22))
        d.line([(cx + size * 0.35, cy - size * 0.6), (cx - size * 0.35, cy), (cx + size * 0.35, cy + size * 0.6)], fill=(255, 255, 255, a), width=w, joint="curve")



def accent_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def menu_layer(w, h, accent):
    """The game-menu layer as the app animates it: a light scrim plus the side panel on the right edge."""
    s = 2
    W2, H2 = w * s, h * s
    scrim = Image.new("RGBA", (W2, H2), (0, 0, 0, 70))
    im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    px = int(W2 * 0.6)
    r = int(H2 * 0.04)
    ImageDraw.Draw(im).rounded_rectangle([px, 0, W2 + r, H2], r, fill=(18, 20, 28, 255))
    d = bdraw(im)
    d.line([(px + 1, r), (px + 1, H2 - r)], fill=(255, 255, 255, 40), width=s)
    acc = accent_rgb(accent)
    pw = W2 - px
    pad = int(pw * 0.1)
    hy = int(H2 * 0.08)
    d.ellipse([px + pad, hy, px + pad + int(H2 * 0.06), hy + int(H2 * 0.06)], fill=acc + (255,))
    d.rounded_rectangle([px + pad + int(H2 * 0.09), hy + int(H2 * 0.012), px + pad + int(pw * 0.62), hy + int(H2 * 0.045)], int(H2 * 0.016), fill=(235, 238, 245, 230))
    rows = 6
    rh = H2 * 0.12
    for i in range(rows):
        y = int(H2 * 0.2 + i * rh)
        if i == 1:
            d.rounded_rectangle([px + pad // 2, y - int(rh * 0.12), W2 - pad // 2, y + int(rh * 0.72)], int(rh * 0.2), fill=acc + (60,))
        ic = int(rh * 0.46)
        d.rounded_rectangle([px + pad, y, px + pad + ic, y + ic], int(ic * 0.3), fill=acc + (170 if i == 1 else 110,))
        ln = [0.55, 0.62, 0.48, 0.58, 0.4, 0.52][i]
        d.rounded_rectangle([px + pad + int(ic * 1.5), y + int(ic * 0.28), px + pad + int(ic * 1.5) + int(pw * ln), y + int(ic * 0.72)], int(ic * 0.22), fill=(220, 224, 235, 200 if i == 1 else 140))
    bw = int(pw * 0.5)
    d.rounded_rectangle([px + pad, int(H2 * 0.9), px + pad + bw, int(H2 * 0.95)], int(H2 * 0.025), fill=acc + (230,))
    scrim.alpha_composite(im)
    return scrim


def frame(scene_img, layer2, st):
    """One frame: the layer transformed (slide, scale about the centre, alpha) over the game screen."""
    dx, dy, sc, al = st
    W2, H2 = layer2.size
    cx, cy = W2 / 2, H2 / 2
    tx, ty = dx * W2, dy * H2
    a, e = 1 / sc, 1 / sc
    c = cx - (cx + tx) / sc
    f = cy - (cy + ty) / sc
    moved = layer2.transform((W2, H2), Image.AFFINE, (a, 0, c, 0, e, f), resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0))
    if al < 1:
        moved.putalpha(moved.getchannel("A").point(lambda v: int(round(v * max(0.0, al)))))
    out = scene_img.convert("RGBA")
    out.alpha_composite(moved.resize(out.size, Image.LANCZOS))
    return out


def timeline(img, box, t, T, accent):
    x0, y0, x1, y1 = box
    d = bdraw(img)
    yy = y1 - 9
    d.rounded_rectangle([x0 + 12, yy - 2, x1 - 12, yy + 2], 2, fill=(255, 255, 255, 70))
    fx = x0 + 12 + (x1 - x0 - 24) * (t / T if T else 1)
    d.rounded_rectangle([x0 + 12, yy - 2, fx, yy + 2], 2, fill=accent_rgb(accent) + (230,))
    d.ellipse([fx - 5, yy - 5, fx + 5, yy + 5], fill=(255, 255, 255, 255), outline=accent_rgb(accent) + (255,), width=2)


def framed(canvas, tile, xy, r=10):
    x, y = xy
    drop_shadow(canvas, (x, y, x + tile.width, y + tile.height), r, blur=10, alpha=140, dy=5)
    m = rounded_mask(tile.size, r)
    t = tile.copy()
    t.putalpha(m)
    canvas.alpha_composite(t, (x, y))
    bdraw(canvas).rounded_rectangle([x, y, x + tile.width - 1, y + tile.height - 1], r, outline=(255, 255, 255, 34), width=1)


def make_cover(mo):
    Wc, Hc = 640, 360
    bg = backdrop(Wc, Hc, mo["bg"][0], mo["bg"][1])
    fw, fh = 288, 162
    scene = game_scene(*mo["scene"]).resize((fw, fh), Image.LANCZOS)
    layer = menu_layer(fw, fh, mo["accent"])
    en = mo["enter"]
    T = total_ms(en)
    for i, t in enumerate(cover_times(en)):
        x, y = 21 + (i % 2) * (fw + 22), 12 + (i // 2) * (fh + 12)
        fr = frame(scene, layer, state(en, t, True))
        if i < 3:
            bdraw(fr).rounded_rectangle([int(fw * 0.6), 1, fw + 8, fh - 2], 6, outline=accent_rgb(mo["accent"]) + (110,), width=1)
        timeline(fr, (0, 0, fw, fh), t, T, mo["accent"])
        framed(bg, fr, (x, y))
    return bg.convert("RGB")


def io_icon(img, cx, cy, entering, accent):
    d = bdraw(img)
    acc = accent_rgb(accent)
    d.rounded_rectangle([cx - 26, cy - 18, cx + 26, cy + 18], 6, outline=(255, 255, 255, 170), width=3)
    d.rectangle([cx + 6, cy - 15, cx + 23, cy + 15], fill=acc + (200,))
    if entering:
        pts = [(cx + 46, cy), (cx + 30, cy)]
        head = [(cx + 22, cy), (cx + 32, cy - 8), (cx + 32, cy + 8)]
    else:
        pts = [(cx + 30, cy), (cx + 44, cy)]
        head = [(cx + 52, cy), (cx + 42, cy - 8), (cx + 42, cy + 8)]
    d.line(pts, fill=(255, 255, 255, 230), width=4)
    d.polygon(head, fill=(255, 255, 255, 230))


def film_band(canvas, y, frames_, accent, entering):
    x0, x1 = 40, 1240
    bh = frames_[0].height + 60
    d = bdraw(canvas)
    d.rounded_rectangle([x0, y, x1, y + bh], 14, fill=(12, 12, 16, 245), outline=(255, 255, 255, 22), width=1)
    for sx in range(x0 + 18, x1 - 18, 26):
        for sy in (y + 10, y + bh - 20):
            d.rounded_rectangle([sx, sy, sx + 13, sy + 9], 3, fill=(40, 42, 50, 255))
    io_icon(canvas, x0 + 44, y + bh // 2, entering, accent)
    fx = x0 + 112
    for fr in frames_:
        canvas.alpha_composite(fr, (fx, y + 30))
        bdraw(canvas).rectangle([fx, y + 30, fx + fr.width - 1, y + 30 + fr.height - 1], outline=(255, 255, 255, 40))
        fx += fr.width + 14


def make_filmstrips(mo):
    Wd, Hd = 1280, 720
    bg = backdrop(Wd, Hd, mo["bg"][0], mo["bg"][1])
    fw, fh = 206, 116
    scene = game_scene(*mo["scene"]).resize((fw, fh), Image.LANCZOS)
    layer = menu_layer(fw, fh, mo["accent"])
    for row, (pt, entering) in enumerate(((mo["enter"], True), (mo["exit"], False))):
        T = total_ms(pt)
        frs = []
        for k in range(5):
            t = T * k / 4
            fr = frame(scene, layer, state(pt, t, entering))
            timeline(fr, (0, 0, fw, fh), t, T, mo["accent"])
            frs.append(fr)
        film_band(bg, 154 + row * 236, frs, mo["accent"], entering)
    return bg.convert("RGB")


def make_onion(mo):
    """The opening path as ghost outlines of the panel over one large screen, plus both timing curves."""
    Wd, Hd = 1280, 720
    bg = backdrop(Wd, Hd, mo["bg"][0], mo["bg"][1])
    sw, sh = 1100, 619
    sx, sy = (Wd - sw) // 2, (Hd - sh) // 2
    scene = game_scene(*mo["scene"]).resize((sw, sh), Image.LANCZOS)
    layer = menu_layer(sw, sh, mo["accent"])
    en = mo["enter"]
    T = total_ms(en)
    shot = frame(scene, layer, state(en, T, True))
    d = bdraw(shot)
    acc = accent_rgb(mo["accent"])
    ghosts = [T * f for f in (0.04, 0.1, 0.18, 0.28, 0.42, 0.6)]
    for i, t in enumerate(ghosts):
        dx, dy, scl, al = state(en, t, True)
        px0, px1, py0, py1 = sw * 0.6, sw * 1.0, 0, sh
        cx, cy = sw / 2, sh / 2
        X0, X1 = cx + (px0 - cx) * scl + dx * sw, cx + (px1 - cx) * scl + dx * sw
        Y0, Y1 = cy + (py0 - cy) * scl + dy * sh, cy + (py1 - cy) * scl + dy * sh
        a = int(60 + 120 * (i + 1) / len(ghosts))
        d.rounded_rectangle([X0, Y0, X1, Y1], 18, outline=acc + (a,), width=3)
    framed(bg, shot, (sx, sy), r=24)
    gx, gy, gw, gh = sx + 28, sy + 28, 300, 170
    d = bdraw(bg)
    d.rounded_rectangle([gx, gy, gx + gw, gy + gh], 14, fill=(8, 10, 16, 215), outline=(255, 255, 255, 40))
    ix0, iy0, ix1, iy1 = gx + 22, gy + 22, gx + gw - 22, gy + gh - 22
    lo, hi = -0.1, 1.3
    def yv(v):
        return iy1 - (v - lo) / (hi - lo) * (iy1 - iy0)
    for v in (0.0, 1.0):
        d.line([(ix0, yv(v)), (ix1, yv(v))], fill=(255, 255, 255, 50), width=1)
    for pt, col in ((mo["exit"], (255, 255, 255, 120)), (en, acc + (255,))):
        Tp = max(total_ms(pt), 1)
        pts = [(ix0 + (ix1 - ix0) * k / 120, yv(progress(pt, Tp * k / 120) if pt["from"] != "none" or pt["scale"] != 1.0 else ease("standard", Tp * k / 120 / fade_ms(pt)))) for k in range(121)]
        d.line(pts, fill=col, width=4, joint="curve")
    return bg.convert("RGB")


# ----------------------------------------------------------------------------- packaging
def webp_bytes(im, q=86):
    b = io.BytesIO()
    im.save(b, "WEBP", quality=q, method=6)
    return b.getvalue()


def det_zip(files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for name, data in files:
            zi = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zi.create_system = 3
            z.writestr(zi, data, compresslevel=9)
    return b.getvalue()


def ordered(mapping):
    return {loc: mapping[loc] for loc in LOCALES if loc in mapping}


def keep_locales(lst, path, retranslate):
    """Carry non-English name/description translations over from the existing listing.json."""
    if retranslate:
        return lst
    try:
        old = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return lst
    for key in ("name", "description"):
        for loc, txt in (old.get(key) or {}).items():
            if loc != "en" and loc in LOCALES and txt:
                lst[key][loc] = txt
    return lst


def keep_label_locales(cats, path, retranslate):
    """Carry non-English category labels over from the existing categories.json."""
    if retranslate:
        return cats
    try:
        old = {c["id"]: c.get("labels", {}) for c in json.loads(Path(path).read_text(encoding="utf-8"))}
    except (OSError, ValueError, KeyError, TypeError):
        return cats
    for c in cats:
        for loc, txt in old.get(c["id"], {}).items():
            if loc != "en" and loc in LOCALES and txt:
                c["labels"][loc] = txt
    return cats


BACKDROPS = {"subtle": ("#0E1A1C", "#1C3236"), "playful": ("#1E1408", "#3A2A12"), "cinematic": ("#0C0C14", "#22223A")}


def entries():
    out = []
    counts = {}
    for mid, en, ex, cat, pro, accent, feat in MOTIONS:
        n = counts.get(cat, 0)
        counts[cat] = n + 1
        out.append(dict(id=mid, enter=en, exit=ex, cat=cat, pro=pro, accent=accent, featured=feat,
                        scene=(SCENE_KIND[cat], n), bg=BACKDROPS[cat]))
    return out


def listing_of(mo):
    text = TEXT[mo["id"]]
    bg0, bg1 = mo["bg"]
    acc = accent_rgb(mo["accent"])
    light = "#%02X%02X%02X" % tuple(min(255, int(c + (255 - c) * 0.6)) for c in acc)
    return {
        "version": PACKAGE_VERSION, "categories": [mo["cat"]], "tags": [], "featured": mo["featured"], "publishedAt": PUBLISHED,
        "requiresPro": mo["pro"], "minAppVersionCode": 0, "swatch": [bg0, "#12141C", mo["accent"].upper(), light],
        "name": ordered({loc: text[loc][0] for loc in LOCALES}),
        "description": ordered({loc: text[loc][1] for loc in LOCALES}),
    }


def digest_of(listing_text):
    h = hashlib.sha256()
    h.update(b"listing.json\0" + listing_text.replace("\r\n", "\n").encode("utf-8") + b"\0")
    h.update(Path(__file__).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def build_one(mo, force, retranslate):
    mid = mo["id"]
    ldir, ddir = ROOT / "src" / mid, ROOT / "dist" / mid
    ldir.mkdir(parents=True, exist_ok=True)
    ddir.mkdir(parents=True, exist_ok=True)
    lst = keep_locales(listing_of(mo), ldir / "listing.json", retranslate)
    text = json.dumps(lst, indent=2, ensure_ascii=False) + "\n"
    lp = ldir / "listing.json"
    if not lp.is_file() or lp.read_bytes() != text.encode("utf-8"):
        lp.write_bytes(text.encode("utf-8"))
    sha = digest_of(text)
    bj = ddir / "build.json"
    outputs = ["item.ecxmotion", "cover.webp", "gallery-1.webp", "gallery-2.webp"]
    if not force and bj.is_file() and all((ddir / n).is_file() for n in outputs):
        try:
            if json.loads(bj.read_text())["sourceSha256"] == sha:
                return "skip", (ddir / "item.ecxmotion").stat().st_size
        except (ValueError, KeyError):
            pass
    meta = {"formatVersion": 1, "id": mid, "version": PACKAGE_VERSION, "motion": {"enter": mo["enter"], "exit": mo["exit"]}}
    pkg = det_zip([("motion.json", (json.dumps(meta, indent=2) + "\n").encode("utf-8"))])
    if len(pkg) > MAX_PACKAGE:
        return "TOO-BIG", len(pkg)
    (ddir / "item.ecxmotion").write_bytes(pkg)
    imgs = {"cover.webp": make_cover(mo), "gallery-1.webp": make_filmstrips(mo), "gallery-2.webp": make_onion(mo)}
    for name, im in imgs.items():
        q = 86
        data = webp_bytes(im, q)
        while len(data) > 500_000 and q > 50:
            q -= 8
            data = webp_bytes(im, q)
        (ddir / name).write_bytes(data)
    bj.write_text(json.dumps({"sourceSha256": sha}, indent=2) + "\n", encoding="utf-8", newline="\n")
    return "built", len(pkg)


def contact_sheet(path, items):
    cols, cw, chh = 4, 320, 180
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * chh), (0, 0, 0))
    for i, mo in enumerate(items):
        im = Image.open(ROOT / "dist" / mo["id"] / "cover.webp").convert("RGB").resize((cw, chh), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 8 + 6 * len(mo["id"]), 15], fill=(0, 0, 0))
        d.text((4, 2), mo["id"] + (" PRO" if mo["pro"] else ""), fill=(255, 220, 60) if mo["pro"] else (140, 230, 160))
        sheet.paste(im, ((i % cols) * cw, (i // cols) * chh))
    sheet.save(path)


def check_data():
    ids = [m[0] for m in MOTIONS]
    assert len(set(ids)) == len(ids), "duplicate ids"
    seen = set()
    for mid, en, ex, cat, *_ in MOTIONS:
        assert 3 <= len(mid) <= 48 and cat in CATEGORIES, mid
        for pt in (en, ex):
            assert pt["from"] in FROMS and pt["easing"] in EASINGS, mid
            assert 0 <= pt["distance"] <= 1 and 0.5 <= pt["scale"] <= 1.25 and 0 <= pt["durationMs"] <= 700, mid
            assert 0 <= pt["bounce"] <= 0.8 and (pt["bounce"] == 0 or pt["easing"] == "spring"), mid
            assert isinstance(pt["fade"], bool), mid
        key = json.dumps([en, ex], sort_keys=True)
        assert key not in seen, mid
        seen.add(key)
        assert set(TEXT[mid]) == set(LOCALES), mid
        for loc, (name, desc) in TEXT[mid].items():
            assert name.strip() and len(name) <= 40, (mid, loc)
            assert desc.strip() and len(desc) <= 160, (mid, loc, len(desc))
    for c in CATEGORIES:
        assert set(CAT_LABELS[c]) == set(LOCALES) and all(len(v) <= 32 for v in CAT_LABELS[c].values()), c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--sheet", default="")
    ap.add_argument("--retranslate", action="store_true")
    a = ap.parse_args()
    check_data()
    only = {x for x in a.only.split(",") if x}
    ROOT.mkdir(parents=True, exist_ok=True)
    cats = keep_label_locales([{"id": c, "labels": ordered(CAT_LABELS[c])} for c in CATEGORIES], ROOT / "categories.json", a.retranslate)
    (ROOT / "categories.json").write_text(json.dumps(cats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    pub = ROOT / "publish.json"
    if not pub.is_file():
        pub.write_text('{"ready": true}\n', encoding="utf-8", newline="\n")
    bad = []
    for mo in [e for e in entries() if not only or e["id"] in only]:
        status, size = build_one(mo, a.force, a.retranslate)
        print(f"{status:8} {mo['id']} {size} B", flush=True)
        if status not in ("built", "skip"):
            bad.append(mo["id"])
    if a.sheet:
        contact_sheet(a.sheet, [e for e in entries() if (ROOT / "dist" / e["id"] / "cover.webp").is_file()])
    if bad:
        print("PROBLEMS:", bad, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
