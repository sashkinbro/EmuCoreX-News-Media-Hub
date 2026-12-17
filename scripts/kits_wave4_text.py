# -*- coding: utf-8 -*-
"""18-locale names and descriptions for kits wave 4 (themes, wallpapers, controller skins).

One block per item: `locale|name|description` lines. Names stay generic: no real game, console, company or character
names. Limits are checked by build-kits-wave4.py (name <= 40, description <= 160).
"""

TEXT = {}


def _t(item_id, block):
    name, desc = {}, {}
    for line in block.strip().splitlines():
        lc, n, d = (part.strip() for part in line.split("|"))
        name[lc], desc[lc] = n, d
    TEXT[item_id] = {"name": name, "desc": desc}


# ================================================================================================= red-visor
_t("red-visor", """
en|Crimson Visor|Red light on pure black: wireframe horizons, stereo ghosting and square outlines, as if inside a tabletop headset.
ar|القناع القرمزي|ضوء أحمر على أسود خالص: آفاق سلكية وظلال مجسّمة مزدوجة وحواف مربعة، كأنك داخل نظارة ألعاب مكتبية.
cs|Karmínové hledí|Červené světlo na čisté černi: drátěné horizonty, stereo zdvojení a hranaté obrysy, jako uvnitř stolní herní helmy.
de|Karmesin-Visier|Rotes Licht auf reinem Schwarz: Drahtgitter-Horizonte, Stereo-Doppelbilder und eckige Konturen wie in einem Tisch-Headset.
es|Visor carmesí|Luz roja sobre negro puro: horizontes de alambre, doble imagen estéreo y contornos cuadrados, como dentro de un visor de sobremesa.
fa|نقاب لاکی|نور قرمز روی سیاهِ مطلق: افق‌های سیمی، سایه‌ی دوگانه‌ی استریو و خطوط چهارگوش، انگار درون یک هدست رومیزی هستی.
fr|Visière cramoisie|Lumière rouge sur noir absolu : horizons filaires, double image stéréo et contours carrés, comme dans un casque de table.
hi|लाल वाइज़र|गहरे काले पर लाल रोशनी: वायरफ़्रेम क्षितिज, स्टीरियो दोहरी छवि और चौकोर रेखाएँ, मानो किसी टेबल हेडसेट के भीतर हों।
id|Visor Merah Tua|Cahaya merah di atas hitam pekat: cakrawala kerangka kawat, bayangan stereo ganda, dan garis persegi, seperti di dalam headset meja.
it|Visore cremisi|Luce rossa sul nero assoluto: orizzonti in wireframe, doppia immagine stereo e contorni squadrati, come dentro un visore da tavolo.
ja|クリムゾンバイザー|漆黒に浮かぶ赤い光。ワイヤーフレームの地平線、ステレオの二重像、角ばった輪郭。卓上ヘッドセットをのぞき込むような世界。
ko|크림슨 바이저|순수한 검정 위의 붉은 빛. 와이어프레임 지평선, 스테레오 잔상, 각진 윤곽선이 탁상형 헤드셋 속 세상을 그려냅니다.
pl|Karmazynowy wizjer|Czerwone światło na czystej czerni: druciane horyzonty, stereoskopowe zdublowanie i kanciaste kontury jak we wnętrzu stacjonarnych gogli.
pt|Visor carmesim|Luz vermelha sobre preto puro: horizontes em wireframe, imagem dupla estéreo e contornos quadrados, como dentro de um visor de mesa.
ru|Багровый визор|Красный свет на чистом чёрном: каркасные горизонты, стереоскопическое двоение и квадратные контуры, словно внутри настольного шлема.
tr|Kızıl Vizör|Saf siyah üzerinde kırmızı ışık: tel kafes ufuklar, stereo çift görüntü ve köşeli hatlar; sanki masaüstü bir başlığın içindesin.
uk|Багряний візор|Червоне світло на чистій чорноті: каркасні обрії, стереоскопічне двоїння й квадратні контури, ніби зазираєш у настільний шолом.
zh|绯红目镜|纯黑上的红光：线框地平线、立体重影与方正轮廓，仿佛置身桌面式头戴设备之中。
""")

_t("red-visor-wire-horizon", """
en|Wire Horizon|Red wireframe mountains roll toward a ringed planet, with a faint stereo double image on pure black.
ar|أفق سلكي|جبال سلكية حمراء تمتد نحو كوكب ذي حلقة، مع صورة مجسّمة مزدوجة خافتة على أسود خالص.
cs|Drátěný horizont|Červené drátěné hory se vlní k planetě s prstencem, se slabým stereo zdvojením na čisté černi.
de|Drahtgitter-Horizont|Rote Drahtgitterberge rollen auf einen Ringplaneten zu, mit leichtem Stereo-Doppelbild auf reinem Schwarz.
es|Horizonte de alambre|Montañas rojas de alambre ondulan hacia un planeta con anillo, con una leve doble imagen estéreo sobre negro puro.
fa|افق سیمی|کوه‌های سیمی سرخ به سوی سیاره‌ای حلقه‌دار پیش می‌روند، با سایه‌ی استریوی کم‌رنگ بر سیاهِ مطلق.
fr|Horizon filaire|Des montagnes filaires rouges ondulent vers une planète à anneau, avec une légère double image stéréo sur noir absolu.
hi|वायर क्षितिज|लाल वायरफ़्रेम पहाड़ एक छल्लेदार ग्रह की ओर लहराते हैं, गहरे काले पर हल्की स्टीरियो दोहरी छवि के साथ।
id|Cakrawala Kawat|Pegunungan kerangka kawat merah bergelombang menuju planet bercincin, dengan bayangan stereo ganda samar di atas hitam pekat.
it|Orizzonte wireframe|Montagne rosse in wireframe ondeggiano verso un pianeta con anello, con una lieve doppia immagine stereo sul nero assoluto.
ja|ワイヤーの地平線|赤いワイヤーフレームの山並みが輪のある惑星へと続く。漆黒の上にかすかなステレオの二重像。
ko|와이어 지평선|붉은 와이어프레임 산맥이 고리 달린 행성을 향해 굽이치고, 순수한 검정 위로 희미한 스테레오 잔상이 겹칩니다.
pl|Druciany horyzont|Czerwone druciane góry falują ku planecie z pierścieniem, z delikatnym stereoskopowym zdublowaniem na czystej czerni.
pt|Horizonte de arame|Montanhas vermelhas em wireframe ondulam rumo a um planeta com anel, com leve imagem dupla estéreo sobre preto puro.
ru|Каркасный горизонт|Красные каркасные горы волнами катятся к планете с кольцом, на чистом чёрном едва заметно стереодвоение.
tr|Tel Kafes Ufuk|Kırmızı tel kafes dağlar halkalı bir gezegene doğru uzanıyor; saf siyah üzerinde hafif bir stereo çift görüntü.
uk|Каркасний обрій|Червоні каркасні гори хвилями тягнуться до окільцьованої планети, а на чистій чорноті ледь двоїться стереозображення.
zh|线框地平线|红色线框山峦向一颗带环行星起伏延伸，纯黑之上浮着淡淡的立体重影。
""")

_t("red-visor-depth-test", """
en|Depth Test|Receding red calibration frames, a focus target and scale marks from a stereo headset's setup screen.
ar|اختبار العمق|إطارات معايرة حمراء متراجعة وهدف تركيز وعلامات قياس من شاشة إعداد نظارة مجسّمة.
cs|Test hloubky|Ustupující červené kalibrační rámečky, zaměřovací terč a stupnice z nastavovací obrazovky stereo helmy.
de|Tiefentest|Zurückweichende rote Kalibrierrahmen, ein Fokusziel und Skalenstriche aus dem Einrichtungsbildschirm eines Stereo-Headsets.
es|Prueba de profundidad|Marcos rojos de calibración que se alejan, una diana de enfoque y marcas de escala de la pantalla de ajuste de un visor estéreo.
fa|آزمون عمق|قاب‌های کالیبراسیون قرمزِ رو به عقب، هدف فوکوس و درجه‌بندی‌ها از صفحه‌ی تنظیم یک هدست استریو.
fr|Test de profondeur|Cadres de calibrage rouges en enfilade, mire de mise au point et graduations, tirés de l'écran de réglage d'un casque stéréo.
hi|गहराई परीक्षण|पीछे हटते लाल कैलिब्रेशन फ़्रेम, फ़ोकस टारगेट और स्केल निशान, एक स्टीरियो हेडसेट की सेटअप स्क्रीन से।
id|Uji Kedalaman|Bingkai kalibrasi merah yang menjauh, target fokus, dan tanda skala dari layar pengaturan headset stereo.
it|Test di profondità|Cornici rosse di calibrazione in fuga, un mirino di messa a fuoco e tacche di scala dalla schermata di setup di un visore stereo.
ja|奥行きテスト|奥へ連なる赤いキャリブレーション枠、ピント合わせの照準、目盛り。ステレオヘッドセットの設定画面より。
ko|깊이 테스트|멀어지는 붉은 보정 프레임, 초점 표적, 눈금. 스테레오 헤드셋의 설정 화면에서 가져왔습니다.
pl|Test głębi|Oddalające się czerwone ramki kalibracyjne, cel ostrości i podziałka z ekranu ustawień stereoskopowych gogli.
pt|Teste de profundidade|Molduras vermelhas de calibração em fuga, um alvo de foco e marcas de escala da tela de ajuste de um visor estéreo.
ru|Тест глубины|Уходящие вдаль красные калибровочные рамки, мишень фокуса и шкалы с экрана настройки стереошлема.
tr|Derinlik Testi|Geriye doğru uzanan kırmızı kalibrasyon çerçeveleri, odak hedefi ve ölçek çizgileri; bir stereo başlığın ayar ekranından.
uk|Тест глибини|Червоні калібрувальні рамки, що йдуть углиб, мішень фокусування й поділки шкал з екрана налаштування стереошолома.
zh|深度测试|层层后退的红色校准框、对焦靶心与刻度线，取自立体头戴设备的设置画面。
""")

_t("pad-red-visor", """
en|Red Stereo|Matte black buttons outlined in red LED light, with a faint stereo double edge and fine scanlines.
ar|ستيريو أحمر|أزرار سوداء مطفأة بحواف من ضوء LED أحمر، مع حافة مجسّمة مزدوجة خافتة وخطوط مسح دقيقة.
cs|Červené stereo|Matně černá tlačítka obkreslená červeným LED světlem, se slabým stereo zdvojením okraje a jemnými řádky.
de|Rotes Stereo|Mattschwarze Tasten mit roter LED-Kontur, leicht doppelter Stereokante und feinen Scanlines.
es|Estéreo rojo|Botones negro mate perfilados con luz LED roja, con un leve doble borde estéreo y finas líneas de barrido.
fa|استریوی سرخ|دکمه‌های سیاه مات با لبه‌ای از نور LED قرمز، سایه‌ی دوگانه‌ی کم‌رنگ استریو و خطوط اسکن ظریف.
fr|Stéréo rouge|Boutons noir mat cernés de lumière LED rouge, avec un léger double contour stéréo et de fines lignes de balayage.
hi|लाल स्टीरियो|लाल LED रोशनी से घिरे मैट काले बटन, हल्के स्टीरियो दोहरे किनारे और बारीक स्कैनलाइनों के साथ।
id|Stereo Merah|Tombol hitam doff bergaris cahaya LED merah, dengan tepi ganda stereo samar dan garis pindai halus.
it|Stereo rosso|Tasti nero opaco contornati da luce LED rossa, con un lieve doppio bordo stereo e sottili linee di scansione.
ja|レッドステレオ|赤いLEDの光で縁取られたマットブラックのボタン。かすかなステレオの二重エッジと細い走査線。
ko|레드 스테레오|붉은 LED 빛으로 테두리를 두른 무광 검정 버튼. 희미한 스테레오 이중 윤곽과 가는 스캔라인.
pl|Czerwone stereo|Matowo czarne przyciski obrysowane czerwonym światłem LED, z delikatną podwójną krawędzią stereo i drobnymi liniami skanowania.
pt|Estéreo vermelho|Botões preto fosco contornados por luz LED vermelha, com leve borda dupla estéreo e finas linhas de varredura.
ru|Красное стерео|Матово-чёрные кнопки с красным LED-контуром, лёгким стереодвоением края и тонкими строками развёртки.
tr|Kırmızı Stereo|Kırmızı LED ışıkla çizilmiş mat siyah düğmeler; hafif stereo çift kenar ve ince tarama çizgileri.
uk|Червоне стерео|Матово-чорні кнопки з червоним LED-контуром, ледь помітним стереодвоїнням краю й тонкими рядками розгортки.
zh|红色立体|哑光黑按键以红色LED光勾边，带着淡淡的立体双重边缘和细密扫描线。
""")

# ================================================================================================= lcd-pocket
_t("lcd-pocket", """
en|Pocket LCD|The reflective liquid-crystal screen of an early-80s pocket game: a stepping juggler, ghost segments, a ticking score and brushed gold.
ar|شاشة الجيب|شاشة كريستال سائل عاكسة من لعبة جيب من أوائل الثمانينيات: بهلوان يتحرك خطوةً خطوة ومقاطع باهتة وعدّاد نقاط وذهب مصقول.
cs|Kapesní LCD|Odrazný displej z tekutých krystalů z kapesní hry z počátku 80. let: žonglér krok za krokem, stínové segmenty, skóre a broušené zlato.
de|Taschen-LCD|Das spiegelnde LCD eines Taschenspiels der frühen 80er: ein Jongleur in Schritten, Geistersegmente, tickender Punktestand und Gold.
es|LCD de bolsillo|La pantalla LCD reflectante de un juego de bolsillo de los 80: un malabarista paso a paso, segmentos fantasma, marcador y oro cepillado.
fa|LCD جیبی|صفحه‌ی کریستال مایعِ بازتابی از یک بازی جیبیِ اوایل دهه‌ی هشتاد: شعبده‌بازی گام‌به‌گام، بخش‌های کم‌رنگ، امتیاز و طلای براق.
fr|LCD de poche|L'écran LCD réfléchissant d'un jeu de poche du début des années 80 : jongleur pas à pas, segments fantômes, score et or brossé.
hi|पॉकेट LCD|80 के दशक के पॉकेट गेम की चमकदार LCD स्क्रीन: कदम-दर-कदम बाज़ीगर, धुंधले सेगमेंट, बढ़ता स्कोर और सुनहरे लहजे।
id|LCD Saku|Layar LCD reflektif gim saku awal 80-an: pemain juggling yang bergerak bertahap, segmen bayangan, skor berjalan, dan aksen emas.
it|LCD tascabile|Lo schermo LCD riflettente di un gioco tascabile dei primi anni 80: giocoliere a scatti, segmenti fantasma, punteggio e oro spazzolato.
ja|ポケットLCD|80年代初期の携帯ゲームの反射型液晶。コマ送りのジャグラー、うっすら残るセグメント、増えるスコア、ヘアラインの金。
ko|포켓 LCD|80년대 초 휴대용 게임의 반사형 액정. 한 칸씩 움직이는 저글러, 희미한 세그먼트, 올라가는 점수와 금색 포인트.
pl|Kieszonkowe LCD|Odblaskowy ekran LCD kieszonkowej gry z początku lat 80.: żongler krok po kroku, cienie segmentów, rosnący wynik i złoto.
pt|LCD de bolso|A tela LCD reflexiva de um jogo de bolso do início dos anos 80: malabarista passo a passo, segmentos fantasmas, placar e dourado.
ru|Карманный LCD|Отражающий ЖК-экран карманной игры начала 80-х: пошаговый жонглёр, призрачные сегменты, растущий счёт и шлифованное золото.
tr|Cep LCD|80'lerin başından bir cep oyununun yansıtıcı LCD ekranı: adım adım hokkabaz, silik segmentler, artan skor ve altın vurgular.
uk|Кишеньковий LCD|Дзеркальний РК-екран кишенькової гри початку 80-х: покроковий жонглер, примарні сегменти, лічильник очок і шліфоване золото.
zh|掌上液晶|八十年代初掌上游戏的反射式液晶屏：一格一格移动的杂耍人、淡淡的残影笔段、跳动的分数和拉丝金饰。
""")

_t("lcd-pocket-juggler", """
en|LCD Juggler|A gold-faced pocket game: a juggler, ghost segments and a printed city backdrop on a pale liquid-crystal screen.
ar|بهلوان LCD|لعبة جيب بوجه ذهبي: بهلوان يرمي الكرات ومقاطع باهتة وخلفية مدينة مطبوعة على شاشة كريستال سائل شاحبة.
cs|LCD žonglér|Kapesní hra se zlatým čelem: žonglér, slabé stíny segmentů a tištěné město na bledém displeji z tekutých krystalů.
de|LCD-Jongleur|Ein Taschenspiel mit Goldfront: ein Jongleur, Geistersegmente und eine gedruckte Stadtkulisse auf blassem Flüssigkristall.
es|Malabarista LCD|Un juego de bolsillo dorado: un malabarista, segmentos fantasma y una ciudad impresa sobre una pálida pantalla de cristal líquido.
fa|تردست LCD|بازی جیبی با رویه‌ی طلایی: تردستی با توپ‌ها، بخش‌های کم‌رنگِ خاموش و شهری چاپی روی صفحه‌ی کریستال مایع.
fr|Jongleur LCD|Un jeu de poche à façade dorée : un jongleur, des segments fantômes et une ville imprimée sur un pâle écran à cristaux liquides.
hi|LCD बाज़ीगर|सुनहरे चेहरे वाला पॉकेट गेम: गेंदें उछालता बाज़ीगर, धुंधले सेगमेंट और हल्की LCD स्क्रीन पर छपा शहर।
id|Juggler LCD|Gim saku berwajah emas: pemain juggling, segmen bayangan, dan latar kota tercetak di layar kristal cair yang pucat.
it|Giocoliere LCD|Un gioco tascabile dorato: un giocoliere, segmenti fantasma e una città stampata su un pallido schermo a cristalli liquidi.
ja|LCDジャグラー|金色のフェイスの携帯ゲーム。ジャグラーと消えかけのセグメント、淡い液晶に印刷された街並み。
ko|LCD 저글러|금빛 전면의 휴대용 게임. 저글러와 희미한 세그먼트, 옅은 액정 화면 위에 인쇄된 도시 풍경.
pl|Żongler LCD|Kieszonkowa gra ze złotym frontem: żongler, widmowe segmenty i drukowane miasto na bladym ekranie ciekłokrystalicznym.
pt|Malabarista LCD|Um jogo de bolso dourado: um malabarista, segmentos fantasmas e uma cidade impressa numa pálida tela de cristal líquido.
ru|LCD-жонглёр|Карманная игра с золотой панелью: жонглёр, призрачные сегменты и печатный город на бледном жидкокристаллическом экране.
tr|LCD Hokkabaz|Altın yüzlü bir cep oyunu: bir hokkabaz, silik segmentler ve soluk sıvı kristal ekranda baskılı bir şehir.
uk|LCD-жонглер|Кишенькова гра із золотою панеллю: жонглер, примарні сегменти й друковане місто на блідому рідкокристалічному екрані.
zh|液晶杂耍人|金色面板的掌上游戏：抛球的杂耍人、淡淡的残影段码，以及印在淡色液晶屏上的城市背景。
""")

_t("lcd-pocket-clamshell", """
en|Gold Clamshell|An open dual-screen pocket game in brushed gold, with a cross pad, a red button and two juggling LCD scenes.
ar|الصدفة الذهبية|لعبة جيب مفتوحة بشاشتين من الذهب المصقول، مع لوحة اتجاهات وزر أحمر ومشهدي LCD لبهلوان الكرات.
cs|Zlaté véčko|Otevřená kapesní hra se dvěma displeji v kartáčovaném zlatě, s křížovým ovladačem, červeným tlačítkem a dvěma žonglérskými scénami.
de|Goldene Klappkonsole|Ein aufgeklapptes Taschenspiel mit zwei Bildschirmen in gebürstetem Gold, mit Steuerkreuz, rotem Knopf und zwei Jongleur-Szenen.
es|Concha dorada|Un juego de bolsillo abierto de doble pantalla en oro cepillado, con cruceta, botón rojo y dos escenas LCD de malabares.
fa|تاشوی طلایی|بازی جیبی دونمایشگره‌ی باز از طلای برس‌خورده، با دکمه‌ی صلیبی، دکمه‌ی قرمز و دو صحنه‌ی LCD تردستی.
fr|Coque dorée|Un jeu de poche ouvert à deux écrans en or brossé, avec croix directionnelle, bouton rouge et deux scènes LCD de jonglage.
hi|सुनहरा क्लैमशेल|ब्रश किए सोने में खुला दो-स्क्रीन वाला पॉकेट गेम, क्रॉस पैड, लाल बटन और बाज़ीगरी के दो LCD दृश्यों के साथ।
id|Lipat Emas|Gim saku dua layar yang terbuka dalam emas sikat, dengan tombol silang, tombol merah, dan dua adegan juggling LCD.
it|Conchiglia dorata|Un gioco tascabile aperto a doppio schermo in oro spazzolato, con croce direzionale, tasto rosso e due scene LCD di giocoleria.
ja|ゴールドクラムシェル|開いた二画面の携帯ゲーム。ヘアラインの金、十字キー、赤いボタン、そしてジャグリングの液晶シーンが二つ。
ko|골드 클램셸|헤어라인 골드의 펼쳐진 듀얼 스크린 휴대용 게임. 십자 패드, 빨간 버튼, 두 개의 저글링 LCD 장면.
pl|Złota klapka|Otwarta dwuekranowa gra kieszonkowa ze szczotkowanego złota, z krzyżakiem, czerwonym przyciskiem i dwiema scenami żonglerki LCD.
pt|Concha dourada|Um jogo de bolso aberto de duas telas em ouro escovado, com direcional em cruz, botão vermelho e duas cenas LCD de malabares.
ru|Золотая раскладушка|Раскрытая карманная игра с двумя экранами из шлифованного золота: крестовина, красная кнопка и две LCD-сцены с жонглёром.
tr|Altın Kapaklı|Fırçalanmış altından açık, çift ekranlı bir cep oyunu; artı tuşu, kırmızı düğme ve iki hokkabaz LCD sahnesi.
uk|Золота розкладачка|Розкрита кишенькова гра з двома екранами зі шліфованого золота: хрестовина, червона кнопка й дві LCD-сцени з жонглером.
zh|金色翻盖机|拉丝金色的展开式双屏掌机，配有十字键、红色按钮和两幅杂耍液晶画面。
""")

_t("pad-lcd-pocket", """
en|Gold Faceplate|Flat red buttons set into brushed gold, with a plain black plastic cross pad like a classic pocket game.
ar|الواجهة الذهبية|أزرار حمراء مسطحة مثبتة في ذهب مصقول، مع لوحة اتجاهات من بلاستيك أسود بسيط مثل لعبة جيب كلاسيكية.
cs|Zlatý panel|Ploché červené knoflíky zasazené do kartáčovaného zlata a prostý černý plastový kříž jako u klasické kapesní hry.
de|Goldene Blende|Flache rote Knöpfe in gebürstetem Gold und ein schlichtes schwarzes Steuerkreuz aus Kunststoff wie bei einem klassischen Taschenspiel.
es|Frontal dorado|Botones rojos planos engastados en oro cepillado y una sencilla cruceta de plástico negro, como un clásico juego de bolsillo.
fa|رویه‌ی طلایی|دکمه‌های قرمز تخت در دل طلای برس‌خورده، با دکمه‌ی صلیبی ساده از پلاستیک سیاه، مثل یک بازی جیبی کلاسیک.
fr|Façade dorée|Boutons rouges plats sertis dans l'or brossé et une simple croix en plastique noir, comme un jeu de poche classique.
hi|सुनहरी फ़ेसप्लेट|ब्रश किए सोने में जड़े सपाट लाल बटन और सादा काला प्लास्टिक क्रॉस पैड, किसी क्लासिक पॉकेट गेम की तरह।
id|Panel Emas|Tombol merah datar tertanam di emas sikat, dengan tombol silang plastik hitam polos seperti gim saku klasik.
it|Frontale dorato|Tasti rossi piatti incastonati nell'oro spazzolato e una semplice croce in plastica nera, come un classico gioco tascabile.
ja|ゴールドフェイス|ヘアラインの金に埋め込まれた平らな赤いボタンと、素朴な黒い樹脂の十字キー。往年の携帯ゲームそのもの。
ko|골드 페이스플레이트|헤어라인 골드에 박힌 납작한 빨간 버튼과 소박한 검은 플라스틱 십자 패드. 클래식 휴대용 게임 그대로.
pl|Złoty panel|Płaskie czerwone przyciski osadzone w szczotkowanym złocie i prosty czarny plastikowy krzyżak jak w klasycznej grze kieszonkowej.
pt|Painel dourado|Botões vermelhos planos embutidos em ouro escovado e um simples direcional de plástico preto, como um clássico jogo de bolso.
ru|Золотая панель|Плоские красные кнопки в шлифованном золоте и простая чёрная пластиковая крестовина, как у классической карманной игры.
tr|Altın Panel|Fırçalanmış altına gömülü düz kırmızı düğmeler ve klasik bir cep oyunundaki gibi sade siyah plastik artı tuşu.
uk|Золота панель|Пласкі червоні кнопки, втоплені в шліфоване золото, і проста чорна пластикова хрестовина, як у класичній кишеньковій грі.
zh|金色面板|嵌在拉丝金面板上的扁平红色按键，配一枚朴素的黑色塑料十字键，就像经典掌上游戏。
""")

# ================================================================================================= pinball-dmd
_t("pinball-dmd", """
en|Backbox Amber|The amber dot-matrix of a pinball backbox running its attract shows: a bouncing ball, jackpot rings and star bursts, with pixel type.
ar|كهرمان الفليبر|شاشة نقطية كهرمانية لآلة الكرة والدبابيس تعرض عروضها: كرة ترتد وحلقات جائزة كبرى وانفجارات نجوم، مع خط بكسلي.
cs|Jantarový displej|Jantarový bodový displej pinballu a jeho ukázkové animace: skákající kulička, kruhy jackpotu a hvězdné výbuchy, pixelové písmo.
de|Bernstein-Anzeige|Die bernsteinfarbene Punktmatrix eines Flippers im Demo-Modus: springende Kugel, Jackpot-Ringe und Sternexplosionen, Pixelschrift.
es|Ámbar de marcador|La matriz de puntos ámbar de un pinball en modo demo: bola que rebota, anillos de jackpot y estallidos de estrellas, letra pixelada.
fa|کهربای نمایشگر|نمایشگر نقطه‌ای کهربایی پین‌بال در حالت نمایش: توپی که می‌جهد، حلقه‌های جک‌پات و انفجار ستاره‌ها، با قلم پیکسلی.
fr|Ambre du fronton|La matrice à points ambre d'un flipper en mode démo : bille qui rebondit, anneaux de jackpot et gerbes d'étoiles, police pixel.
hi|पिनबॉल एम्बर|पिनबॉल का एम्बर डॉट-मैट्रिक्स अपने डेमो शो चलाता हुआ: उछलती गेंद, जैकपॉट के छल्ले और तारों के धमाके, पिक्सेल अक्षर।
id|Amber Pinbal|Dot-matrix amber pinball yang memutar demo: bola memantul, cincin jackpot, dan ledakan bintang, dengan huruf piksel.
it|Ambra del display|La matrice a punti ambra di un flipper in modalità demo: pallina che rimbalza, anelli jackpot ed esplosioni di stelle, caratteri pixel.
ja|バックボックス・アンバー|ピンボールの琥珀色ドットマトリクスが流すデモ。跳ねるボール、ジャックポットの輪、星のバースト、ピクセル文字。
ko|백박스 앰버|핀볼의 호박색 도트 매트릭스 데모 쇼. 튀는 공, 잭팟 링과 별 폭발, 픽셀 글꼴.
pl|Bursztynowy wyświetlacz|Bursztynowa matryca punktowa pinballa w trybie pokazu: odbijająca się kulka, kręgi jackpotu i wybuchy gwiazd, pikselowa czcionka.
pt|Âmbar do placar|A matriz de pontos âmbar de um pinball em demonstração: bola quicando, anéis de jackpot e explosões de estrelas, letra pixelada.
ru|Янтарное табло|Янтарная точечная матрица пинбола в демо-режиме: прыгающий шар, кольца джекпота и звёздные вспышки, пиксельный шрифт.
tr|Kehribar Ekran|Langırt makinesinin kehribar nokta matrisi tanıtım gösterisinde: zıplayan top, ikramiye halkaları ve yıldız patlamaları, piksel yazı.
uk|Бурштинове табло|Бурштинова точкова матриця пінболу в демо-режимі: м'ячик, що підстрибує, кільця джекпоту й зоряні спалахи, піксельний шрифт.
zh|弹珠琥珀|弹珠台的琥珀色点阵正在播放演示：弹跳的球、大奖光环与星光迸发，搭配像素字体。
""")

_t("pinball-dmd-pro", """
en|Multiball|The whole table lit at once: chasing lane arrows, flashing bumpers, kicking flippers and three silver balls, with gel buttons.
ar|كرات متعددة|الطاولة كلها مضاءة دفعة واحدة: أسهم ممرات متلاحقة ومصدّات تومض ومضارب تركل وثلاث كرات فضية، مع أزرار هلامية.
cs|Multiball|Celý stůl rozsvícený najednou: běžící šipky drah, blikající bumpery, kopající flippery a tři stříbrné kuličky, gelová tlačítka.
de|Multiball|Der ganze Tisch leuchtet auf einmal: laufende Bahnpfeile, blitzende Bumper, schlagende Flipper und drei Silberkugeln, Gel-Buttons.
es|Multibola|Toda la mesa encendida a la vez: flechas que corren, bumpers que destellan, flippers que golpean y tres bolas plateadas.
fa|چندتوپی|کل میز یک‌جا روشن: پیکان‌های دونده، ضربه‌گیرهای چشمک‌زن، دسته‌های ضربه‌زن و سه توپ نقره‌ای، با دکمه‌های ژله‌ای.
fr|Multibille|Toute la table allumée d'un coup : flèches qui défilent, bumpers qui clignotent, flippers qui frappent et trois billes d'argent.
hi|मल्टीबॉल|पूरी टेबल एक साथ रोशन: दौड़ते लेन तीर, चमकते बम्पर, उछालते फ़्लिपर और तीन चाँदी जैसी गेंदें, जेल बटन।
id|Multibola|Seluruh meja menyala sekaligus: panah jalur berkejaran, bumper berkedip, flipper menendang, dan tiga bola perak.
it|Multiball|Tutto il tavolo acceso insieme: frecce che corrono, bumper lampeggianti, flipper che scattano e tre palline d'argento.
ja|マルチボール|台全体が一斉に点灯。走るレーン矢印、光るバンパー、跳ねるフリッパー、3つの銀のボールとジェルボタン。
ko|멀티볼|테이블 전체가 한꺼번에 점등. 달리는 레인 화살표, 번쩍이는 범퍼, 튕기는 플리퍼와 은빛 공 세 개, 젤 버튼.
pl|Multiball|Cały stół zapalony naraz: biegnące strzałki torów, migające bumpery, uderzające łapki i trzy srebrne kulki, żelowe przyciski.
pt|Multibola|A mesa inteira acesa: setas correndo nas pistas, bumpers piscando, flippers batendo e três bolas prateadas, botões de gel.
ru|Мультибол|Весь стол горит разом: бегущие стрелки дорожек, вспыхивающие бамперы, бьющие флипперы и три серебряных шара.
tr|Çoklu Top|Bütün masa aynı anda yanıyor: koşan şerit okları, parlayan tamponlar, vuran paletler ve üç gümüş top, jel düğmeler.
uk|Мультибол|Увесь стіл світиться разом: біжать стрілки доріжок, спалахують бампери, б'ють фліпери й котяться три срібні кульки.
zh|多球狂欢|整张台面同时点亮：跑动的通道箭头、闪烁的弹柱、击打的挡板和三颗银色钢珠，配上果冻按钮。
""")

_t("pinball-dmd-jackpot", """
en|Super Jackpot|An amber dot-matrix display flashes a jackpot score over a radial burst, with ball and player counters below.
ar|الجائزة الكبرى|شاشة نقطية كهرمانية تومض بنتيجة الجائزة الكبرى فوق انفجار شعاعي، مع عدّادي الكرات واللاعب في الأسفل.
cs|Super jackpot|Jantarový bodový displej bliká jackpotovým skóre nad paprsčitým zábleskem, dole počítadla míčků a hráče.
de|Super-Jackpot|Eine bernsteinfarbene Punktmatrix blitzt eine Jackpot-Punktzahl über einem Strahlenkranz, darunter Kugel- und Spielerzähler.
es|Superjackpot|Una matriz de puntos ámbar destella una puntuación de jackpot sobre un estallido radial, con contadores de bola y jugador.
fa|جک‌پات بزرگ|نمایشگر نقطه‌ای کهربایی امتیاز جک‌پات را روی انفجاری شعاعی می‌تاباند، با شمارنده‌های توپ و بازیکن در پایین.
fr|Super jackpot|Un afficheur à points ambré fait clignoter un score de jackpot sur une gerbe de rayons, avec compteurs de bille et de joueur.
hi|सुपर जैकपॉट|एम्बर डॉट-मैट्रिक्स डिस्प्ले किरणों के विस्फोट पर जैकपॉट स्कोर चमकाता है, नीचे गेंद और खिलाड़ी काउंटर।
id|Super Jackpot|Layar dot-matrix amber memancarkan skor jackpot di atas ledakan cahaya radial, dengan penghitung bola dan pemain di bawahnya.
it|Super jackpot|Un display a punti ambra fa lampeggiare un punteggio jackpot su una raggiera, con contatori di biglia e giocatore sotto.
ja|スーパージャックポット|放射状の光の上でアンバーのドットマトリクスがジャックポットのスコアを点滅。下にはボール数とプレイヤー表示。
ko|슈퍼 잭팟|호박빛 도트 매트릭스가 방사형 광선 위로 잭팟 점수를 번쩍이고, 아래에는 볼과 플레이어 카운터가 있습니다.
pl|Super jackpot|Bursztynowa matryca punktowa błyska wynikiem jackpota na tle promienistego wybuchu, a pod nią liczniki kulek i gracza.
pt|Super jackpot|Uma matriz de pontos âmbar pisca uma pontuação de jackpot sobre uma explosão radial, com contadores de bola e jogador abaixo.
ru|Суперджекпот|Янтарное точечное табло вспыхивает счётом джекпота на фоне лучей, внизу счётчики шаров и игрока.
tr|Süper Jackpot|Kehribar nokta vuruşlu ekran, ışınsal bir patlamanın üzerinde jackpot skorunu yakıp söndürüyor; altta top ve oyuncu sayaçları.
uk|Суперджекпот|Бурштинове точкове табло спалахує рахунком джекпоту на тлі променів, а внизу лічильники кульок і гравця.
zh|超级大奖|琥珀色点阵屏在放射光芒上闪出大奖分数，下方是球数与玩家计数。
""")

_t("pinball-dmd-playfield", """
en|Bumper Table|A violet pinball table: three pop bumpers, glowing lane arrows, rollover lamps, chrome flippers and a silver ball.
ar|طاولة المصدّات|طاولة فليبر بنفسجية: ثلاث مصدّات قافزة وأسهم ممرات متوهجة ومصابيح ومضارب كرومية وكرة فضية.
cs|Stůl s nárazníky|Fialový pinballový stůl: tři nárazníky, zářící šipky drah, kontrolky, chromované pálky a stříbrná kulička.
de|Bumper-Tisch|Ein violetter Flippertisch: drei Pop-Bumper, leuchtende Bahnpfeile, Rollover-Lampen, Chrom-Flipper und eine Silberkugel.
es|Mesa de bumpers|Una mesa de pinball violeta: tres bumpers, flechas de carril brillantes, luces de paso, flippers cromados y una bola plateada.
fa|میز ضربه‌گیرها|میز پین‌بال بنفش: سه ضربه‌گیر، پیکان‌های درخشان مسیر، لامپ‌های گذر، دسته‌های کرومی و یک توپ نقره‌ای.
fr|Table à bumpers|Une table de flipper violette : trois bumpers, flèches de couloir lumineuses, lampes de passage, batteurs chromés et bille d'argent.
hi|बंपर टेबल|बैंगनी पिनबॉल टेबल: तीन पॉप बंपर, चमकते लेन तीर, रोलओवर लैंप, क्रोम फ़्लिपर और चाँदी जैसी गेंद।
id|Meja Bumper|Meja pinbal ungu: tiga bumper, panah jalur yang menyala, lampu lintasan, flipper krom, dan bola perak.
it|Tavolo dei bumper|Un flipper viola: tre bumper, frecce di corsia luminose, lampade di passaggio, alette cromate e una biglia d'argento.
ja|バンパーテーブル|紫のピンボール台。三つのポップバンパー、光るレーン矢印、ロールオーバーランプ、クロームのフリッパーと銀の球。
ko|범퍼 테이블|보랏빛 핀볼 테이블. 세 개의 팝 범퍼, 빛나는 레인 화살표, 롤오버 램프, 크롬 플리퍼와 은빛 공.
pl|Stół z bumperami|Fioletowy stół flippera: trzy bumpery, świecące strzałki torów, lampki przejazdu, chromowane łapki i srebrna kulka.
pt|Mesa de bumpers|Uma mesa de pinball violeta: três bumpers, setas de pista brilhantes, luzes de passagem, flippers cromados e uma bola prateada.
ru|Стол с бамперами|Фиолетовый пинбольный стол: три бампера, светящиеся стрелки дорожек, лампы, хромированные флипперы и серебряный шар.
tr|Tampon Masası|Mor bir pinball masası: üç tampon, parlayan şerit okları, geçiş lambaları, krom paletler ve gümüş bir top.
uk|Стіл із бамперами|Фіолетовий пінбольний стіл: три бампери, сяйні стрілки доріжок, лампи, хромовані фліпери й срібна кулька.
zh|弹射器台面|紫色弹珠台：三个弹射器、发光的通道箭头、滚过灯、镀铬挡板与一颗银色钢珠。
""")

_t("pad-pinball-dmd", """
en|Pop Bumpers|Every button is a pop bumper: coloured skirt, chrome ring and a white cap that lights up when hit.
ar|مصدّات قافزة|كل زر مصدّ قافز: حافة ملونة وحلقة كرومية وغطاء أبيض يضيء عند الضرب.
cs|Nárazníky|Každé tlačítko je nárazník: barevná sukně, chromový prstenec a bílá čepička, která se při zásahu rozsvítí.
de|Pop-Bumper|Jede Taste ist ein Pop-Bumper: farbiger Rock, Chromring und eine weiße Kappe, die bei jedem Treffer aufleuchtet.
es|Bumpers|Cada botón es un bumper: faldón de color, aro cromado y una tapa blanca que se ilumina al golpearla.
fa|ضربه‌گیرها|هر دکمه یک ضربه‌گیر پین‌بال است: دامنه‌ی رنگی، حلقه‌ی کرومی و کلاهک سفیدی که با هر ضربه روشن می‌شود.
fr|Bumpers|Chaque bouton est un bumper : jupe colorée, anneau chromé et capuchon blanc qui s'allume à chaque touche.
hi|पॉप बंपर|हर बटन एक पॉप बंपर है: रंगीन घेरा, क्रोम रिंग और सफ़ेद टोपी जो हर टक्कर पर जल उठती है।
id|Bumper Pinbal|Setiap tombol adalah bumper: rok berwarna, cincin krom, dan tutup putih yang menyala saat ditekan.
it|Bumper|Ogni tasto è un bumper: gonnellino colorato, anello cromato e un cappuccio bianco che si accende a ogni colpo.
ja|ポップバンパー|どのボタンもポップバンパー。色付きのスカート、クロームのリング、当たると光る白いキャップ。
ko|팝 범퍼|모든 버튼이 팝 범퍼입니다. 컬러 스커트, 크롬 링, 누를 때마다 빛나는 하얀 캡.
pl|Bumpery|Każdy przycisk to bumper: kolorowa osłona, chromowany pierścień i biały kapturek, który rozbłyska przy trafieniu.
pt|Bumpers|Cada botão é um bumper: saia colorida, anel cromado e uma tampa branca que acende a cada toque.
ru|Бамперы|Каждая кнопка — пинбольный бампер: цветная юбка, хромированное кольцо и белый колпачок, вспыхивающий от удара.
tr|Tamponlar|Her düğme bir pinball tamponu: renkli etek, krom halka ve her vuruşta yanan beyaz başlık.
uk|Бампери|Кожна кнопка — пінбольний бампер: кольорова спідничка, хромоване кільце й білий ковпачок, що спалахує від удару.
zh|弹射器|每个按键都是一枚弹射器：彩色裙边、镀铬圆环和一触即亮的白色顶盖。
""")

# ================================================================================================= pursuit-heat
_t("pursuit-heat", """
en|Siren Amber|Sodium-amber highway nights with red and blue siren flashes, diagonal cut corners and bold condensed type.
ar|كهرمان الصافرات|ليالي طرق سريعة بلون الصوديوم الكهرماني مع ومضات صافرات حمراء وزرقاء وزوايا مشطوفة وخط عريض مضغوط.
cs|Jantar sirén|Noční dálnice v jantarovém světle sodíkových lamp, červenomodré záblesky sirén, šikmo seříznuté rohy a tučné úzké písmo.
de|Sirenen-Bernstein|Natriumgelbe Autobahnnächte mit roten und blauen Sirenenblitzen, schräg gekappten Ecken und fetter, schmaler Schrift.
es|Ámbar de sirena|Noches de autopista ámbar sodio con destellos de sirena rojos y azules, esquinas cortadas en diagonal y letra condensada.
fa|کهربای آژیر|شب‌های بزرگراه به رنگ کهربایی چراغ سدیمی، با برق آژیرهای قرمز و آبی، گوشه‌های اریب و حروف فشرده و پررنگ.
fr|Ambre sirène|Nuits d'autoroute ambre sodium, éclats de sirène rouges et bleus, coins coupés en biais et typo condensée bien grasse.
hi|सायरन एम्बर|सोडियम-एम्बर हाईवे की रातें, लाल-नीली सायरन चमक, तिरछे कटे कोने और मोटे संकरे अक्षर।
id|Amber Sirene|Malam jalan tol berwarna amber sodium dengan kilatan sirene merah dan biru, sudut terpotong miring, dan huruf ramping tebal.
it|Ambra sirena|Notti in autostrada color ambra al sodio, lampi di sirena rossi e blu, angoli tagliati in diagonale e caratteri condensati.
ja|サイレンアンバー|ナトリウム灯のアンバーに染まる夜の高速道路。赤と青のサイレンの閃光、斜めに切った角、太く細長い書体。
ko|사이렌 앰버|나트륨등 호박빛으로 물든 고속도로의 밤. 빨강·파랑 사이렌 섬광, 사선으로 잘린 모서리, 굵고 좁은 서체.
pl|Bursztyn syren|Bursztynowe noce na autostradzie w sodowym świetle, czerwono-niebieskie błyski syren, ścięte ukośnie rogi i gruby, wąski krój.
pt|Âmbar de sirene|Noites de rodovia em âmbar de sódio, com lampejos de sirene vermelhos e azuis, cantos cortados na diagonal e letras condensadas.
ru|Сирена и янтарь|Ночные трассы в янтарном свете натриевых ламп, красно-синие вспышки сирен, скошенные углы и жирный узкий шрифт.
tr|Siren Kehribarı|Sodyum kehribarı otoyol geceleri, kırmızı-mavi siren çakarları, çapraz kesik köşeler ve kalın dar yazı.
uk|Бурштин і сирени|Нічні траси в бурштиновому світлі натрієвих ламп, червоно-сині спалахи сирен, скошені кути й жирний вузький шрифт.
zh|警笛琥珀|钠灯琥珀色的高速公路之夜，红蓝警笛闪烁，斜切边角配上粗壮的窄体字。
""")

_t("pursuit-heat-pro", """
en|Showroom Cyan|A spotlit car-select stage in cyan and steel: glowing buttons, LED switches, glass headers and drifting sparks.
ar|سماوي صالة العرض|منصة اختيار سيارات تحت الأضواء بالسماوي والفولاذي: أزرار متوهجة ومفاتيح LED وعناوين زجاجية وشرر متطاير.
cs|Azurový showroom|Nasvícené pódium výběru vozu v azurové a oceli: zářící tlačítka, LED přepínače, skleněná záhlaví a poletující jiskry.
de|Showroom-Cyan|Eine beleuchtete Fahrzeugauswahl in Cyan und Stahl: leuchtende Buttons, LED-Schalter, gläserne Kopfzeilen und treibende Funken.
es|Cian de exposición|Un escenario de selección de coche en cian y acero bajo los focos: botones luminosos, interruptores LED, cabeceras de cristal y chispas.
fa|فیروزه‌ای نمایشگاه|سکوی انتخاب خودرو زیر نورافکن، فیروزه‌ای و فولادی: دکمه‌های درخشان، کلیدهای LED، سربرگ‌های شیشه‌ای و جرقه‌های شناور.
fr|Cyan d'exposition|Une scène de choix de voiture sous les projecteurs, cyan et acier : boutons lumineux, interrupteurs LED, en-têtes en verre et étincelles.
hi|शोरूम सियान|स्पॉटलाइट में कार चुनने का मंच, सियान और स्टील में: चमकते बटन, LED स्विच, काँच जैसे हेडर और तैरती चिंगारियाँ।
id|Sian Ruang Pamer|Panggung pilih mobil di bawah sorot lampu dalam sian dan baja: tombol menyala, saklar LED, header kaca, dan percikan melayang.
it|Ciano da salone|Un palco di selezione auto sotto i riflettori in ciano e acciaio: pulsanti luminosi, interruttori LED, intestazioni in vetro e scintille.
ja|ショールームシアン|スポットライトが照らすシアンとスチールの車選択ステージ。光るボタン、LEDスイッチ、ガラスのヘッダー、漂う火花。
ko|쇼룸 시안|스포트라이트가 비추는 시안과 스틸의 차량 선택 무대. 빛나는 버튼, LED 스위치, 유리 헤더, 흩날리는 불꽃.
pl|Cyjan salonu|Oświetlona scena wyboru auta w cyjanie i stali: świecące przyciski, przełączniki LED, szklane nagłówki i unoszące się iskry.
pt|Ciano de vitrine|Um palco de seleção de carro sob holofotes em ciano e aço: botões brilhantes, chaves de LED, cabeçalhos de vidro e faíscas.
ru|Голубой шоурум|Подиум выбора машины под софитами в голубом и стали: светящиеся кнопки, LED-переключатели, стеклянные заголовки и искры.
tr|Galeri Camgöbeği|Spot ışıkları altında camgöbeği ve çelik bir araç seçim sahnesi: parlayan düğmeler, LED anahtarlar, cam başlıklar ve kıvılcımlar.
uk|Блакитний шоурум|Подіум вибору авто під софітами в блакитному й сталі: сяйні кнопки, LED-перемикачі, скляні заголовки й летючі іскри.
zh|展厅青蓝|聚光灯下青色与钢灰的选车舞台：发光按钮、LED开关、玻璃标题栏和飘散的火花。
""")

_t("pursuit-heat-chase", """
en|Highway Pursuit|A low car tears down a hazy highway as siren lights close in, with a speedometer, pursuit bar and nitro gauge.
ar|مطاردة على الطريق السريع|سيارة منخفضة تنطلق على طريق ضبابي والصافرات تقترب، مع عداد سرعة وشريط مطاردة ومؤشر نيترو.
cs|Honička na dálnici|Nízký vůz se řítí zamlženou dálnicí a světla sirén se blíží; tachometr, ukazatel pronásledování a nitro.
de|Autobahn-Verfolgung|Ein flacher Wagen rast über eine dunstige Autobahn, Sirenen rücken näher; mit Tacho, Verfolgungsbalken und Nitro-Anzeige.
es|Persecución en autopista|Un coche bajo vuela por una autopista brumosa mientras se acercan las sirenas, con velocímetro, barra de persecución y nitro.
fa|تعقیب در بزرگراه|خودرویی کوتاه در بزرگراهی مه‌آلود می‌تازد و چراغ آژیرها نزدیک می‌شوند؛ با سرعت‌سنج، نوار تعقیب و نشانگر نیترو.
fr|Poursuite sur l'autoroute|Une voiture basse fonce sur une autoroute brumeuse, sirènes aux trousses, avec compteur, jauge de poursuite et nitro.
hi|हाईवे का पीछा|धुंधले हाईवे पर एक नीची कार दौड़ती है और सायरन पास आते हैं, साथ में स्पीडोमीटर, पीछा बार और नाइट्रो गेज।
id|Kejaran Jalan Tol|Mobil ceper melesat di jalan tol berkabut saat lampu sirene mendekat, dengan spidometer, bar kejaran, dan pengukur nitro.
it|Inseguimento in autostrada|Un'auto bassa sfreccia su un'autostrada nebbiosa mentre le sirene si avvicinano, con tachimetro, barra d'inseguimento e nitro.
ja|ハイウェイ追走劇|かすむ高速道路を低い車が駆け抜け、サイレンの光が迫る。スピードメーター、追跡バー、ニトロゲージ付き。
ko|고속도로 추격전|흐릿한 고속도로를 낮은 차가 질주하고 사이렌 불빛이 다가옵니다. 속도계, 추격 게이지, 니트로 게이지까지.
pl|Pościg na autostradzie|Niskie auto pędzi zamgloną autostradą, a światła syren się zbliżają; prędkościomierz, pasek pościgu i wskaźnik nitro.
pt|Perseguição na rodovia|Um carro rebaixado dispara por uma rodovia enevoada enquanto as sirenes se aproximam, com velocímetro, barra de perseguição e nitro.
ru|Погоня по трассе|Низкая машина мчится по туманной трассе, а мигалки всё ближе; спидометр, шкала погони и датчик нитро.
tr|Otoyol Takibi|Alçak bir araba puslu otoyolda uçarken siren ışıkları yaklaşıyor; hız göstergesi, takip çubuğu ve nitro göstergesi.
uk|Погоня трасою|Низька автівка мчить туманною трасою, а мигалки все ближче; спідометр, шкала погоні й датчик нітро.
zh|高速追击|低趴跑车在雾蒙蒙的公路上疾驰，警灯步步逼近，配有速度表、追捕条和氮气表。
""")

_t("pursuit-heat-car-select", """
en|Car Select|A coupe on a spotlit turntable between selection arrows, with tabs above and yellow stat bars below.
ar|اختيار السيارة|سيارة كوبيه على منصة دوارة تحت الأضواء بين أسهم الاختيار، مع تبويبات في الأعلى وأشرطة إحصاءات صفراء في الأسفل.
cs|Výběr vozu|Kupé na nasvícené otočné plošině mezi šipkami výběru, nahoře záložky a dole žluté pruhy parametrů.
de|Fahrzeugwahl|Ein Coupé auf einer beleuchteten Drehscheibe zwischen Auswahlpfeilen, oben Reiter, unten gelbe Werte-Balken.
es|Elige coche|Un cupé sobre una plataforma giratoria iluminada entre flechas de selección, con pestañas arriba y barras amarillas de atributos.
fa|انتخاب خودرو|یک کوپه روی سکوی چرخانِ زیر نورافکن میان پیکان‌های انتخاب، با زبانه‌ها در بالا و نوارهای زرد مشخصات در پایین.
fr|Choix du bolide|Un coupé sur un plateau tournant éclairé entre deux flèches, avec onglets en haut et barres de stats jaunes en bas.
hi|कार चुनें|स्पॉटलाइट में घूमते मंच पर एक कूपे, चयन तीरों के बीच; ऊपर टैब और नीचे पीले स्टैट बार।
id|Pilih Mobil|Sebuah coupe di atas meja putar bersorot lampu di antara panah pilihan, dengan tab di atas dan bar statistik kuning di bawah.
it|Scelta auto|Una coupé su una pedana girevole illuminata tra le frecce di selezione, con schede in alto e barre gialle delle statistiche.
ja|カーセレクト|スポットライトの回転台に載ったクーペと左右の選択矢印。上にタブ、下に黄色の性能バー。
ko|차량 선택|스포트라이트 받는 회전대 위의 쿠페와 선택 화살표. 위에는 탭, 아래에는 노란 능력치 막대.
pl|Wybór auta|Coupé na oświetlonej obrotnicy między strzałkami wyboru, z zakładkami u góry i żółtymi paskami osiągów na dole.
pt|Escolha o carro|Um cupê numa plataforma giratória iluminada entre setas de seleção, com abas em cima e barras amarelas de atributos embaixo.
ru|Выбор машины|Купе на освещённом поворотном круге между стрелками выбора, сверху вкладки, снизу жёлтые полосы характеристик.
tr|Araç Seçimi|Seçim okları arasında spot ışıklı döner platformda bir coupe; üstte sekmeler, altta sarı özellik çubukları.
uk|Вибір авто|Купе на освітленому поворотному колі між стрілками вибору, згори вкладки, знизу жовті смуги характеристик.
zh|选择赛车|聚光转台上的一辆双门跑车，两侧是选择箭头，上方标签栏，下方黄色性能条。
""")

_t("pad-pursuit-heat", """
en|Light Bar|Red-and-blue siren lenses with fresnel ridges and chrome rims that flare brighter on every press.
ar|شريط الأضواء|عدسات صافرات حمراء وزرقاء بحزوز فرينل وحواف كرومية، تتوهج أكثر مع كل ضغطة.
cs|Majáky|Červenomodré čočky sirén s Fresnelovým vroubkováním a chromovanými lemy, které se při každém stisku rozzáří.
de|Lichtbalken|Rot-blaue Sirenengläser mit Fresnel-Rillen und Chromrand, die bei jedem Druck heller aufflammen.
es|Barra de luces|Lentes de sirena rojas y azules con estrías Fresnel y aros cromados que destellan más con cada pulsación.
fa|چراغ گردان|عدسی‌های آژیر قرمز و آبی با شیارهای فرنل و لبه‌های کرومی که با هر لمس پرنورتر می‌شوند.
fr|Rampe lumineuse|Optiques de sirène rouges et bleues à stries de Fresnel et cerclage chromé, qui s'embrasent à chaque pression.
hi|लाइट बार|फ़्रेनेल धारियों और क्रोम किनारों वाले लाल-नीले सायरन लेंस, जो हर दबाव पर और तेज़ चमकते हैं।
id|Lampu Rotator|Lensa sirene merah-biru dengan alur fresnel dan bingkai krom yang menyala makin terang setiap ditekan.
it|Lampeggianti|Lenti da sirena rosse e blu con rigature di Fresnel e bordi cromati che si accendono di più a ogni pressione.
ja|ライトバー|フレネルの溝とクロームの縁を持つ赤と青のサイレンレンズ。押すたびに一段と明るく光る。
ko|경광등|프레넬 홈과 크롬 테두리를 두른 빨강·파랑 사이렌 렌즈. 누를 때마다 더 밝게 번쩍입니다.
pl|Belka świetlna|Czerwono-niebieskie klosze syren z rowkami Fresnela i chromowanymi obwódkami, które rozbłyskują przy każdym naciśnięciu.
pt|Giroflex|Lentes de sirene vermelhas e azuis com sulcos de Fresnel e aros cromados que brilham mais a cada toque.
ru|Мигалка|Красно-синие линзы сирены с рифлением Френеля и хромированными ободками, вспыхивающие ярче при каждом нажатии.
tr|Tepe Lambası|Fresnel oluklu, krom çerçeveli kırmızı-mavi siren lensleri; her basışta daha parlak yanıyor.
uk|Мигалка|Червоно-сині лінзи сирени з рифленням Френеля й хромованими обідками, що спалахують яскравіше з кожним натиском.
zh|警灯排|红蓝警笛灯罩带菲涅尔纹路与镀铬边框，每次按下都更亮地闪起。
""")

# ================================================================================================= open-city
_t("open-city", """
en|Open City|A sprawling city at night across the river: lit towers, streaming freeway lights, a helicopter searchlight, white tabs and money green.
ar|المدينة المفتوحة|مدينة مترامية ليلًا على الضفة الأخرى من النهر: أبراج مضيئة وأضواء طريق سريع وكشاف مروحية وألسنة بيضاء ولمسات خضراء.
cs|Otevřené město|Rozlehlé noční město za řekou: rozsvícené věže, proudy světel na dálnici, reflektor vrtulníku, bílé karty a zelená barvy peněz.
de|Offene Stadt|Eine riesige Stadt bei Nacht jenseits des Flusses: helle Türme, Lichterströme, ein Helikopter-Scheinwerfer, weiße Tabs und Geldgrün.
es|Ciudad abierta|Una ciudad inmensa de noche al otro lado del río: torres iluminadas, luces de autopista, el foco de un helicóptero y verde dinero.
fa|شهر باز|شهری پهناور در شب آن سوی رود: برج‌های روشن، جریان نور بزرگراه، نورافکن بالگرد، زبانه‌های سفید و سبزِ رنگ پول.
fr|Ville ouverte|Une ville immense la nuit, de l'autre côté du fleuve : tours éclairées, flots de phares, projecteur d'hélicoptère et vert billet.
hi|खुला शहर|नदी के उस पार रात में फैला शहर: जगमगाती इमारतें, हाईवे की बहती रोशनियाँ, हेलीकॉप्टर की सर्चलाइट, सफ़ेद टैब और हरा।
id|Kota Terbuka|Kota luas di malam hari di seberang sungai: menara bercahaya, lampu jalan tol, lampu sorot helikopter, tab putih, dan hijau uang.
it|Città aperta|Una metropoli notturna oltre il fiume: torri illuminate, fiumi di fari, il faro di un elicottero, schede bianche e verde banconota.
ja|オープンシティ|川向こうに広がる夜の大都市。灯る高層ビル、流れるハイウェイの光、ヘリのサーチライト、白いタブとマネーグリーン。
ko|오픈 시티|강 건너 펼쳐진 밤의 대도시. 불 켜진 빌딩, 흐르는 고속도로 불빛, 헬기 탐조등, 흰 탭과 돈다발 같은 초록.
pl|Otwarte miasto|Rozległe miasto nocą za rzeką: oświetlone wieżowce, strumienie świateł autostrady, reflektor helikoptera, białe karty i zieleń.
pt|Cidade aberta|Uma cidade imensa à noite do outro lado do rio: torres acesas, luzes da via expressa, holofote de helicóptero e verde-dinheiro.
ru|Открытый город|Огромный ночной город за рекой: светящиеся башни, потоки фар, прожектор вертолёта, белые вкладки и зелёный цвет денег.
tr|Açık Şehir|Nehrin karşısında gece uzanan dev şehir: ışıklı kuleler, otoyolda akan farlar, helikopter projektörü, beyaz sekmeler ve para yeşili.
uk|Відкрите місто|Величезне нічне місто за річкою: освітлені вежі, потоки фар на естакаді, прожектор гелікоптера, білі вкладки й зелений колір грошей.
zh|开放都市|河对岸铺展的夜色大都市：灯火通明的高楼、流动的车灯、直升机探照灯、白色标签和钞票绿。
""")

_t("open-city-pro", """
en|Radio Sunset|A palm-lined promenade at sunset: a banded sun, glittering sea and neon, warm orange and pink, glowing buttons and gradient headers.
ar|غروب الراديو|كورنيش تصطف عليه النخيل عند الغروب: شمس مخططة وبحر متلألئ ونيون، برتقالي ووردي دافئ، وأزرار متوهجة وعناوين متدرجة.
cs|Rádio při západu|Promenáda s palmami při západu slunce: pruhované slunce, třpytivé moře a neony, teplá oranžová a růžová, zářící tlačítka.
de|Radio-Abendrot|Eine Palmenpromenade bei Sonnenuntergang: gestreifte Sonne, glitzerndes Meer und Neon, warmes Orange und Pink, leuchtende Buttons.
es|Radio al atardecer|Un paseo con palmeras al atardecer: sol a franjas, mar brillante y neón, naranja y rosa cálidos, botones luminosos y degradados.
fa|غروب رادیو|گذرگاهی ساحلی با نخل‌ها در غروب: خورشید راه‌راه، دریای درخشان و نئون، نارنجی و صورتی گرم، دکمه‌های درخشان و سربرگ گرادیانی.
fr|Radio au couchant|Une promenade bordée de palmiers au couchant : soleil rayé, mer scintillante et néons, orange et rose chauds, boutons lumineux.
hi|रेडियो सूर्यास्त|सूर्यास्त में ताड़ से सजी सैरगाह: धारीदार सूरज, झिलमिलाता समुद्र और नियॉन, गर्म नारंगी और गुलाबी, चमकते बटन।
id|Radio Senja|Promenade berjajar palem saat senja: matahari bergaris, laut berkilau dan neon, oranye dan merah muda hangat, tombol menyala.
it|Radio al tramonto|Un lungomare di palme al tramonto: sole a fasce, mare scintillante e neon, arancio e rosa caldi, pulsanti luminosi e sfumature.
ja|レディオサンセット|夕暮れのヤシ並木のプロムナード。縞模様の太陽、きらめく海とネオン、温かなオレンジとピンク、光るボタン。
ko|라디오 선셋|노을 진 야자수 산책로. 줄무늬 태양, 반짝이는 바다와 네온, 따뜻한 오렌지와 핑크, 빛나는 버튼과 그라데이션 헤더.
pl|Radio o zachodzie|Promenada z palmami o zachodzie: pasiaste słońce, lśniące morze i neony, ciepły pomarańcz i róż, świecące przyciski.
pt|Rádio ao pôr do sol|Um calçadão de palmeiras ao pôr do sol: sol em faixas, mar cintilante e neon, laranja e rosa quentes, botões brilhantes.
ru|Радио на закате|Набережная с пальмами на закате: полосатое солнце, сверкающее море и неон, тёплые оранжевый и розовый, светящиеся кнопки.
tr|Radyo Gün Batımı|Gün batımında palmiyeli sahil yolu: çizgili güneş, parıldayan deniz ve neon, sıcak turuncu ve pembe, parlayan düğmeler.
uk|Радіо на заході сонця|Набережна з пальмами на заході сонця: смугасте сонце, мерехтливе море й неон, теплі помаранчевий і рожевий, сяйні кнопки.
zh|电台日落|日落时分的棕榈海滨大道：条纹太阳、波光粼粼的海与霓虹，温暖的橙与粉，发光按钮和渐变标题。
""")

_t("open-city-pause-map", """
en|City Map|A dark satellite map of an island city: street grid, highways, mission blips, a purple GPS route and a legend.
ar|خريطة المدينة|خريطة أقمار صناعية داكنة لمدينة على جزيرة: شبكة شوارع وطرق سريعة وعلامات مهام ومسار GPS بنفسجي ومفتاح للرموز.
cs|Mapa města|Tmavá satelitní mapa ostrovního města: síť ulic, dálnice, značky misí, fialová trasa GPS a legenda.
de|Stadtkarte|Eine dunkle Satellitenkarte einer Inselstadt: Straßenraster, Highways, Missionsmarker, eine violette GPS-Route und eine Legende.
es|Mapa de la ciudad|Un mapa satelital oscuro de una ciudad isleña: cuadrícula de calles, autopistas, marcas de misión, ruta GPS morada y leyenda.
fa|نقشه‌ی شهر|نقشه‌ی ماهواره‌ای تیره‌ی شهری جزیره‌ای: شبکه‌ی خیابان‌ها، بزرگراه‌ها، نشانگرهای مأموریت، مسیر بنفش GPS و راهنمای نقشه.
fr|Plan de la ville|Une carte satellite sombre d'une ville insulaire : rues en damier, autoroutes, icônes de mission, itinéraire GPS violet et légende.
hi|शहर का नक्शा|एक द्वीप-शहर का गहरा सैटेलाइट नक्शा: सड़कों का ग्रिड, हाईवे, मिशन चिह्न, बैंगनी GPS रास्ता और संकेत-सूची।
id|Peta Kota|Peta satelit gelap sebuah kota pulau: kisi jalan, jalan tol, penanda misi, rute GPS ungu, dan legenda.
it|Mappa della città|Una mappa satellitare scura di una città su un'isola: griglia di strade, superstrade, icone missione, percorso GPS viola e legenda.
ja|シティマップ|島の街を映す暗い衛星マップ。碁盤の目の街路、幹線道路、ミッションのアイコン、紫のGPSルート、凡例。
ko|도시 지도|섬 도시의 어두운 위성 지도. 바둑판 거리, 고속도로, 미션 아이콘, 보라색 GPS 경로와 범례.
pl|Mapa miasta|Ciemna mapa satelitarna miasta na wyspie: siatka ulic, autostrady, znaczniki misji, fioletowa trasa GPS i legenda.
pt|Mapa da cidade|Um mapa de satélite escuro de uma cidade-ilha: malha de ruas, rodovias, ícones de missão, rota de GPS roxa e legenda.
ru|Карта города|Тёмная спутниковая карта островного города: сетка улиц, шоссе, метки заданий, фиолетовый GPS-маршрут и легенда.
tr|Şehir Haritası|Bir ada şehrinin koyu uydu haritası: sokak ızgarası, otoyollar, görev işaretleri, mor GPS rotası ve lejant.
uk|Мапа міста|Темна супутникова мапа острівного міста: сітка вулиць, шосе, позначки завдань, фіолетовий GPS-маршрут і легенда.
zh|城市地图|岛屿城市的深色卫星地图：棋盘街道、高速公路、任务标记、紫色GPS路线和图例。
""")

_t("open-city-radio-wheel", """
en|Radio Wheel|A ring of station icons hovers over a blurred palm skyline at dusk, the selected station pulsing in pink.
ar|عجلة الراديو|حلقة من أيقونات المحطات تطفو فوق أفق نخيل ضبابي عند الغسق، والمحطة المختارة تنبض بالوردي.
cs|Kolo rádia|Prstenec ikon stanic se vznáší nad rozmazanými palmami za soumraku a vybraná stanice pulzuje růžově.
de|Radio-Rad|Ein Ring aus Sender-Symbolen schwebt über einer verschwommenen Palmen-Skyline in der Dämmerung, der gewählte Sender pulsiert pink.
es|Rueda de radio|Un anillo de iconos de emisoras flota sobre un horizonte borroso de palmeras al anochecer, con la elegida latiendo en rosa.
fa|چرخ رادیو|حلقه‌ای از نمادهای ایستگاه بر فراز افقِ تارِ نخل‌ها در غروب شناور است و ایستگاه انتخابی صورتی می‌تپد.
fr|Roue radio|Un anneau d'icônes de stations flotte sur une ligne de palmiers floue au crépuscule, la station choisie pulsant en rose.
hi|रेडियो व्हील|शाम को धुंधले ताड़ों के ऊपर तैरता स्टेशन आइकनों का घेरा, चुना हुआ स्टेशन गुलाबी रंग में धड़कता है।
id|Roda Radio|Cincin ikon stasiun melayang di atas siluet palem yang buram saat senja, stasiun terpilih berdenyut merah muda.
it|Ruota radio|Un anello di icone delle stazioni fluttua su uno skyline sfocato di palme al crepuscolo, con quella scelta che pulsa in rosa.
ja|ラジオホイール|夕暮れにぼやけるヤシの街並みの上に局アイコンの輪が浮かび、選んだ局がピンクに脈打つ。
ko|라디오 휠|해 질 녘 흐릿한 야자수 스카이라인 위로 방송국 아이콘 고리가 떠 있고, 선택한 채널이 분홍빛으로 고동칩니다.
pl|Koło radia|Pierścień ikon stacji unosi się nad rozmytą linią palm o zmierzchu, a wybrana stacja pulsuje na różowo.
pt|Roda do rádio|Um anel de ícones de estações flutua sobre um horizonte desfocado de palmeiras ao entardecer, a escolhida pulsando em rosa.
ru|Колесо радио|Кольцо значков радиостанций парит над размытыми пальмами в сумерках, выбранная станция пульсирует розовым.
tr|Radyo Çarkı|Alacakaranlıkta bulanık palmiye siluetinin üzerinde istasyon simgelerinden bir halka; seçili istasyon pembe nabız gibi atıyor.
uk|Колесо радіостанцій|Кільце значків радіостанцій ширяє над розмитими пальмами в сутінках, а обрана станція пульсує рожевим.
zh|电台轮盘|一圈电台图标悬浮在暮色中模糊的棕榈天际线上，选中的频道闪着粉色脉动。
""")

# ================================================================================================= command-window
_t("command-window", """
en|Command Window|Classic blue menu windows with white borders and gold highlights, straight from a 16-bit turn-based battle.
ar|نافذة الأوامر|نوافذ قوائم زرقاء كلاسيكية بحواف بيضاء ولمسات ذهبية، مباشرة من معركة أدوار بأسلوب 16 بت.
cs|Příkazové okno|Klasická modrá okna nabídek s bílými okraji a zlatými akcenty, jako vystřižená z tahové bitvy 16bitové éry.
de|Befehlsfenster|Klassische blaue Menüfenster mit weißem Rahmen und goldenen Akzenten, direkt aus einem rundenbasierten 16-Bit-Kampf.
es|Ventana de comandos|Clásicas ventanas de menú azules con bordes blancos y toques dorados, sacadas de un combate por turnos de 16 bits.
fa|پنجره‌ی فرمان|پنجره‌های آبی کلاسیک منو با حاشیه‌ی سفید و نکات طلایی، درست از دل یک نبرد نوبتی ۱۶ بیتی.
fr|Fenêtre de commandes|Les fenêtres de menu bleues classiques, bordure blanche et touches dorées, tout droit d'un combat au tour par tour 16 bits.
hi|कमांड विंडो|सफ़ेद किनारों और सुनहरे हाइलाइट वाली क्लासिक नीली मेन्यू विंडो, सीधे 16-बिट टर्न-बेस्ड लड़ाई से।
id|Jendela Perintah|Jendela menu biru klasik berbingkai putih dengan sorotan emas, langsung dari pertarungan bergiliran 16-bit.
it|Finestra dei comandi|Classiche finestre di menu blu con bordo bianco e tocchi dorati, uscite da una battaglia a turni a 16 bit.
ja|コマンドウィンドウ|白枠と金のハイライトをまとった青いメニューウィンドウ。16ビット時代のターン制バトルそのまま。
ko|커맨드 윈도우|흰 테두리와 금빛 포인트의 클래식 파란 메뉴 창. 16비트 턴제 전투에서 그대로 옮겨 왔습니다.
pl|Okno poleceń|Klasyczne niebieskie okna menu z białą ramką i złotymi akcentami, prosto z 16-bitowej walki turowej.
pt|Janela de comandos|Clássicas janelas de menu azuis com bordas brancas e toques dourados, direto de uma batalha por turnos de 16 bits.
ru|Окно команд|Классические синие окна меню с белой рамкой и золотыми акцентами — прямо из пошаговой битвы 16-битной эпохи.
tr|Komut Penceresi|Beyaz çerçeveli, altın vurgulu klasik mavi menü pencereleri; doğrudan 16 bitlik sıra tabanlı bir savaştan.
uk|Вікно команд|Класичні сині вікна меню з білою рамкою й золотими акцентами — просто з покрокової битви 16-бітної доби.
zh|指令窗口|白边框配金色点缀的经典蓝色菜单窗口，仿佛直接取自16位时代的回合制战斗。
""")

_t("command-window-pro", """
en|Crystal Shrine|A glowing crystal in a starlit shrine: gold and ice-blue accents, glass cards, elegant serif type and fireflies.
ar|محراب البلّورة|بلّورة متوهجة في محراب تحت النجوم: لمسات ذهبية وزرقاء جليدية وبطاقات زجاجية وخط مذيّل أنيق ويراعات.
cs|Svatyně krystalu|Zářící krystal ve svatyni pod hvězdami: zlaté a ledově modré akcenty, skleněné karty, elegantní patkové písmo a světlušky.
de|Kristallschrein|Ein leuchtender Kristall in einem Sternenschrein: Gold und Eisblau, gläserne Karten, elegante Serifenschrift und Glühwürmchen.
es|Santuario del cristal|Un cristal luminoso en un santuario estrellado: oro y azul hielo, tarjetas de vidrio, elegante letra con serifa y luciérnagas.
fa|معبد بلور|بلوری درخشان در معبدی زیر ستارگان: رنگ‌های طلایی و آبی یخی، کارت‌های شیشه‌ای، حروف سریف ظریف و کرم‌های شب‌تاب.
fr|Sanctuaire du cristal|Un cristal lumineux dans un sanctuaire étoilé : or et bleu glacier, cartes de verre, élégante typo à empattements et lucioles.
hi|क्रिस्टल मंदिर|तारों भरे मंदिर में दमकता क्रिस्टल: सुनहरे और बर्फ़ीले नीले रंग, काँच के कार्ड, सुरुचिपूर्ण सेरिफ़ अक्षर और जुगनू।
id|Kuil Kristal|Kristal bercahaya di kuil berbintang: aksen emas dan biru es, kartu kaca, huruf serif yang anggun, dan kunang-kunang.
it|Santuario del cristallo|Un cristallo luminoso in un santuario stellato: oro e azzurro ghiaccio, schede di vetro, elegante carattere con grazie e lucciole.
ja|クリスタルの祠|星空の祠に輝くクリスタル。金とアイスブルーの差し色、ガラスのカード、優雅なセリフ体、舞うホタル。
ko|크리스탈 성소|별빛 성소에서 빛나는 크리스탈. 금색과 얼음빛 파랑, 유리 카드, 우아한 세리프 서체, 반딧불이.
pl|Kryształowe sanktuarium|Lśniący kryształ w gwiezdnym sanktuarium: złoto i lodowy błękit, szklane karty, elegancki szeryfowy krój i świetliki.
pt|Santuário do cristal|Um cristal brilhante num santuário estrelado: ouro e azul-gelo, cartões de vidro, elegante tipografia serifada e vaga-lumes.
ru|Святилище кристалла|Сияющий кристалл в звёздном святилище: золото и ледяная синева, стеклянные карточки, изящный шрифт с засечками и светлячки.
tr|Kristal Tapınağı|Yıldızlı bir tapınakta parlayan kristal: altın ve buz mavisi vurgular, cam kartlar, zarif tırnaklı yazı ve ateş böcekleri.
uk|Святиня кристала|Сяйний кристал у зоряній святині: золото й крижана блакить, скляні картки, вишуканий шрифт із зарубками та світлячки.
zh|水晶神殿|星光神殿中发光的水晶：金色与冰蓝点缀、玻璃卡片、优雅衬线字体和萤火虫。
""")

_t("command-window-battle", """
en|Turn-Based Battle|Pixel mountains, a castle and green fields above classic blue command windows with HP counters and gauges.
ar|معركة بالأدوار|جبال بكسلية وقلعة وحقول خضراء فوق نوافذ أوامر زرقاء كلاسيكية مع عدادات النقاط ومقاييس الطاقة.
cs|Tahová bitva|Pixelové hory, hrad a zelené pláně nad klasickými modrými příkazovými okny s ukazateli zdraví a měřidly.
de|Rundenkampf|Pixelberge, eine Burg und grüne Felder über klassischen blauen Befehlsfenstern mit Trefferpunkten und Leisten.
es|Combate por turnos|Montañas pixeladas, un castillo y prados verdes sobre clásicas ventanas de comandos azules con PV y barras.
fa|نبرد نوبتی|کوه‌های پیکسلی، یک قلعه و دشت‌های سبز بالای پنجره‌های آبی کلاسیک فرمان با شمارنده‌های جان و نوارها.
fr|Combat au tour par tour|Montagnes en pixels, un château et des prés verts au-dessus de fenêtres de commandes bleues avec PV et jauges.
hi|बारी-बारी की लड़ाई|पिक्सेल पहाड़, एक क़िला और हरे मैदान, नीचे HP गिनती और गेज वाली क्लासिक नीली कमांड विंडो।
id|Pertarungan Bergiliran|Gunung piksel, sebuah kastel, dan padang hijau di atas jendela perintah biru klasik dengan angka HP dan pengukur.
it|Battaglia a turni|Montagne in pixel, un castello e prati verdi sopra classiche finestre di comando blu con PV e barre.
ja|ターン制バトル|ピクセルの山並みと城、緑の草原。その下にHPの数値とゲージが並ぶ、おなじみの青いコマンドウィンドウ。
ko|턴제 전투|픽셀 산맥과 성, 초록 들판 아래로 HP 수치와 게이지가 담긴 클래식 파란 커맨드 창.
pl|Walka turowa|Pikselowe góry, zamek i zielone łąki nad klasycznymi niebieskimi oknami poleceń z punktami życia i paskami.
pt|Batalha por turnos|Montanhas em pixel, um castelo e campos verdes sobre clássicas janelas de comando azuis com PV e barras.
ru|Пошаговая битва|Пиксельные горы, замок и зелёные поля над классическими синими окнами команд с очками здоровья и шкалами.
tr|Sıra Tabanlı Savaş|Piksel dağlar, bir kale ve yeşil çayırlar; altında can puanları ve göstergelerle klasik mavi komut pencereleri.
uk|Покрокова битва|Піксельні гори, замок і зелені луки над класичними синіми вікнами команд з очками здоров'я та шкалами.
zh|回合制战斗|像素山脉、城堡与绿色原野，下方是显示HP数值和槽条的经典蓝色指令窗口。
""")

_t("command-window-crystal", """
en|Floating Crystal|A giant glowing crystal hovers over a stone pedestal in a starlit shrine, surrounded by ice-blue shards.
ar|البلّورة الطافية|بلّورة عملاقة متوهجة تطفو فوق قاعدة حجرية في محراب تحت النجوم، تحيط بها شظايا زرقاء جليدية.
cs|Vznášející se krystal|Obří zářící krystal se vznáší nad kamenným podstavcem ve svatyni pod hvězdami, obklopený ledově modrými střepy.
de|Schwebender Kristall|Ein riesiger leuchtender Kristall schwebt über einem Steinsockel in einem Sternenschrein, umringt von eisblauen Splittern.
es|Cristal flotante|Un enorme cristal luminoso flota sobre un pedestal de piedra en un santuario estrellado, rodeado de esquirlas azul hielo.
fa|بلور معلق|بلوری عظیم و درخشان بالای سکویی سنگی در معبدی پرستاره شناور است و تکه‌های آبی یخی گرداگردش.
fr|Cristal flottant|Un cristal géant et lumineux flotte au-dessus d'un socle de pierre dans un sanctuaire étoilé, entouré d'éclats bleu glacier.
hi|तैरता क्रिस्टल|तारों भरे मंदिर में पत्थर की चौकी के ऊपर तैरता एक विशाल चमकता क्रिस्टल, चारों ओर बर्फ़ीले नीले टुकड़े।
id|Kristal Melayang|Kristal raksasa bercahaya melayang di atas alas batu di kuil berbintang, dikelilingi serpihan biru es.
it|Cristallo sospeso|Un enorme cristallo luminoso fluttua su un piedistallo di pietra in un santuario stellato, tra schegge azzurro ghiaccio.
ja|浮遊するクリスタル|星空の祠で石の台座の上に浮かぶ巨大なクリスタル。周りにはアイスブルーの欠片が漂う。
ko|떠 있는 크리스탈|별빛 성소의 돌 받침대 위로 거대한 크리스탈이 빛나며 떠 있고, 주위에 얼음빛 파편이 흩어져 있습니다.
pl|Unoszący się kryształ|Ogromny lśniący kryształ unosi się nad kamiennym cokołem w gwiezdnym sanktuarium, otoczony lodowo-błękitnymi odłamkami.
pt|Cristal flutuante|Um enorme cristal brilhante flutua sobre um pedestal de pedra num santuário estrelado, cercado de lascas azul-gelo.
ru|Парящий кристалл|Огромный сияющий кристалл парит над каменным постаментом в звёздном святилище среди ледяных голубых осколков.
tr|Süzülen Kristal|Yıldızlı bir tapınakta taş kaidenin üzerinde süzülen dev, parlayan bir kristal; çevresinde buz mavisi kırıklar.
uk|Летючий кристал|Величезний сяйний кристал ширяє над кам'яним постаментом у зоряній святині, а довкола — крижано-блакитні уламки.
zh|悬浮水晶|星光神殿中，一颗巨大的发光水晶悬浮在石座之上，周围环绕着冰蓝碎片。
""")

_t("pad-command-window", """
en|Command Panels|Each button is a little blue menu window with a white border and grey inner rule, like a turn-based battle menu.
ar|ألواح الأوامر|كل زر نافذة قائمة زرقاء صغيرة بحافة بيضاء وخط داخلي رمادي، مثل قائمة معركة بالأدوار.
cs|Příkazové panely|Každé tlačítko je malé modré okno nabídky s bílým okrajem a šedou vnitřní linkou, jako v tahové bitvě.
de|Befehlstafeln|Jede Taste ist ein kleines blaues Menüfenster mit weißem Rahmen und grauer Innenlinie, wie im Rundenkampf-Menü.
es|Paneles de comando|Cada botón es una ventanita azul de menú con borde blanco y filete gris interior, como en un combate por turnos.
fa|پنل‌های فرمان|هر دکمه یک پنجره‌ی کوچک آبی منو با حاشیه‌ی سفید و خط داخلی خاکستری است، مثل منوی نبرد نوبتی.
fr|Panneaux de commande|Chaque bouton est une petite fenêtre de menu bleue à bordure blanche et filet gris, comme dans un combat au tour par tour.
hi|कमांड पैनल|हर बटन सफ़ेद किनारे और भीतर स्लेटी रेखा वाली छोटी नीली मेन्यू विंडो है, टर्न-बेस्ड लड़ाई के मेन्यू जैसी।
id|Panel Perintah|Setiap tombol adalah jendela menu biru kecil berbingkai putih dengan garis dalam abu-abu, seperti menu pertarungan bergiliran.
it|Pannelli di comando|Ogni tasto è una finestrella di menu blu con bordo bianco e filetto grigio interno, come in una battaglia a turni.
ja|コマンドパネル|どのボタンも白い枠とグレーの内枠を持つ小さな青いメニューウィンドウ。ターン制バトルのメニューそのもの。
ko|커맨드 패널|버튼 하나하나가 흰 테두리와 회색 안쪽 선을 두른 작은 파란 메뉴 창. 턴제 전투 메뉴 그대로입니다.
pl|Panele poleceń|Każdy przycisk to małe niebieskie okienko menu z białą ramką i szarą linią wewnętrzną, jak w walce turowej.
pt|Painéis de comando|Cada botão é uma janelinha azul de menu com borda branca e filete cinza interno, como num menu de batalha por turnos.
ru|Командные панели|Каждая кнопка — маленькое синее окно меню с белой рамкой и серой внутренней линией, как в пошаговой битве.
tr|Komut Panelleri|Her düğme beyaz çerçeveli, gri iç çizgili küçük mavi bir menü penceresi; tıpkı sıra tabanlı savaş menüsü gibi.
uk|Командні панелі|Кожна кнопка — маленьке синє вікно меню з білою рамкою й сірою внутрішньою лінією, як у покроковій битві.
zh|指令面板|每个按键都是一扇带白边与灰色内框的蓝色小菜单窗，宛如回合制战斗菜单。
""")

# ================================================================================================= codec-ops
_t("codec-ops", """
en|Covert Green|Phosphor-green radio-call screens with static, scanlines, notched cards and bracket buttons for a silent infiltration.
ar|الأخضر الخفي|شاشات اتصال لاسلكي بأخضر فوسفوري مع تشويش وخطوط مسح وبطاقات محزوزة وأزرار بين أقواس لتسلل صامت.
cs|Tajná zelená|Fosforově zelené obrazovky rádiového spojení se šumem, řádkováním, vykrojenými kartami a tlačítky v závorkách pro tichou infiltraci.
de|Verdecktes Grün|Phosphorgrüne Funkbildschirme mit Rauschen, Scanlines, gekerbten Karten und Klammer-Buttons für eine lautlose Infiltration.
es|Verde encubierto|Pantallas de radio verde fósforo con estática, líneas de barrido, tarjetas con muescas y botones entre corchetes para infiltrarse.
fa|سبز مخفی|صفحه‌های تماس بی‌سیم سبز فسفری با نویز، خطوط اسکن، کارت‌های بریده‌گوشه و دکمه‌های کروشه‌دار برای نفوذی بی‌صدا.
fr|Vert clandestin|Écrans radio vert phosphore avec parasites, lignes de balayage, cartes encochées et boutons entre crochets pour une infiltration.
hi|गुप्त हरा|फ़ॉस्फ़र-हरी रेडियो कॉल स्क्रीन, शोर, स्कैनलाइन, कटे कोनों वाले कार्ड और ब्रैकेट बटन, एक ख़ामोश घुसपैठ के लिए।
id|Hijau Rahasia|Layar panggilan radio hijau fosfor dengan desis statis, garis pindai, kartu bertakik, dan tombol berkurung untuk penyusupan senyap.
it|Verde furtivo|Schermi radio verde fosforo con disturbi, linee di scansione, schede intagliate e pulsanti tra parentesi per un'infiltrazione silenziosa.
ja|コバートグリーン|ノイズと走査線が走る蛍光グリーンの無線通信画面。切り欠きカードと括弧付きボタンで、静かな潜入任務へ。
ko|코버트 그린|잡음과 스캔라인이 흐르는 형광 초록 무선 통신 화면. 홈 파인 카드와 괄호 버튼으로 조용한 잠입 임무에.
pl|Tajna zieleń|Fosforyzująco zielone ekrany łączności radiowej z szumem, liniami skanowania, wyciętymi kartami i przyciskami w nawiasach.
pt|Verde furtivo|Telas de rádio verde-fósforo com estática, linhas de varredura, cartões entalhados e botões entre colchetes para uma infiltração.
ru|Скрытный зелёный|Люминофорно-зелёные экраны радиосвязи с помехами, развёрткой, карточками с вырезами и кнопками в скобках для тихой операции.
tr|Gizli Yeşil|Parazitli, tarama çizgili fosfor yeşili telsiz ekranları, çentikli kartlar ve parantezli düğmelerle sessiz bir sızma için.
uk|Таємна зелень|Люмінофорно-зелені екрани радіозв'язку з шумом, розгорткою, картками з вирізами й кнопками в дужках для тихого проникнення.
zh|隐秘绿|磷光绿的无线电通话屏，带着杂讯、扫描线、缺角卡片和括号按钮，为一次无声潜入而生。
""")

_t("codec-ops-call", """
en|Radio Call|Two static-filled portrait frames, signal bars and a frequency readout on a green radio-call screen.
ar|مكالمة لاسلكية|إطارا صورة مليئان بالتشويش وأشرطة إشارة وقراءة تردد على شاشة اتصال لاسلكي خضراء.
cs|Rádiový hovor|Dva rámečky portrétů plné šumu, sloupce signálu a údaj frekvence na zelené obrazovce rádiového hovoru.
de|Funkruf|Zwei verrauschte Porträtrahmen, Signalbalken und eine Frequenzanzeige auf einem grünen Funkbildschirm.
es|Llamada de radio|Dos marcos de retrato llenos de estática, barras de señal y una lectura de frecuencia en una pantalla de radio verde.
fa|تماس بی‌سیم|دو قاب چهره‌ی پر از نویز، میله‌های سیگنال و نمایش فرکانس روی صفحه‌ی سبز تماس بی‌سیم.
fr|Appel radio|Deux cadres de portrait pleins de parasites, des barres de signal et une fréquence affichée sur un écran radio vert.
hi|रेडियो कॉल|शोर से भरे दो पोर्ट्रेट फ़्रेम, सिग्नल बार और हरी रेडियो कॉल स्क्रीन पर फ़्रीक्वेंसी रीडआउट।
id|Panggilan Radio|Dua bingkai potret penuh desis statis, bar sinyal, dan angka frekuensi di layar panggilan radio hijau.
it|Chiamata radio|Due cornici di ritratto piene di disturbi, tacche di segnale e una frequenza su uno schermo radio verde.
ja|無線コール|ノイズに満ちた二つの顔写真枠、電波バー、周波数表示。緑の無線通信画面。
ko|무선 호출|잡음 가득한 두 개의 초상 프레임, 신호 막대, 주파수 표시가 있는 초록 무선 통신 화면.
pl|Wywołanie radiowe|Dwie ramki portretów pełne szumu, paski sygnału i odczyt częstotliwości na zielonym ekranie radiowym.
pt|Chamada de rádio|Dois quadros de retrato cheios de estática, barras de sinal e a frequência numa tela de rádio verde.
ru|Радиовызов|Две рамки портретов в помехах, полоски сигнала и частота на зелёном экране радиосвязи.
tr|Telsiz Çağrısı|Parazitle dolu iki portre çerçevesi, sinyal çubukları ve yeşil telsiz ekranında frekans göstergesi.
uk|Радіовиклик|Дві рамки портретів у шумі, смужки сигналу й частота на зеленому екрані радіозв'язку.
zh|无线电通话|两个满是雪花噪点的头像框、信号格和频率读数，呈现在绿色无线电通话屏上。
""")

_t("codec-ops-radar", """
en|Radar Sweep|A top-down green radar of crates and walls, where red and yellow vision cones close in on a white dot.
ar|مسح الرادار|رادار أخضر من الأعلى لصناديق وجدران، حيث تقترب مخاريط رؤية حمراء وصفراء من نقطة بيضاء.
cs|Radarový sken|Zelený radar shora s bednami a zdmi, kde se červené a žluté kužely výhledu stahují k bílé tečce.
de|Radarbild|Ein grünes Radar von oben mit Kisten und Wänden, auf dem sich rote und gelbe Sichtkegel einem weißen Punkt nähern.
es|Barrido de radar|Un radar verde cenital de cajas y muros, donde conos de visión rojos y amarillos se cierran sobre un punto blanco.
fa|جاروب رادار|رادار سبزِ نمای بالا از جعبه‌ها و دیوارها، جایی که مخروط‌های دید قرمز و زرد به نقطه‌ای سفید نزدیک می‌شوند.
fr|Balayage radar|Un radar vert vu de dessus, caisses et murs, où des cônes de vision rouges et jaunes se referment sur un point blanc.
hi|रडार स्वीप|ऊपर से दिखता हरा रडार, बक्सों और दीवारों के बीच लाल और पीले दृष्टि-शंकु एक सफ़ेद बिंदु की ओर बढ़ते हैं।
id|Sapuan Radar|Radar hijau tampak atas berisi peti dan dinding, tempat kerucut pandang merah dan kuning mendekati titik putih.
it|Scansione radar|Un radar verde visto dall'alto con casse e muri, dove coni visivi rossi e gialli si stringono su un punto bianco.
ja|レーダースイープ|木箱と壁を見下ろす緑のレーダー。赤と黄の視界コーンが白い点へと迫る。
ko|레이더 스윕|상자와 벽을 내려다보는 초록 레이더. 빨강·노랑 시야 원뿔이 하얀 점을 향해 좁혀 옵니다.
pl|Omiatanie radaru|Zielony radar z góry, ze skrzyniami i ścianami, gdzie czerwone i żółte stożki widzenia zaciskają się na białej kropce.
pt|Varredura de radar|Um radar verde visto de cima, com caixas e paredes, onde cones de visão vermelhos e amarelos cercam um ponto branco.
ru|Развёртка радара|Зелёный радар сверху с ящиками и стенами, где красные и жёлтые конусы обзора сжимаются вокруг белой точки.
tr|Radar Taraması|Sandıklar ve duvarlarla yukarıdan görünen yeşil bir radar; kırmızı ve sarı görüş konileri beyaz bir noktaya yaklaşıyor.
uk|Радарний огляд|Зелений радар згори з ящиками й стінами, де червоні та жовті конуси огляду стискаються довкола білої точки.
zh|雷达扫描|俯视的绿色雷达上是木箱与墙壁，红色和黄色的视野锥正向一个白点逼近。
""")

_t("pad-codec-ops", """
en|Radio Static|Green radio screens full of static and scanlines, with glowing frames and corner brackets.
ar|تشويش لاسلكي|شاشات لاسلكي خضراء مليئة بالتشويش وخطوط المسح، بإطارات متوهجة وأقواس في الزوايا.
cs|Rádiový šum|Zelené rádiové obrazovky plné šumu a řádků, se zářícími rámečky a rohovými závorkami.
de|Funkrauschen|Grüne Funkbildschirme voller Rauschen und Scanlines, mit leuchtenden Rahmen und Eckklammern.
es|Estática de radio|Pantallas de radio verdes llenas de estática y líneas de barrido, con marcos luminosos y esquinas entre corchetes.
fa|نویز بی‌سیم|صفحه‌های سبز بی‌سیم پر از نویز و خطوط اسکن، با قاب‌های درخشان و کروشه‌های گوشه.
fr|Parasites radio|Écrans radio verts pleins de parasites et de lignes de balayage, avec cadres lumineux et crochets d'angle.
hi|रेडियो शोर|शोर और स्कैनलाइनों से भरी हरी रेडियो स्क्रीन, दमकते फ़्रेम और कोनों पर ब्रैकेट के साथ।
id|Desis Radio|Layar radio hijau penuh desis statis dan garis pindai, dengan bingkai menyala dan kurung siku di sudut.
it|Disturbi radio|Schermi radio verdi pieni di disturbi e linee di scansione, con cornici luminose e parentesi agli angoli.
ja|無線ノイズ|ノイズと走査線に満ちた緑の無線画面。光るフレームと四隅のブラケット。
ko|무선 잡음|잡음과 스캔라인이 가득한 초록 무선 화면. 빛나는 프레임과 모서리 괄호.
pl|Szum radiowy|Zielone ekrany radiowe pełne szumu i linii skanowania, ze świecącymi ramkami i narożnymi nawiasami.
pt|Estática de rádio|Telas de rádio verdes cheias de estática e linhas de varredura, com molduras brilhantes e colchetes nos cantos.
ru|Радиопомехи|Зелёные экраны рации в помехах и строках развёртки, со светящимися рамками и уголками-скобками.
tr|Telsiz Paraziti|Parazit ve tarama çizgileriyle dolu yeşil telsiz ekranları; parlayan çerçeveler ve köşe parantezleri.
uk|Радіошум|Зелені екрани рації в шумі й рядках розгортки, із сяйними рамками та кутовими дужками.
zh|无线电杂讯|满是雪花噪点与扫描线的绿色无线电屏，配发光边框和四角括号。
""")

# ================================================================================================= survival-case
_t("survival-case", """
en|Survivor Case|A dark steel inventory, a green heartbeat line and serif type under steady rain: one more night in the mansion.
ar|حقيبة الناجي|مخزون من الفولاذ الداكن وخط نبض أخضر وخط مذيّل تحت مطر لا يتوقف: ليلة أخرى في القصر.
cs|Kufr přeživšího|Tmavě ocelový inventář, zelená křivka tepu a patkové písmo za vytrvalého deště: další noc v sídle.
de|Überlebenskoffer|Ein dunkles Stahlinventar, eine grüne Herzschlaglinie und Serifenschrift bei Dauerregen: noch eine Nacht im Herrenhaus.
es|Maletín del superviviente|Un inventario de acero oscuro, una línea de pulso verde y letra con serifa bajo la lluvia: una noche más en la mansión.
fa|کیف بازمانده|انباری از فولاد تیره، خط سبز ضربان قلب و حروف سریف زیر باران بی‌امان: یک شب دیگر در عمارت.
fr|Mallette du survivant|Un inventaire en acier sombre, une ligne de pouls verte et une typo à empattements sous la pluie : encore une nuit au manoir.
hi|सर्वाइवर केस|गहरे स्टील की इन्वेंटरी, हरी धड़कन रेखा और लगातार बारिश में सेरिफ़ अक्षर: हवेली में एक और रात।
id|Koper Penyintas|Inventaris baja gelap, garis detak jantung hijau, dan huruf serif di bawah hujan yang tak reda: satu malam lagi di rumah besar itu.
it|Valigetta del superstite|Un inventario in acciaio scuro, una linea di battito verde e caratteri con grazie sotto la pioggia: un'altra notte nella villa.
ja|サバイバーケース|暗い鋼のインベントリ、緑の心拍ライン、降りやまぬ雨の中のセリフ体。洋館でのもう一夜。
ko|서바이버 케이스|어두운 강철 인벤토리, 초록 심박선, 그치지 않는 비 속의 세리프 서체. 저택에서 보내는 또 하룻밤.
pl|Walizka ocalałego|Ciemny stalowy ekwipunek, zielona linia tętna i szeryfowy krój w nieustającym deszczu: kolejna noc w rezydencji.
pt|Maleta do sobrevivente|Um inventário de aço escuro, uma linha de pulso verde e letras serifadas sob chuva constante: mais uma noite na mansão.
ru|Кейс выжившего|Тёмный стальной инвентарь, зелёная линия пульса и шрифт с засечками под непрерывным дождём: ещё одна ночь в особняке.
tr|Hayatta Kalan Çantası|Koyu çelik envanter, yeşil kalp atışı çizgisi ve dinmeyen yağmurda tırnaklı yazı: konakta bir gece daha.
uk|Валіза вцілілого|Темний сталевий інвентар, зелена лінія пульсу й шрифт із зарубками під невпинним дощем: ще одна ніч у маєтку.
zh|幸存者手提箱|暗钢色物品栏、绿色心跳线与连绵雨夜中的衬线字体：在洋馆里再熬一夜。
""")

_t("survival-case-pro", """
en|Typewriter Save|Aged paper, ink-red stamps, olive and brass, typewriter type and heavy cards: the quiet calm of a safe room.
ar|حفظ بالآلة الكاتبة|ورق عتيق وأختام بالحبر الأحمر وزيتوني ونحاسي وحروف آلة كاتبة وبطاقات ثقيلة: هدوء الغرفة الآمنة.
cs|Uložení na psacím stroji|Zažloutlý papír, červená razítka, olivová a mosaz, písmo psacího stroje a těžké karty: klid bezpečné místnosti.
de|Schreibmaschinen-Speicher|Vergilbtes Papier, tintenrote Stempel, Oliv und Messing, Schreibmaschinenschrift und schwere Karten: die Ruhe des sicheren Raums.
es|Guardado a máquina|Papel envejecido, sellos rojo tinta, oliva y latón, letra de máquina de escribir y tarjetas gruesas: la calma de la sala segura.
fa|ذخیره با ماشین تحریر|کاغذ کهنه، مهرهای جوهر قرمز، زیتونی و برنجی، حروف ماشین تحریر و کارت‌های سنگین: آرامش اتاق امن.
fr|Sauvegarde à la machine|Papier jauni, tampons rouge encre, olive et laiton, typo machine à écrire et cartes massives : le calme de la salle sûre.
hi|टाइपराइटर सेव|पुराना काग़ज़, लाल स्याही की मुहरें, जैतूनी और पीतल, टाइपराइटर अक्षर और भारी कार्ड: सुरक्षित कमरे का सुकून।
id|Simpan Mesin Ketik|Kertas tua, stempel tinta merah, zaitun dan kuningan, huruf mesin ketik, dan kartu tebal: tenangnya ruang aman.
it|Salvataggio a macchina|Carta ingiallita, timbri rosso inchiostro, oliva e ottone, caratteri da macchina da scrivere e schede pesanti: la quiete della stanza sicura.
ja|タイプライターセーブ|古びた紙、赤インクのスタンプ、オリーブと真鍮、タイプライター書体、重厚なカード。安全な部屋の静けさ。
ko|타자기 세이브|바랜 종이, 붉은 잉크 도장, 올리브와 황동, 타자기 서체, 묵직한 카드. 안전한 방의 고요함.
pl|Zapis na maszynie|Pożółkły papier, czerwone pieczątki, oliwka i mosiądz, krój maszyny do pisania i ciężkie karty: spokój bezpiecznego pokoju.
pt|Salvar à máquina|Papel envelhecido, carimbos de tinta vermelha, oliva e latão, letras de máquina de escrever e cartões robustos: a calma da sala segura.
ru|Сохранение на машинке|Пожелтевшая бумага, красные штампы, олива и латунь, шрифт пишущей машинки и массивные карточки: покой безопасной комнаты.
tr|Daktilo Kaydı|Eskimiş kâğıt, kırmızı mürekkep damgalar, zeytin yeşili ve pirinç, daktilo yazısı ve ağır kartlar: güvenli odanın sükûneti.
uk|Збереження на машинці|Пожовклий папір, червоні штампи, олива й латунь, шрифт друкарської машинки та масивні картки: спокій безпечної кімнати.
zh|打字机存档|泛黄纸张、红墨水印章、橄榄绿与黄铜、打字机字体和厚重卡片：安全屋里的片刻宁静。
""")

_t("survival-case-inventory", """
en|Inventory Grid|Herbs, a key, a medallion, ammo and a first-aid spray in a steel item grid beneath a green heartbeat monitor.
ar|شبكة المخزون|أعشاب ومفتاح وميدالية وذخيرة وبخاخ إسعاف في شبكة أغراض فولاذية تحت شاشة نبض خضراء.
cs|Mřížka inventáře|Byliny, klíč, medailon, náboje a sprej první pomoci v ocelové mřížce předmětů pod zeleným monitorem tepu.
de|Inventarraster|Kräuter, ein Schlüssel, ein Medaillon, Munition und ein Erste-Hilfe-Spray im Stahlraster unter einem grünen Herzmonitor.
es|Cuadrícula de inventario|Hierbas, una llave, un medallón, munición y un espray de primeros auxilios en una rejilla de acero bajo un monitor de pulso.
fa|شبکه‌ی وسایل|گیاهان دارویی، کلید، مدال، مهمات و اسپری کمک‌های اولیه در شبکه‌ای فولادی زیر مانیتور سبز ضربان قلب.
fr|Grille d'inventaire|Herbes, clé, médaillon, munitions et spray de soin dans une grille d'acier sous un moniteur cardiaque vert.
hi|इन्वेंटरी ग्रिड|जड़ी-बूटियाँ, चाबी, पदक, गोला-बारूद और फ़र्स्ट-एड स्प्रे, हरे हृदय-मॉनिटर के नीचे स्टील के खानों में।
id|Kisi Inventaris|Herba, kunci, medali, amunisi, dan semprotan P3K di kisi barang baja di bawah monitor detak jantung hijau.
it|Griglia d'inventario|Erbe, una chiave, un medaglione, munizioni e uno spray curativo in una griglia d'acciaio sotto un monitor cardiaco verde.
ja|インベントリ|緑の心拍モニターの下、鋼のアイテム枠に並ぶハーブ、鍵、メダル、弾薬、救急スプレー。
ko|인벤토리|초록 심박 모니터 아래 강철 아이템 칸에 놓인 허브, 열쇠, 메달, 탄약, 구급 스프레이.
pl|Siatka ekwipunku|Zioła, klucz, medalion, amunicja i spray opatrunkowy w stalowej siatce przedmiotów pod zielonym monitorem tętna.
pt|Grade de inventário|Ervas, uma chave, um medalhão, munição e um spray de primeiros socorros numa grade de aço sob um monitor cardíaco verde.
ru|Сетка инвентаря|Травы, ключ, медальон, патроны и аптечный спрей в стальной сетке предметов под зелёным кардиомонитором.
tr|Envanter Izgarası|Şifalı otlar, anahtar, madalyon, cephane ve ilk yardım spreyi; yeşil kalp monitörünün altında çelik bir eşya ızgarasında.
uk|Сітка інвентарю|Трави, ключ, медальйон, набої та аптечний спрей у сталевій сітці предметів під зеленим кардіомонітором.
zh|物品栏|绿色心跳监视器下的钢制物品格里，放着草药、钥匙、徽章、弹药和急救喷雾。
""")

_t("survival-case-save-room", """
en|Save Room|A typewriter under a green desk lamp in a dim room with patterned wallpaper and a storage box: a moment of safety.
ar|غرفة الحفظ|آلة كاتبة تحت مصباح مكتب أخضر في غرفة خافتة بورق جدران مزخرف وصندوق تخزين: لحظة أمان.
cs|Místnost pro uložení|Psací stroj pod zelenou stolní lampou v šeru pokoje se vzorovanou tapetou a truhlou: chvíle bezpečí.
de|Speicherraum|Eine Schreibmaschine unter einer grünen Schreibtischlampe in einem dämmrigen Raum mit Mustertapete und Truhe: ein Moment Sicherheit.
es|Sala de guardado|Una máquina de escribir bajo una lámpara verde en una sala en penumbra con papel pintado y un baúl: un instante a salvo.
fa|اتاق ذخیره|ماشین تحریری زیر چراغ مطالعه‌ی سبز در اتاقی کم‌نور با کاغذدیواری نقش‌دار و صندوقی برای وسایل: لحظه‌ای امن.
fr|Salle de sauvegarde|Une machine à écrire sous une lampe verte dans une pièce sombre au papier peint à motifs, avec un coffre : un instant de répit.
hi|सेव रूम|धुंधले कमरे में हरे डेस्क लैंप के नीचे टाइपराइटर, नक़्क़ाशीदार वॉलपेपर और एक संदूक: सुरक्षा का एक पल।
id|Ruang Simpan|Mesin ketik di bawah lampu meja hijau di ruang remang berkertas dinding motif dan peti penyimpanan: sejenak aman.
it|Stanza del salvataggio|Una macchina da scrivere sotto una lampada verde in una stanza in penombra con carta da parati e un baule: un attimo di quiete.
ja|セーブルーム|模様入りの壁紙と収納箱がある薄暗い部屋、緑のデスクランプの下のタイプライター。束の間の安全。
ko|세이브 룸|무늬 벽지와 보관함이 있는 어둑한 방, 초록 스탠드 아래의 타자기. 잠시 숨 돌리는 안전한 순간.
pl|Pokój zapisu|Maszyna do pisania pod zieloną lampką w mrocznym pokoju z wzorzystą tapetą i skrzynią: chwila bezpieczeństwa.
pt|Sala de salvamento|Uma máquina de escrever sob um abajur verde numa sala escura com papel de parede estampado e um baú: um instante de segurança.
ru|Комната сохранения|Пишущая машинка под зелёной настольной лампой в полутёмной комнате с узорными обоями и сундуком: миг безопасности.
tr|Kayıt Odası|Desenli duvar kâğıtlı loş bir odada yeşil masa lambasının altında bir daktilo ve bir sandık: kısa bir güvenlik anı.
uk|Кімната збереження|Друкарська машинка під зеленою настільною лампою в напівтемній кімнаті з візерунчастими шпалерами та скринею: мить безпеки.
zh|存档室|昏暗房间里，绿色台灯下的一台打字机，墙上是花纹壁纸，旁边一只储物箱：片刻的安全。
""")

# ================================================================================================= voxel-world
_t("voxel-world", """
en|Dirt Block|A blocky world in the morning: grass-topped hills scroll by under square clouds, with chunky grey buttons, pixel type and grass green.
ar|كتلة التراب|عالم من المكعبات في الصباح: تلال معشوشبة تنساب تحت غيوم مربعة، مع أزرار رمادية ممتلئة وخط بكسلي ولمسات خضراء.
cs|Blok hlíny|Kostičkový svět po ránu: travnaté kopce ubíhají pod hranatými mraky, masivní šedá tlačítka, pixelové písmo a travní zeleň.
de|Erdblock|Eine Blockwelt am Morgen: grasbedeckte Hügel ziehen unter eckigen Wolken vorbei, klobige graue Buttons, Pixelschrift und Grasgrün.
es|Bloque de tierra|Un mundo de bloques por la mañana: colinas con césped bajo nubes cuadradas, botones grises robustos, letra pixelada y verde hierba.
fa|بلوک خاک|دنیایی مکعبی در صبح: تپه‌های چمن‌پوش زیر ابرهای چهارگوش می‌گذرند، با دکمه‌های خاکستری تنومند، قلم پیکسلی و سبز چمنی.
fr|Bloc de terre|Un monde en blocs au matin : collines herbeuses sous des nuages carrés, gros boutons gris, police pixel et vert prairie.
hi|मिट्टी का ब्लॉक|सुबह की ब्लॉकी दुनिया: घास वाली पहाड़ियाँ चौकोर बादलों के नीचे सरकती हैं, मोटे ग्रे बटन, पिक्सेल अक्षर और घास-हरा।
id|Blok Tanah|Dunia balok di pagi hari: bukit berumput bergeser di bawah awan persegi, tombol abu-abu tebal, huruf piksel, dan hijau rumput.
it|Blocco di terra|Un mondo a blocchi al mattino: colline erbose sotto nuvole quadrate, grossi pulsanti grigi, caratteri pixel e verde prato.
ja|土ブロック|朝のブロックの世界。四角い雲の下を草の丘が流れる。ごつい灰色のボタン、ピクセル文字、草色のアクセント。
ko|흙 블록|아침의 블록 세상. 네모난 구름 아래로 풀 덮인 언덕이 지나가고, 두툼한 회색 버튼과 픽셀 글꼴, 풀빛 포인트.
pl|Blok ziemi|Klockowy świat o poranku: trawiaste wzgórza suną pod kwadratowymi chmurami, masywne szare przyciski, pikselowa czcionka.
pt|Bloco de terra|Um mundo de blocos pela manhã: colinas gramadas sob nuvens quadradas, botões cinza robustos, letra pixelada e verde-grama.
ru|Блок земли|Блочный мир утром: травяные холмы плывут под квадратными облаками, массивные серые кнопки, пиксельный шрифт и зелень.
tr|Toprak Blok|Sabah vakti bloklu dünya: çimenli tepeler kare bulutların altından kayıyor; tıknaz gri düğmeler, piksel yazı ve çimen yeşili.
uk|Блок землі|Блоковий світ уранці: трав'янисті пагорби пливуть під квадратними хмарами, масивні сірі кнопки, піксельний шрифт і зелень.
zh|泥土方块|清晨的方块世界：青草山丘在方形云朵下缓缓掠过，配上厚实的灰色按钮、像素字体和草绿色点缀。
""")

_t("voxel-world-pro", """
en|Diamond Depths|A torch-lit cave of ore veins and lava glow: diamond cyan, ember sparks, inset panels and solid pixel controls.
ar|أعماق الماس|كهف تضيئه المشاعل بعروق خام ووهج حمم: سماوي الماس وشرر الجمر ولوحات غائرة وأزرار بكسلية متينة.
cs|Diamantové hlubiny|Jeskyně v záři pochodní s žilami rud a lávou: diamantová azurová, jiskry, zapuštěné panely a pevné pixelové ovládání.
de|Diamanttiefen|Eine fackelbeleuchtete Höhle mit Erzadern und Lavaglut: Diamant-Cyan, Funkenflug, eingelassene Paneele und massive Pixeltasten.
es|Profundidades de diamante|Una cueva con antorchas, vetas de mineral y brillo de lava: cian diamante, chispas, paneles hundidos y controles pixelados.
fa|ژرفای الماس|غاری روشن با مشعل، رگه‌های سنگ معدن و درخشش گدازه: فیروزه‌ای الماس، جرقه‌ها، پنل‌های فرورفته و کنترل‌های پیکسلی محکم.
fr|Profondeurs de diamant|Une grotte éclairée aux torches, veines de minerai et lueur de lave : cyan diamant, braises, panneaux encastrés et commandes pixel.
hi|हीरों की गहराई|मशालों से रोशन गुफ़ा, अयस्क की नसें और लावे की चमक: हीरे जैसा सियान, चिंगारियाँ, धँसे पैनल और ठोस पिक्सेल नियंत्रण।
id|Kedalaman Berlian|Gua berpenerang obor dengan urat bijih dan cahaya lava: sian berlian, percikan bara, panel cekung, dan kontrol piksel yang kokoh.
it|Profondità di diamante|Una grotta illuminata da torce, con vene di minerale e bagliori di lava: ciano diamante, braci, pannelli incassati e comandi pixel.
ja|ダイヤモンドの深層|松明に照らされた洞窟、鉱脈と溶岩の輝き。ダイヤのシアン、火の粉、埋め込みパネル、がっしりしたピクセル操作部。
ko|다이아몬드 심층|횃불이 밝힌 동굴, 광맥과 용암의 빛. 다이아몬드 시안, 불티, 움푹한 패널, 단단한 픽셀 컨트롤.
pl|Diamentowe głębiny|Jaskinia w blasku pochodni, z żyłami rud i poświatą lawy: diamentowy cyjan, iskry, wpuszczane panele i solidne pikselowe przyciski.
pt|Profundezas de diamante|Uma caverna iluminada por tochas, com veios de minério e brilho de lava: ciano diamante, brasas, painéis embutidos e controles em pixel.
ru|Алмазные глубины|Пещера при свете факелов, рудные жилы и отблески лавы: алмазный голубой, искры, утопленные панели и крепкие пиксельные кнопки.
tr|Elmas Derinlikleri|Meşaleli, cevher damarlı ve lav ışıltılı bir mağara: elmas camgöbeği, kıvılcımlar, gömme paneller ve sağlam piksel kontroller.
uk|Діамантові глибини|Печера у світлі смолоскипів, рудні жили й відблиски лави: діамантова блакить, іскри, втоплені панелі й міцні піксельні кнопки.
zh|钻石深处|火把照亮的洞穴，矿脉交错、熔岩映光：钻石青、余烬火花、内嵌面板与扎实的像素控件。
""")

_t("voxel-world-sunrise", """
en|Block Sunrise|A blocky world at dawn: a square sun and clouds, pixel trees on grassy dirt, and stone flecked with ore.
ar|شروق مكعب|عالم من المكعبات عند الفجر: شمس وغيوم مربعة وأشجار بكسلية على تراب معشوشب وحجر مرصّع بالخامات.
cs|Kostičkový úsvit|Kostičkový svět za úsvitu: hranaté slunce a mraky, pixelové stromy na travnaté hlíně a kámen posetý rudou.
de|Klötzchen-Morgen|Eine Klötzchenwelt im Morgengrauen: eckige Sonne und Wolken, Pixelbäume auf Grasboden und erzgesprenkelter Stein.
es|Amanecer de bloques|Un mundo de bloques al alba: sol y nubes cuadrados, árboles pixelados sobre tierra con hierba y piedra salpicada de mineral.
fa|طلوع مکعبی|جهانی مکعبی در سپیده‌دم: خورشید و ابرهای چهارگوش، درختان پیکسلی روی خاکِ چمن‌پوش و سنگی پر از رگه‌های معدنی.
fr|Aube en cubes|Un monde en cubes à l'aube : soleil et nuages carrés, arbres en pixels sur terre herbeuse et pierre parsemée de minerai.
hi|ब्लॉकों का सूर्योदय|भोर में ब्लॉकों की दुनिया: चौकोर सूरज और बादल, घास वाली मिट्टी पर पिक्सेल पेड़ और अयस्क से भरा पत्थर।
id|Fajar Balok|Dunia balok saat fajar: matahari dan awan persegi, pohon piksel di atas tanah berumput, dan batu berbintik bijih.
it|Alba a blocchi|Un mondo a blocchi all'alba: sole e nuvole quadrati, alberi pixel su terra erbosa e pietra punteggiata di minerale.
ja|ブロックの夜明け|夜明けのブロック世界。四角い太陽と雲、草の生えた土に立つピクセルの木、鉱石の混じる石。
ko|블록 일출|새벽녘의 블록 세상. 네모난 해와 구름, 풀 덮인 흙 위의 픽셀 나무, 광석이 박힌 돌.
pl|Klockowy wschód|Klockowy świat o świcie: kwadratowe słońce i chmury, pikselowe drzewa na trawiastej ziemi i kamień nakrapiany rudą.
pt|Amanhecer em blocos|Um mundo de blocos ao amanhecer: sol e nuvens quadrados, árvores em pixel sobre terra com grama e pedra salpicada de minério.
ru|Кубический рассвет|Кубический мир на рассвете: квадратное солнце и облака, пиксельные деревья на травянистой земле и камень с вкраплениями руды.
tr|Blok Gün Doğumu|Şafakta bloklu bir dünya: kare güneş ve bulutlar, çimenli toprakta piksel ağaçlar ve cevher serpiştirilmiş taş.
uk|Кубічний світанок|Кубічний світ на світанку: квадратне сонце й хмари, піксельні дерева на трав'янистій землі та камінь із вкрапленнями руди.
zh|方块日出|黎明时分的方块世界：方形的太阳和云朵、草地泥土上的像素树，以及嵌着矿石的岩层。
""")

_t("voxel-world-ore-cave", """
en|Ore Cave|A torch-lit cave carved from grainy stone, with coloured ore flecks and a lava pool sending up sparks.
ar|كهف الخامات|كهف منحوت في حجر محبب تضيئه المشاعل، فيه نثرات خام ملونة وبركة حمم تتطاير منها الشرارات.
cs|Jeskyně rud|Jeskyně ve zrnitém kameni ozářená pochodněmi, s barevnými zrnky rud a lávovým jezírkem, z něhož létají jiskry.
de|Erzhöhle|Eine fackelbeleuchtete Höhle aus körnigem Stein mit bunten Erzsprenkeln und einem Lavasee, der Funken sprüht.
es|Cueva de minerales|Una cueva con antorchas tallada en piedra granulada, con motas de mineral de colores y un charco de lava que suelta chispas.
fa|غار معدن|غاری روشن با مشعل، تراشیده در سنگی دانه‌دار، با ذرات رنگی سنگ معدن و حوضچه‌ای از گدازه که جرقه می‌پراند.
fr|Grotte de minerai|Une grotte taillée dans la pierre granuleuse, éclairée aux torches, avec éclats de minerai et bassin de lave crachant des étincelles.
hi|अयस्क की गुफ़ा|दानेदार पत्थर में कटी, मशालों से रोशन गुफ़ा, रंगीन अयस्क के कण और चिंगारियाँ उछालता लावे का कुंड।
id|Gua Bijih|Gua berpenerang obor yang terpahat di batu berbutir, dengan bintik bijih warna-warni dan kolam lava yang memercikkan bara.
it|Grotta dei minerali|Una grotta illuminata da torce scavata nella pietra granulosa, con schegge di minerale colorate e una pozza di lava che sprizza scintille.
ja|鉱石の洞窟|ざらついた石を掘った松明の洞窟。色とりどりの鉱石の粒と、火の粉を噴き上げる溶岩だまり。
ko|광석 동굴|거친 돌을 파낸 횃불 동굴. 알록달록한 광석 조각과 불티를 뿜어 올리는 용암 웅덩이.
pl|Jaskinia rud|Wykuta w ziarnistym kamieniu jaskinia w blasku pochodni, z kolorowymi drobinami rud i jeziorkiem lawy sypiącym iskrami.
pt|Caverna de minério|Uma caverna iluminada por tochas, escavada em pedra granulada, com pontos de minério coloridos e uma poça de lava soltando faíscas.
ru|Рудная пещера|Пещера в зернистом камне при свете факелов, с цветными вкраплениями руды и озерцом лавы, выбрасывающим искры.
tr|Cevher Mağarası|Pürüzlü taşa oyulmuş, meşalelerle aydınlanan bir mağara; renkli cevher benekleri ve kıvılcım saçan bir lav havuzu.
uk|Рудна печера|Печера в зернистому камені, освітлена смолоскипами, з кольоровими вкрапленнями руди та озерцем лави, що сипле іскрами.
zh|矿石洞穴|在粗粝岩石中开凿、由火把照亮的洞穴，散布着彩色矿点，熔岩池中火星四溅。
""")

_t("pad-voxel-world", """
en|Grass Blocks|Sixteen-pixel grass and dirt blocks, a stone cross pad and wooden-plank shoulder buttons.
ar|كتل العشب|كتل عشب وتراب بدقة ستة عشر بكسلاً، ولوحة اتجاهات حجرية وأزرار كتف من ألواح خشبية.
cs|Travnaté bloky|Šestnáctipixelové bloky trávy a hlíny, kamenný kříž a ramenní tlačítka z dřevěných prken.
de|Grasblöcke|Gras- und Erdblöcke mit sechzehn Pixeln, ein Steuerkreuz aus Stein und Schultertasten aus Holzplanken.
es|Bloques de hierba|Bloques de hierba y tierra de dieciséis píxeles, una cruceta de piedra y gatillos de tablones de madera.
fa|بلوک‌های چمن|بلوک‌های چمن و خاک شانزده‌پیکسلی، دکمه‌ی صلیبی سنگی و دکمه‌های شانه از تخته‌ی چوبی.
fr|Blocs d'herbe|Blocs d'herbe et de terre en seize pixels, croix directionnelle en pierre et gâchettes en planches de bois.
hi|घास के ब्लॉक|सोलह-पिक्सेल घास और मिट्टी के ब्लॉक, पत्थर का क्रॉस पैड और लकड़ी के तख़्तों वाले शोल्डर बटन।
id|Balok Rumput|Balok rumput dan tanah enam belas piksel, tombol silang batu, dan tombol bahu dari papan kayu.
it|Blocchi d'erba|Blocchi di erba e terra a sedici pixel, una croce direzionale di pietra e dorsali in assi di legno.
ja|草ブロック|16ピクセルの草と土のブロック、石の十字キー、木の板でできたショルダーボタン。
ko|잔디 블록|16픽셀 잔디·흙 블록, 돌 십자 패드, 나무 판자 숄더 버튼.
pl|Bloki trawy|Szesnastopikselowe bloki trawy i ziemi, kamienny krzyżak i przyciski ramion z drewnianych desek.
pt|Blocos de grama|Blocos de grama e terra de dezesseis pixels, um direcional de pedra e botões de ombro em tábuas de madeira.
ru|Блоки травы|Шестнадцатипиксельные блоки травы и земли, каменная крестовина и плечевые кнопки из деревянных досок.
tr|Çimen Blokları|On altı piksellik çimen ve toprak blokları, taş artı tuşu ve tahta kalaslardan omuz düğmeleri.
uk|Блоки трави|Шістнадцятипіксельні блоки трави й землі, кам'яна хрестовина та плечові кнопки з дерев'яних дощок.
zh|草方块|16像素的草方块与泥土块，配石质十字键和木板肩键。
""")

# ================================================================================================= kart-cup
_t("kart-cup", """
en|Race Day|Sunny race-day blue with red and gold, bubbly cards and a live track: flags flap, a balloon drifts and the start arch rushes past.
ar|يوم السباق|أزرق يوم سباق مشمس مع الأحمر والذهبي، وبطاقات مستديرة مرحة وحلبة حيّة: أعلام ترفرف ومنطاد يطفو وقوس الانطلاق يمرّ مسرعًا.
cs|Závodní den|Slunečná modrá závodního dne s červenou a zlatou, bublinkové karty a živá trať: vlající vlajky, balón na nebi a startovní brána.
de|Renntag|Sonniges Renntag-Blau mit Rot und Gold, runde Karten und eine lebendige Strecke: Fahnen flattern, ein Ballon treibt, der Startbogen rauscht vorbei.
es|Día de carrera|Azul soleado de carrera con rojo y oro, tarjetas redondeadas y pista viva: banderas al viento, un globo a la deriva y el arco de salida.
fa|روز مسابقه|آبیِ آفتابیِ روز مسابقه با قرمز و طلایی، کارت‌های گرد و پیستی زنده: پرچم‌ها در باد، بالنی شناور و طاق استارت که می‌گذرد.
fr|Jour de course|Bleu ensoleillé de jour de course, rouge et or, cartes rondes et piste vivante : drapeaux au vent, montgolfière et arche de départ qui défile.
hi|रेस का दिन|धूप भरे रेस-दिन का नीला, लाल और सुनहरे के साथ, गोल कार्ड और जीवंत ट्रैक: लहराते झंडे, तैरता गुब्बारा और गुज़रता स्टार्ट आर्च।
id|Hari Balapan|Biru cerah hari balapan dengan merah dan emas, kartu bulat, dan lintasan hidup: bendera berkibar, balon melayang, gerbang start melesat.
it|Giorno di gara|Azzurro da giorno di gara con rosso e oro, schede tonde e pista viva: bandiere al vento, una mongolfiera e l'arco di partenza che sfreccia.
ja|レースデイ|晴れたレース日和のブルーに赤と金。丸いカードと動くコース：はためく旗、漂う気球、駆け抜けるスタートゲート。
ko|레이스 데이|화창한 경주 날의 파랑에 빨강과 금색. 둥근 카드와 살아 있는 트랙: 펄럭이는 깃발, 떠가는 열기구, 스쳐 가는 출발 아치.
pl|Dzień wyścigu|Słoneczny błękit dnia wyścigu z czerwienią i złotem, pękate karty i żywy tor: łopoczące flagi, dryfujący balon i brama startowa.
pt|Dia de corrida|Azul ensolarado de corrida com vermelho e dourado, cartões redondos e pista viva: bandeiras ao vento, um balão no céu e o arco de largada.
ru|День гонки|Солнечная синева гоночного дня с красным и золотом, пухлые карточки и живая трасса: флаги на ветру, воздушный шар и стартовая арка.
tr|Yarış Günü|Güneşli yarış günü mavisi, kırmızı ve altınla; tombul kartlar ve canlı pist: dalgalanan bayraklar, süzülen balon ve başlangıç kemeri.
uk|День перегонів|Сонячна блакить дня перегонів із червоним і золотим, пухкі картки й жива траса: майорять прапорці, пливе повітряна куля, пролітає стартова арка.
zh|比赛日|晴朗比赛日的蓝色配上红与金，圆润的卡片和鲜活的赛道：旗帜飘扬、热气球漂浮、起点拱门呼啸而过。
""")

_t("kart-cup-pro", """
en|Cosmic Cup|A rainbow track winding through deep space past a ringed planet, with streaking stars, gold accents, holographic cards and gel buttons.
ar|الكأس الكونية|حلبة قوس قزح تتلوّى عبر الفضاء العميق بجوار كوكب ذي حلقات، مع نجوم مندفعة ولمسات ذهبية وبطاقات هولوغرافية وأزرار هلامية.
cs|Kosmický pohár|Duhová trať se vine hlubokým vesmírem kolem planety s prstenci: ubíhající hvězdy, zlaté akcenty, holografické karty a gelová tlačítka.
de|Kosmos-Cup|Eine Regenbogenstrecke windet sich durchs All an einem Ringplaneten vorbei: rasende Sterne, Gold, holografische Karten und Gel-Buttons.
es|Copa cósmica|Una pista arcoíris serpentea por el espacio junto a un planeta anillado: estrellas fugaces, toques dorados, tarjetas holográficas y gel.
fa|جام کیهانی|پیستی رنگین‌کمانی در دل فضا، کنار سیاره‌ای حلقه‌دار: ستاره‌های شتابان، رگه‌های طلایی، کارت‌های هولوگرافیک و دکمه‌های ژله‌ای.
fr|Coupe cosmique|Une piste arc-en-ciel serpente dans l'espace près d'une planète à anneaux : étoiles filantes, or, cartes holographiques et boutons gel.
hi|ब्रह्मांड कप|गहरे अंतरिक्ष में छल्लेदार ग्रह के पास से घूमता इंद्रधनुषी ट्रैक: भागते तारे, सुनहरे लहजे, होलोग्राफ़िक कार्ड और जेल बटन।
id|Piala Kosmik|Lintasan pelangi berkelok di luar angkasa melewati planet bercincin: bintang melesat, aksen emas, kartu holografik, dan tombol gel.
it|Coppa cosmica|Una pista arcobaleno serpeggia nello spazio accanto a un pianeta con anelli: stelle sfreccianti, oro, schede olografiche e pulsanti gel.
ja|コズミックカップ|環のある惑星のそばを抜け、深宇宙をうねる虹色のコース。流れる星、金のアクセント、ホログラムカード、ジェルボタン。
ko|코스믹 컵|고리 행성 곁을 지나 깊은 우주를 굽이치는 무지개 트랙. 스쳐 가는 별, 금빛 포인트, 홀로그램 카드와 젤 버튼.
pl|Kosmiczny puchar|Tęczowy tor wije się przez kosmos obok planety z pierścieniami: pędzące gwiazdy, złote akcenty, holograficzne karty i żelowe przyciski.
pt|Copa cósmica|Uma pista arco-íris serpenteia pelo espaço junto a um planeta com anéis: estrelas riscando, dourado, cartões holográficos e botões de gel.
ru|Космический кубок|Радужная трасса петляет сквозь космос мимо планеты с кольцами: летящие звёзды, золото, голографические карточки и гелевые кнопки.
tr|Kozmik Kupa|Halkalı bir gezegenin yanından uzayda kıvrılan gökkuşağı pisti: kayan yıldızlar, altın vurgular, holografik kartlar ve jel düğmeler.
uk|Космічний кубок|Райдужна траса в'ється космосом повз планету з кільцями: стрімкі зорі, золоті акценти, голографічні картки й гелеві кнопки.
zh|星际杯|彩虹赛道蜿蜒穿过深空，掠过一颗带环行星：飞驰的星光、金色点缀、全息卡片和果冻按钮。
""")

_t("kart-cup-item-box", """
en|Mystery Box|A rainbow question-mark box sparkles over a candy-coloured track, with balloons, a checkered line and first place.
ar|الصندوق الغامض|صندوق بعلامة استفهام بألوان قوس قزح يتلألأ فوق حلبة بألوان الحلوى، مع بالونات وخط نهاية مربع والمركز الأول.
cs|Tajemná krabice|Duhová krabice s otazníkem se třpytí nad tratí v barvách bonbonů, s balónky, šachovnicovou čárou a prvním místem.
de|Überraschungsbox|Eine Regenbogenbox mit Fragezeichen funkelt über einer bonbonbunten Strecke, mit Ballons, Zielstreifen und Platz eins.
es|Caja sorpresa|Una caja arcoíris con interrogación brilla sobre una pista color caramelo, con globos, línea a cuadros y primer puesto.
fa|جعبه‌ی اسرارآمیز|جعبه‌ای رنگین‌کمانی با علامت سؤال بالای پیستی به رنگ آب‌نبات می‌درخشد، با بادکنک‌ها، خط شطرنجی و مقام اول.
fr|Boîte mystère|Une boîte arc-en-ciel à point d'interrogation scintille au-dessus d'une piste acidulée, avec ballons, ligne à damier et première place.
hi|रहस्यमयी बक्सा|टॉफ़ी-रंगी ट्रैक के ऊपर चमकता इंद्रधनुषी सवालिया बक्सा, साथ में गुब्बारे, चेकर्ड लाइन और पहला स्थान।
id|Kotak Misteri|Kotak pelangi bertanda tanya berkilau di atas lintasan warna permen, dengan balon, garis kotak-kotak, dan juara pertama.
it|Scatola misteriosa|Una scatola arcobaleno col punto interrogativo brilla su una pista color caramella, con palloncini, linea a scacchi e primo posto.
ja|ミステリーボックス|キャンディカラーのコースの上できらめく虹色の「？」ボックス。風船、チェッカーのライン、そして1位。
ko|미스터리 박스|사탕 빛 트랙 위에서 반짝이는 무지개 물음표 상자. 풍선, 체커 결승선, 그리고 1등.
pl|Tajemnicze pudełko|Tęczowe pudełko ze znakiem zapytania lśni nad cukierkowym torem, z balonami, linią w szachownicę i pierwszym miejscem.
pt|Caixa surpresa|Uma caixa arco-íris com interrogação brilha sobre uma pista cor de bala, com balões, linha quadriculada e primeiro lugar.
ru|Загадочная коробка|Радужная коробка со знаком вопроса сверкает над карамельной трассой: шарики, клетчатая линия и первое место.
tr|Gizemli Kutu|Şeker renkli bir pistin üzerinde parıldayan gökkuşağı soru işaretli kutu; balonlar, damalı çizgi ve birincilik.
uk|Загадкова скринька|Райдужна скринька зі знаком питання сяє над цукерковою трасою: повітряні кульки, картата лінія й перше місце.
zh|神秘道具箱|彩虹色问号箱在糖果色赛道上闪闪发光，还有气球、方格终点线和第一名。
""")

_t("kart-cup-star-ribbon", """
en|Star Ribbon|A glowing rainbow track with dotted rails winds through a violet galaxy past a striped planet and shooting stars.
ar|شريط النجوم|حلبة متوهجة بألوان قوس قزح بحواجز منقطة تلتف عبر مجرة بنفسجية مرورًا بكوكب مخطط وشهب.
cs|Hvězdná stuha|Zářící duhová trať s tečkovanými svodidly se vine fialovou galaxií kolem pruhované planety a padajících hvězd.
de|Sternenband|Eine leuchtende Regenbogenstrecke mit gepunkteten Leitplanken windet sich durch eine violette Galaxie an einem Streifenplaneten vorbei.
es|Cinta estelar|Una pista arcoíris luminosa con barandas punteadas serpentea por una galaxia violeta junto a un planeta rayado y estrellas fugaces.
fa|روبان ستاره‌ای|پیستی رنگین‌کمانی و درخشان با نرده‌های نقطه‌دار از میان کهکشانی بنفش، از کنار سیاره‌ای راه‌راه و شهاب‌ها می‌پیچد.
fr|Ruban d'étoiles|Une piste arc-en-ciel lumineuse aux rails pointillés serpente dans une galaxie violette, près d'une planète rayée et d'étoiles filantes.
hi|तारों का रिबन|बिंदीदार रेलिंग वाला चमकता इंद्रधनुषी ट्रैक बैंगनी आकाशगंगा में धारीदार ग्रह और टूटते तारों के पास से बल खाता है।
id|Pita Bintang|Lintasan pelangi bercahaya berpagar titik-titik meliuk di galaksi ungu, melewati planet bergaris dan bintang jatuh.
it|Nastro di stelle|Una pista arcobaleno luminosa con guardrail a puntini serpeggia in una galassia viola, oltre un pianeta a strisce e stelle cadenti.
ja|スターリボン|点の灯るレールに縁取られた虹色のコースが、縞模様の惑星と流れ星のそばを抜けて紫の銀河を曲がりくねる。
ko|스타 리본|점선 난간을 두른 빛나는 무지개 트랙이 줄무늬 행성과 별똥별을 지나 보랏빛 은하를 굽이칩니다.
pl|Gwiezdna wstęga|Świetlisty tęczowy tor z kropkowanymi bandami wije się przez fioletową galaktykę obok pasiastej planety i spadających gwiazd.
pt|Fita estelar|Uma pista arco-íris brilhante com grades pontilhadas serpenteia por uma galáxia violeta, passando por um planeta listrado e estrelas cadentes.
ru|Звёздная лента|Сияющая радужная трасса с точечными бортиками вьётся сквозь фиолетовую галактику мимо полосатой планеты и падающих звёзд.
tr|Yıldız Şeridi|Noktalı bariyerli, parlayan bir gökkuşağı pisti mor bir galakside çizgili bir gezegen ve kayan yıldızların yanından kıvrılıyor.
uk|Зоряна стрічка|Сяйна райдужна траса з крапковими бортиками в'ється фіолетовою галактикою повз смугасту планету й падучі зорі.
zh|星光缎带|带点状护栏的发光彩虹赛道，穿过紫色星系，蜿蜒掠过条纹行星与流星。
""")

_t("pad-kart-cup", """
en|Item Boxes|Glassy rainbow item boxes with thick white rims and a sparkle, bouncing on every press.
ar|صناديق الأغراض|صناديق أغراض زجاجية بألوان قوس قزح بحواف بيضاء سميكة ولمعة، تقفز مع كل ضغطة.
cs|Krabice s předměty|Skleněné duhové krabice s předměty, silným bílým lemem a jiskřičkou, které při každém stisku poskočí.
de|Item-Boxen|Gläserne Regenbogen-Itemboxen mit dickem weißem Rand und einem Funkeln, die bei jedem Druck hüpfen.
es|Cajas de objetos|Cajas de objetos arcoíris de cristal con gruesos bordes blancos y un destello, que rebotan con cada pulsación.
fa|جعبه‌های آیتم|جعبه‌های آیتم شیشه‌ای و رنگین‌کمانی با لبه‌های سفید ضخیم و یک درخشش، که با هر لمس بالا می‌پرند.
fr|Boîtes à objets|Boîtes à objets arc-en-ciel en verre, épais bord blanc et petite étincelle, qui rebondissent à chaque pression.
hi|आइटम बॉक्स|मोटे सफ़ेद किनारों और एक चमक वाले काँच जैसे इंद्रधनुषी आइटम बॉक्स, जो हर दबाव पर उछलते हैं।
id|Kotak Item|Kotak item pelangi bening dengan bingkai putih tebal dan kilau, memantul setiap kali ditekan.
it|Scatole oggetto|Scatole oggetto arcobaleno in vetro con spesso bordo bianco e uno scintillio, che rimbalzano a ogni pressione.
ja|アイテムボックス|太い白縁ときらめきを持つ、ガラスのような虹色アイテムボックス。押すたびに弾む。
ko|아이템 박스|두꺼운 흰 테두리와 반짝임을 지닌 유리 같은 무지개 아이템 박스. 누를 때마다 통통 튑니다.
pl|Skrzynki z przedmiotami|Szklane tęczowe skrzynki z grubą białą obwódką i iskierką, podskakujące przy każdym naciśnięciu.
pt|Caixas de itens|Caixas de itens arco-íris de vidro com bordas brancas grossas e um brilho, que quicam a cada toque.
ru|Коробки с призами|Стеклянные радужные коробки с толстой белой каймой и искоркой, подпрыгивающие при каждом нажатии.
tr|Eşya Kutuları|Kalın beyaz kenarlı, pırıltılı, cam gibi gökkuşağı eşya kutuları; her basışta zıplıyor.
uk|Скриньки з бонусами|Скляні райдужні скриньки з товстою білою облямівкою та іскоркою, що підстрибують від кожного натиску.
zh|道具箱|带粗白边和闪光的玻璃质感彩虹道具箱，每次按下都会弹跳。
""")
