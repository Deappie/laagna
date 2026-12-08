# Builds the 10IT lesson 13 PDFs in public/files/:
#   turvalisus-konspekt.pdf and tunnitoo-turvalisus.pdf (group presentation task, no homework).
# Uses the helpers and the look of scripts/tund_10it.py.
# Needs ReportLab (pip install reportlab) and the macOS system fonts Arial and Menlo.
# Run from the project root: python scripts/tund13_10it.py
import sys

from reportlab.graphics.shapes import Drawing, Line, Rect
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import CondPageBreak, KeepTogether, Spacer

from tund_10it import GREEN, MUTED, arrow, figure, intro_box, numbered, proovi, subtitle, table, text

from pdf_common import BLUE, NAVY, PALE, WIDTH, build, bullets, c, h2, intro, note, p, title

SUBJECT = '10IT · Sissejuhatus infotehnoloogiasse'
RED = HexColor('#B03A3A')


# ---------------------------------------------------------------- joonised

def hash_drawing():
    d = Drawing(WIDTH, 92)
    y = 40
    d.add(Rect(4, y, 92, 30, rx=6, fillColor=white, strokeColor=BLUE, strokeWidth=1.2))
    text(d, 50, y + 11, 'parool', 10, NAVY, 'Mono')
    d.add(Rect(160, y - 4, 120, 38, rx=6, fillColor=PALE, strokeColor=BLUE, strokeWidth=1.2))
    text(d, 220, y + 18, 'räsifunktsioon', 9, NAVY, 'Sans-Bold')
    text(d, 220, y + 5, 'SHA-256', 7.5, MUTED)
    d.add(Rect(344, y, WIDTH - 348, 30, rx=6, fillColor=white, strokeColor=BLUE, strokeWidth=1.2))
    text(d, 344 + (WIDTH - 348) / 2, y + 11, '365bdc6ae8c657d0…', 9, NAVY, 'Mono')
    arrow(d, 98, y + 15, 158, y + 15, GREEN)
    arrow(d, 282, y + 15, 342, y + 15, GREEN)
    text(d, 128, y + 21, 'lihtne', 7.5, GREEN)
    text(d, 312, y + 21, 'lihtne', 7.5, GREEN)
    # the way back is crossed out
    d.add(Line(342, y - 12, 98, y - 12, strokeColor=RED, strokeWidth=1.2, strokeDashArray=[4, 3]))
    d.add(Line(214, y - 20, 226, y - 4, strokeColor=RED, strokeWidth=1.6))
    d.add(Line(214, y - 4, 226, y - 20, strokeColor=RED, strokeWidth=1.6))
    text(d, 220, y - 32, 'tagasi ei saa: räsist parooli välja arvutada ei ole võimalik', 8, RED)
    text(d, WIDTH / 2, 84, 'sama parool annab alati sama räsi, natuke teine parool annab täiesti teise räsi', 8, MUTED)
    return d


# ---------------------------------------------------------------- konspekt

konspekt = [
    p('Turvalisus internetis', title),
    subtitle('13. tund', 'konspekt'),

    intro_box('Eelmises tunnis nägime, et HTTPS-i lukk kaitseb sinu andmeid teel, aga ei ütle, kas leht on aus. Täna '
              'vaatame, kuidas kaitsta kontot: kuidas paroole murtakse, kuidas leht sinu parooli hoiab, mis on '
              'kaheastmeline tuvastamine ja kuidas petukirja ära tunda. Lahenda „Proovi ise“ kastid, vastused on '
              'lõpus.<br/><br/>'
              '<b>Pärast seda tundi oskad:</b><br/>'
              '• arvutada, mitu võimalust on paroolil ja kui kaua läheks nende läbiproovimiseks;<br/>'
              '• selgitada, mis on räsi ja miks ühe lehe leke ohustab ka teisi kontosid;<br/>'
              '• selgitada, mida kaheastmeline tuvastamine juurde annab;<br/>'
              '• tunda ära õngitsuskirja ja teada, mida teha, kui juba klõpsasid.'),

    p('Kuidas parool murtakse', h2),
    p('Parooli äraarvamiseks on kolm põhilist viisi. Esimene on <b>arvamine</b>: igal aastal avaldatakse lekkinud '
      'paroolide edetabel ja selle tipus on aastast aastasse ' + c('123456') + ', ' + c('password') + ' ja '
      + c('qwerty') + '. Ründaja proovib need esimesena. Teine on <b>sõnastik</b>: pikk nimekiri päris sõnadest, '
      'nimedest ja varem lekkinud paroolidest koos tavaliste muudatustega, nagu ' + c('Kass2025!') + '. Kolmas on '
      '<b>jõumeetod</b>: proovitakse lihtsalt kõik võimalused järjest läbi, ' + c('aaaa') + ', ' + c('aaab') + ', '
      + c('aaac') + ' ja nii edasi.'),
    p('Esimese kahe vastu aitab ainult see, et parool ei ole sõna ega levinud muster. Jõumeetodi vastu aitab pikkus. '
      'Vaatame, miks.'),

    p('Mitu võimalust on paroolil?', h2),
    p('Mäletad esimesest tunnist: igal bitil on 2 võimalust, nii et 8 bitil on 2<super>8</super> = 256 võimalust. Paroolis on '
      'iga tähemärk nagu üks „bitt“, ainult võimalusi on rohkem. Kui parool koosneb väikestest tähtedest a–z, on igal '
      'kohal 26 võimalust ja 8 tähemärgiga paroolil 26<super>8</super> võimalust.'),
    table(['Mis tähemärgid', 'Võimalusi ühel kohal'], [
        ['ainult numbrid 0–9', '10'],
        ['väikesed tähed a–z', '26'],
        ['väikesed ja suured tähed', '52'],
        ['tähed ja numbrid', '62'],
        ['tähed, numbrid ja märgid nagu ! ? # %', 'umbes 94'],
    ], [WIDTH * 0.6, WIDTH * 0.4]),
    Spacer(1, 6),
    p('Meie näidetes kasutame ladina tähestikku ilma täpitähtedeta.'),
    proovi('1', 'Mitu võimalust on neljakohalisel PIN-koodil? Mitu korda rohkem võimalusi tuleb juurde, kui väikestest '
                'tähtedest koosnevale paroolile lisada üks täht?'),

    p('Kui kaua läheb?', h2),
    p('Oletame, et ründajal on lekkinud andmebaas ja võimas graafikakaart, mis proovib <b>10 miljardit</b> '
      '(10<super>10</super>) parooli sekundis. See on päris arvutite puhul tavaline suurusjärk.'),
    table(['Parool', 'Võimalusi', 'Aega kõigi läbiproovimiseks'], [
        ['8 väikest tähte', '26<super>8</super> ≈ 2,1 · 10<super>11</super>', '<b>21 sekundit</b>'],
        ['8 tähte ja numbrit', '62<super>8</super> ≈ 2,2 · 10<super>14</super>', '6 tundi'],
        ['12 väikest tähte', '26<super>12</super> ≈ 9,5 · 10<super>16</super>', '110 päeva'],
        ['12 tähte ja numbrit', '62<super>12</super> ≈ 3,2 · 10<super>21</super>', '<b>10 000 aastat</b>'],
    ], [WIDTH * 0.3, WIDTH * 0.32, WIDTH * 0.38]),
    Spacer(1, 6),
    p('Arvutus käib nii: võimalused jagatud kiirusega. Näiteks 2,1 · 10<super>11</super> : 10<super>10</super> = 21 sekundit. '
      'Aastaks teisendamisel kasuta, et aastas on umbes 3,2 · 10<super>7</super> sekundit.'),
    p('Pane tähele, mis annab rohkem. Kui lisada 8 väikesele tähele suured tähed ja numbrid, läheb aega 21 sekundi '
      'asemel 6 tundi. Kui teha parool lihtsalt pikemaks, 12 väikest tähte, läheb 110 päeva. <b>Pikkus loeb rohkem kui '
      'keerulisus</b>, sest pikkus on astendaja.'),
    note('<b>Hea parool</b> on pikk ja seda pole kuskil mujal kasutatud. Kõige lihtsam viis: mitu juhuslikku sõna '
         'järjest, näiteks ' + c('lumi-tool-kurk-akvaarium') + '. Seda on lihtne meelde jätta ja raske ära arvata. '
         'Oma nimi, sünnipäev, lemmiklooma nimi või lemmikansambel ei sobi, sest need on sinu kohta leitavad.'),
    p('<b>Lihtsustus.</b> Tabeli ajad kehtivad siis, kui ründajal on lekkinud andmebaas ja ta saab proovida oma arvutis. '
      'Kui ründaja proovib otse lehe sisselogimisvormil, lubab leht tavaliselt ainult mõne katse ja paneb siis konto '
      'lukku, nagu pangakaart kolme vale PIN-i järel.'),

    p('Kuidas leht sinu parooli hoiab', h2),
    p('Korralik leht ei hoia sinu parooli üldse. Ta hoiab parooli <b>räsi</b> (ingl <i>hash</i>). Räsifunktsioon on '
      'arvutus, mis teeb suvalisest tekstist pika arvu. Sama tekst annab alati sama räsi, aga räsist teksti tagasi saada '
      'ei ole võimalik.'),
    figure(hash_drawing(), 'Räsifunktsioon käib ainult ühes suunas.'),
    p('Võrdlus köögist: praest saab teha hakkliha, aga hakklihast enam praadi tagasi ei saa. Sõna ' + c('parool')
      + ' SHA-256 räsi algab ' + c('365bdc6a') + '. Sõna ' + c('Parool') + ' suure algustähega räsi algab '
      + c('f24c4eda') + '. Üks täht muutus ja räsi on täiesti teine.'),
    p('Kui logid sisse, arvutab leht sinu kirjutatud parooli räsi ja võrdleb seda andmebaasis olevaga. Kui klapib, '
      'oled sees. Nii ei näe sinu parooli isegi lehe töötaja.'),
    p('Miks siis lekked ohtlikud on? Kui andmebaas varastatakse, saab ründaja räsid. Tagasi arvutada ta neid ei saa, '
      'aga ta saab arvata: võtab sõnastikust sõna, arvutab selle räsi ja vaatab, kas see on nimekirjas. Täpselt seda '
      'arvamist ülemine tabel mõõtiski. Lühike või levinud parool leitakse kiiresti, pikk ja juhuslik mitte.'),
    proovi('2', 'Mänguräsi: A = 1, B = 2, … Z = 26, liida tähtede numbrid kokku ja jäta alles kaks viimast numbrit. '
                'Näiteks ' + c('KASS') + ' = 11 + 1 + 19 + 19 = 50. Mis on ' + c('TERE') + ' räsi? Leia ka teine '
                'sõna, mille räsi on 50.'),
    p('Mänguräsis on palju sõnu sama räsiga, päris räsis mitte. SHA-256 räsil on 2<super>256</super> võimalikku väärtust, see on '
      'arv, milles on 78 numbrit. Kahte sama räsiga teksti pole keegi kunagi leidnud.'),

    p('Üks parool kõikjal', h2),
    p('Iga aasta lekib kuskil mõne lehe andmebaas. Kui kasutad sama parooli ka mujal, proovib ründaja sinu e-posti '
      'aadressi ja leitud parooli kohe ka teistel lehtedel: e-postis, Instagramis, Steamis. Seda tehakse automaatselt, '
      'miljonite kontodega korraga. Üks väike unustatud mängufoorum võib nii avada sinu e-posti ja e-posti kaudu saab '
      'vahetada kõigi teiste kontode paroolid.'),
    p('Seepärast on reegel: <b>igal kontol oma parool.</b> Kuidas neid kõiki meeles pidada? Ei peagi. '
      '<b>Paroolihaldur</b> on programm, mis hoiab paroole krüpteeritult ja täidab need sinu eest. Selline on olemas '
      'brauseris ja telefonis, eraldi programmid on näiteks Bitwarden ja 1Password. Meeles tuleb pidada ainult ühte head '
      'parooli, millega haldur avaneb.'),
    p('Lehel ' + c('haveibeenpwned.com') + ' saab kontrollida, kas sinu e-posti aadress on mõnes teadaolevas lekkes. '
      'Kui on, vaheta selle lehe parool ja kõik kohad, kus sama parool kasutusel oli.'),

    CondPageBreak(250),
    p('Kaheastmeline tuvastamine', h2),
    p('Kui parool ikkagi lekib, aitab teine lukk. Sisselogimisel saab ennast tõestada kolme liiki asjadega:'),
    table(['Liik', 'Näide'], [
        ['midagi, mida <b>tead</b>', 'parool, PIN-kood'],
        ['midagi, mis sul <b>on</b>', 'telefon, ID-kaart, turvavõti'],
        ['midagi, mis sa <b>oled</b>', 'sõrmejälg, nägu'],
    ], [WIDTH * 0.4, WIDTH * 0.6]),
    Spacer(1, 6),
    p('<b>Kaheastmeline tuvastamine</b> (ingl <i>2FA, two-factor authentication</i>) tähendab, et lisaks paroolile '
      'küsitakse midagi teisest liigist. Tavaliselt on see kood telefonis: SMS-iga või äpist nagu Google '
      'Authenticator, mis teeb iga 30 sekundi järel uue kuuekohalise koodi. Nüüd ei piisa ründajale ainult paroolist, '
      'tal peaks olema ka sinu telefon.'),
    p('Eestis kasutad sa kaheastmelist tuvastamist ilmselt iga päev. Smart-ID ja ID-kaart on just see: telefon või kaart '
      'on asi, mis sul on, ja PIN-kood on asi, mida tead.'),
    note('<b>Kood on sinu jaoks, mitte kellegi teise jaoks.</b> Päris teenus ei küsi sinult kunagi koodi telefonis ega '
         'meilis. Kui keegi palub „saada mulle see kood, mis sulle tuli“, proovib ta sinu kontosse sisse logida. Kui '
         'Smart-ID küsib PIN-koodi ajal, mil sa ise midagi ei teinud, ära kinnita. Kui ise logid sisse, vaata, et '
         'kontrollkood telefonis klapib lehel olevaga.'),

    p('Õngitsus: kui petis küsib ise', h2),
    p('Kõige lihtsam viis parooli saada pole seda murda, vaid lihtsalt küsida. <b>Õngitsus</b> (ingl <i>phishing</i>, '
      'sõnast <i>fishing</i>, kalastamine) on kiri, SMS või kõne, mis teeskleb, et tuleb pangast, pakiautomaadist, '
      'koolist või sõbralt, ja püüab sind panema midagi tegema: klõpsama lingil, sisestama parooli, PIN-koodi või '
      'kaardiandmeid, maksma „väikese tasu“.'),
    p('Petised saadavad sama kirja tuhandetele. Kui üks sajast usub, on neil tööpäev tehtud. Seepärast on petukirjadel '
      'samad tunnused:'),
    table(['Tunnus', 'Näide'], [
        ['<b>Kiire!</b> Tähtaeg või hirm.', '„Teie konto suletakse 24 tunni jooksul.“'],
        ['<b>Liiga hea, et olla tõsi.</b>', '„Palju õnne, võitsid iPhone’i! Tasu ainult saatekulu 2 €.“'],
        ['<b>Vale aadress.</b> Saatja või link ei ole päris firma domeenil.', c('swedbank.ee.kinnita-konto.com')
         + ', ' + c('omniva-pakk.info')],
        ['<b>Küsib salajast.</b> Parool, PIN, kood, kaardi number.', '„Kinnitage oma andmed Smart-ID PIN-koodidega.“'],
        ['<b>Ootamatu.</b> Sa ei oodanud pakki, võitu ega arvet.', '„Teie pakk ootab, maksa tolli 1,99 €.“'],
        ['<b>Tuttav, aga imelik.</b> Sõbra konto, aga mitte tema moodi.', '„Kas see oled sina selles videos? 😱“ ja '
                                                                          'link'],
    ], [WIDTH * 0.48, WIDTH * 0.52]),
    Spacer(1, 6),
    p('Kõige kindlam kontroll on eelmise tunni oskus: <b>loe lingi aadressi paremalt vasakule.</b> Arvutis näed lingi '
      'tegelikku aadressi, kui hoiad hiirt lingi kohal ilma klõpsamata. Kui kahtled, ära kasuta kirjas olevat linki. '
      'Kirjuta lehe aadress ise aadressiribale või ava äpp ja vaata, kas seal on mingi teade.'),
    p('Kirjavead olid varem hea tunnus, aga enam mitte: tehisintellekt kirjutab petukirjad tänapäeval laitmatus eesti '
      'keeles. Ära usalda kirja selle järgi, et see on ilus.'),
    proovi('3', 'SMS: „Teie pakk ei mahtunud pakiautomaati. Uueks kohaletoimetamiseks tasuge 1,99 €: '
                + c('https://omniva.ee-tarne.com/maksa') + '“. Leia vähemalt kaks tunnust, mis näitavad, et see on pettus.'),

    CondPageBreak(250),
    p('Kui juba klõpsasid', h2),
    p('Juhtub ka kõige targematega. Häbeneda pole vaja, tähtis on kiiresti tegutseda:'),
    *numbered([
        '<b>Klõpsasid, aga midagi ei sisestanud:</b> pane leht kinni. Tavaliselt ei juhtu rohkem midagi. Kui midagi '
        'laaditi alla, ära seda ava.',
        '<b>Sisestasid parooli:</b> vaheta see parool kohe, päris lehel, mitte kirja lingi kaudu. Vaheta ka kõikjal, kus '
        'sama parool kasutusel oli. Lülita sisse kaheastmeline tuvastamine.',
        '<b>Sisestasid kaardi andmed, panga andmed või kinnitasid Smart-ID-ga:</b> helista kohe oma panka. Pangad '
        'vastavad ööpäev läbi ja saavad kaardi sulgeda ja makse peatada. Iga minut loeb.',
        '<b>Räägi kellelegi:</b> vanemale, õpetajale või kooli IT-inimesele. Kahekesi on lihtsam õigesti tegutseda.',
        '<b>Teavita:</b> petukirja võid saata Riigi Infosüsteemi Ameti intsidentide meeskonnale CERT-EE aadressil '
        + c('cert@cert.ee') + '. Kui kaotasid raha, tee avaldus politseisse.',
    ]),

    CondPageBreak(200),
    p('Mida tunnis teeme', h2),
    *numbered([
        '<b>Teooria.</b> Läbime selle konspekti: paroolid, räsi, kaheastmeline tuvastamine ja õngitsus.',
        '<b>Rühmatöö.</b> Jaguneme 4–5 meeskonda. Iga meeskond teeb ühe teema kohta kuni viieminutilise esitluse ja '
        'esitab selle klassile. Teemad ja reeglid on rühmatöö lehel.',
        '<b>Kodutööd sel korral ei ole.</b>',
    ]),

    CondPageBreak(330),
    p('Sõnastik', h2),
    table(['Sõna', 'Tähendus'], [
        ['<b>sõnastikurünne</b>', 'paroolide proovimine sõnade ja varem lekkinud paroolide nimekirjast'],
        ['<b>jõumeetod</b>', 'kõigi võimaluste järjest läbiproovimine'],
        ['<b>räsi</b>', 'tekstist arvutatud pikk arv. Tagasi teksti sellest ei saa'],
        ['<b>leke</b>', 'lehe andmebaas on varastatud ja avalikuks tulnud'],
        ['<b>paroolihaldur</b>', 'programm, mis hoiab paroole krüpteeritult ja täidab need sinu eest'],
        ['<b>kaheastmeline tuvastamine</b>', 'lisaks paroolile on vaja ka teist asja, näiteks koodi telefonis'],
        ['<b>õngitsus</b>', 'petukiri, -SMS või -kõne, mis püüab sinult andmeid või raha välja meelitada'],
        ['<b>CERT-EE</b>', 'Riigi Infosüsteemi Ameti meeskond, kellele saab petukirjadest teada anda'],
    ], [WIDTH * 0.32, WIDTH * 0.68]),

    CondPageBreak(200),
    p('„Proovi ise“ vastused', h2),
    *numbered([
        '10<super>4</super> = 10 000 võimalust. Ühe tähe lisamine korrutab võimaluste arvu 26-ga.',
        c('TERE') + ' = 20 + 5 + 18 + 5 = 48. Räsi 50 annab näiteks ' + c('SASK') + ', samad tähed teises järjekorras (räsi jaoks ei pea see olema päris sõna). '
        'Sobib iga sõna, mille tähtede summa on 50 või 150.',
        'Ootamatu pakk ja kiire makse. Domeen on ' + c('ee-tarne.com') + ', mitte ' + c('omniva.ee') + ': loe paremalt '
        'vasakule. Ka küsitakse raha lingi kaudu.',
    ]),
]


# ---------------------------------------------------------------- rühmatöö

def teema(n, name, items, example):
    return KeepTogether([
        p(f'Teema {n}. {name}', ParagraphStyle('teema', parent=h2, fontSize=12, leading=15, spaceBefore=8)),
        *bullets(*items),
        p('<b>Näide:</b> ' + example),
        Spacer(1, 4),
    ])


tunnitoo = [
    p('Rühmatöö: esitlus', title),
    subtitle('13. tund', 'rühmatöö'),
    p('Pärast teooriaosa jagunete 4–5 meeskonda. Iga meeskond saab ühe teema, teeb selle kohta lühikese esitluse ja '
      'esitab selle klassile. Teie esitlusest peab klass päriselt midagi juurde õppima: mõelge, kuidas te seda '
      'sõbrale selgitaksite, kes kasutab igal pool sama parooli.', intro),

    p('Reeglid', h2),
    *bullets(
        'Meeskonnas on 4–5 inimest. Esitluses räägib igaüks vähemalt korra.',
        'Esitlus kestab <b>kõige rohkem 5 minutit</b>. Õpetaja hoiab aega ja viie minuti pärast esitlus lõpeb, ükskõik '
        'kus te parasjagu olete. Proovige korra läbi.',
        'Slaide on kuni 6. Slaidil on vähe teksti: pilt, joonis või paar märksõna. Selgitus tuleb teie suust.',
        'Igas esitluses on <b>üks näide</b>: arvutus, joonis või sõnum, mille te klassi ees samm-sammult läbi teete. '
        'Mida teie teemas näidata, on allpool kirjas.',
        'Lõpus esitate klassile <b>ühe küsimuse</b>, millele saab teie esitluse põhjal vastata.',
        'Kasutage konspekti. Internetist võite otsida pilte ja lisainfot, aga iga slaid peab olema teile endale arusaadav.',
        '<b>Ärge näidake ühtegi päris parooli, koodi ega kellegi e-posti aadressi</b>, ka mitte oma.',
        'Esitluse võite teha PowerPointis, Google Slidesis või Canvas.',
    ),

    p('Saatmine', h2),
    p('Saatke esitlus <b>enne esitluste algust</b> aadressile <b>mtsopo@taltech.ee</b>. Esitlusi näitame õpetaja '
      'arvutist, nii et ilma saatmata pole midagi näidata. Kirja pange:'),
    *bullets(
        'teema number ja kõigi meeskonnaliikmete nimed;',
        'fail (.pptx või .pdf) või Google Slidesi või Canva link, mille saab lingiga avada;',
        'faili nimi kujul ' + c('tund13-teema3-Mari-Jaan-Kati.pptx') + '.',
    ),

    p('Tunni ajakava', h2),
    table(['Aeg', 'Mis toimub'], [
        ['0–15 min', 'Teooria: paroolid, räsi, kaheastmeline tuvastamine ja õngitsus. Kõik on ka konspektis.'],
        ['15–20 min', 'Meeskonnad ja teemad.'],
        ['20–60 min', 'Esitluse tegemine. Jagage töö kohe ära: üks teeb slaidid, teised valmistavad ette näite ja selle, '
         'mida räägite. Viimase viie minutiga proovige aeg läbi ja saatke fail ära.'],
        ['60–90 min', 'Esitlused, igaüks kuni 5 minutit, ja iga esitluse lõpus üks küsimus klassile.'],
    ], [WIDTH * 0.18, WIDTH * 0.82]),

    p('Teemad', h2),
    note('Kui meeskondi on neli, ühendage teemad 2 ja 3 üheks: „Lekked, räsi ja paroolihaldur“. Võtke siis ühest '
         'teemast näide ja teisest joonis.'),
    teema(1, 'Kuidas parool murtakse', [
        'Kolm viisi: arvamine, sõnastik ja jõumeetod. Mis on lekkinud paroolide edetabelis?',
        'Kuidas arvutada, mitu võimalust paroolil on? Miks see meenutab bitte?',
        'Miks pikkus loeb rohkem kui keerulisus? Milline on hea parool?',
        'Miks lehe sisselogimisvormil nii kiiresti proovida ei saa?',
    ], 'arvutage klassi ees samm-sammult, kui kaua kulub 10 miljardi katsega sekundis 8 väikese tähega parooli ja 12 '
       'tähe ja numbriga parooli läbiproovimiseks. Aastas on umbes 3,2 · 10<super>7</super> sekundit.'),
    teema(2, 'Räsi: kuidas leht sinu parooli hoiab', [
        'Mis on räsi? Miks sellest parooli tagasi saada ei saa? Kasutage hakkliha võrdlust või leidke oma.',
        'Kuidas sisselogimine räsi abil töötab?',
        'Mida ründaja lekkinud räsidega teeb?',
        'Miks päris räsil (SHA-256) ei ole kahte sama räsiga parooli, mänguräsil aga on?',
    ], 'mänguräsi (A = 1 … Z = 26, liida kokku, jäta kaks viimast numbrit). Arvutage klassiga koos ühe sõna räsi. '
       'Siis andke klassile „lekkinud“ räsi ja neli sõna, millest üks on parool, ja laske neil see üles leida.'),
    teema(3, 'Üks parool kõikjal ja paroolihaldur', [
        'Mis juhtub, kui ühe lehe andmebaas lekib ja sama parool on ka mujal?',
        'Miks on e-post kõige tähtsam konto?',
        'Mis on paroolihaldur? Mis on selle head ja halvad küljed?',
        'Mida näitab leht haveibeenpwned.com ja mida teha, kui sinu aadress on lekkes?',
    ], 'joonistage, kuidas ühe väikese mängufoorumi leke viib samm-sammult sinu e-posti ja sealt kõigi teiste '
       'kontodeni. Siis joonistage sama pilt nii, et igal kontol on oma parool.'),
    teema(4, 'Kaheastmeline tuvastamine', [
        'Kolm liiki tõendeid: midagi, mida tead, mis sul on ja mis sa oled.',
        'Kuidas töötavad SMS-kood ja koodiäpp (näiteks Google Authenticator)?',
        'Miks on Smart-ID ja ID-kaart kaheastmeline tuvastamine?',
        'Miks ei tohi kunagi kellelegi koodi saata? Mida teha, kui Smart-ID küsib PIN-i, aga sa ise midagi ei teinud?',
    ], 'joonistage sisselogimine kahe sammuga: parool, siis kood telefonis. Näidake, kuhu jääb pidama ründaja, kellel on '
       'ainult sinu parool. Siis näidake petuskeemi „saada mulle see kood“ ja kus selles skeemis kood ründajani jõuab.'),
    teema(5, 'Õngitsus ja kui juba klõpsasid', [
        'Mis on õngitsus ja miks petised saadavad sama kirja tuhandetele?',
        'Petukirja tunnused: kiirustamine, liiga hea pakkumine, vale aadress, salajase küsimine.',
        'Kuidas lingi aadressi kontrollida? (Loe paremalt vasakule, nagu 12. tunnis.)',
        'Mida teha, kui juba klõpsasid või sisestasid parooli või kaardi andmed?',
    ], 'mõelge ise välja üks petusõnum <b>väljamõeldud</b> firma nimel, näiteks „Pakiekspress“, ja näidake see '
       'slaidil. Pange sinna vähemalt neli tunnust. Klass otsib tunnused üles, siis näitate, kus need olid.'),
]


BUILDS = {
    'turvalisus-konspekt': ('Turvalisus internetis', konspekt),
    'tunnitoo-turvalisus': ('Rühmatöö: esitlus', tunnitoo),
}

if __name__ == '__main__':
    for name in sys.argv[1:] or BUILDS:
        doc_title, story = BUILDS[name]
        build(f'public/files/{name}.pdf', doc_title, f'{SUBJECT} · {doc_title}', story, SUBJECT)
