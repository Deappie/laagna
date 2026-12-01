# Builds the 11IT lesson 12 PDFs in public/files/:
#   sqlite-konspekt.pdf, tunnijuhend-sqlite.pdf and kodutoo-sqlite.pdf (fillable).
# SERVER_12 and KONTROLLI_12 are also used by teacher/scripts/andmebaas_11it.py, which builds the starter zip
# public/files/tunnitoo-sqlite.zip and the tested solution in teacher/11it/andmebaas/.
# Needs ReportLab (pip install reportlab) and the macOS system fonts Arial and Menlo.
# Run from the project root: python scripts/tund12_11it.py
import sys

from reportlab.graphics.shapes import Drawing
from reportlab.platypus import CondPageBreak, KeepTogether, Spacer

from tund8_9_11it import (GREEN, MUTED, SERVER_9, arrow, box, code_file, figure, numbered, proovi, see, stuck, subtitle,
                          text)

from pdf_common import (PALE, WIDTH, Field, build, bullets, c, code, code_parts, explain, h2, intro, label, label_b,
                        note, p, question, row, table, title)

SUBJECT = '11IT · Veebirakendused'

# ---------------------------------------------------------------- kood

DB_12 = '''
const db = new DatabaseSync('sookla.db');

db.exec(`
  CREATE TABLE IF NOT EXISTS arvustused (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    toit TEXT NOT NULL,
    hinne INTEGER NOT NULL,
    kommentaar TEXT NOT NULL
  )
`);

const { kokku } = db.prepare('SELECT COUNT(*) AS kokku FROM arvustused').get();
if (kokku === 0) {
  const lisa = db.prepare(
    'INSERT INTO arvustused (toit, hinne, kommentaar) VALUES (?, ?, ?)',
  );
  lisa.run('Kanakaste riisiga', 5, 'Parim toit sel nädalal!');
  lisa.run('Hernesupp', 3, 'Natuke liiga paks.');
  lisa.run('Makaronid hakklihaga', 4, 'Klassika, alati hea.');
}
'''

GET_12 = '''
app.get('/api/arvustused', (req, res) => {
  const arvustused = db.prepare('SELECT * FROM arvustused ORDER BY id DESC').all();
  res.json(arvustused);
});
'''

NEW_12 = '''
  const tulemus = db
    .prepare('INSERT INTO arvustused (toit, hinne, kommentaar) VALUES (?, ?, ?)')
    .run(toit.trim(), hinne, kommentaar.trim());

  const uus = {
    id: tulemus.lastInsertRowid,
    toit: toit.trim(),
    hinne,
    kommentaar: kommentaar.trim(),
  };
  res.status(201).json(uus);
});
'''

DELETE_12 = '''
app.delete('/api/arvustused/:id', (req, res) => {
  const id = Number(req.params.id);
  const leitud = db.prepare('SELECT * FROM arvustused WHERE id = ?').get(id);

  if (!leitud) {
    res.status(404).json({ viga: 'Sellist arvustust pole.' });
    return;
  }

  db.prepare('DELETE FROM arvustused WHERE id = ?').run(id);
  res.json(leitud);
});
'''

_POST_START = SERVER_9.index("app.post(")
_CHECK_END = SERVER_9.index('  const uus =')
POST_12 = SERVER_9[_POST_START:_CHECK_END] + NEW_12.lstrip('\n')

SERVER_12 = (
    "const express = require('express');\n"
    "const { DatabaseSync } = require('node:sqlite');\n\n"
    "const app = express();\n\n"
    "app.use(express.json());\n"
    + DB_12
    + "\napp.get('/', (req, res) => {\n  res.send('Tere! Söökla server töötab.');\n});\n"
    + GET_12
    + '\n' + POST_12
    + DELETE_12
    + SERVER_9[SERVER_9.index("\napp.get('/api/menyy'"):]
)
assert SERVER_12.count('app.post(') == 1 and 'let arvustused' not in SERVER_12

# The unsafe version, shown only in the konspekt and the teacher's demo.
DELETE_BAD = '''
app.delete('/api/arvustused/:id', (req, res) => {
  const id = req.params.id;
  const leitud = db.prepare(`SELECT * FROM arvustused WHERE id = ${id}`).get();
  if (!leitud) {
    res.status(404).json({ viga: 'Sellist arvustust pole.' });
    return;
  }
  db.prepare(`DELETE FROM arvustused WHERE id = ${id}`).run();
  res.json(leitud);
});
'''

KONTROLLI_12 = r'''// Kontrollib, kas sinu söökla server hoiab arvustusi SQLite'i andmebaasis (12. tund).
// Käivita server (cd server, node index.js) ja tee teises terminalis projekti peakaustas: node kontrolli.mjs
// Kontroll lisab ühe testarvustuse ja kustutab selle siis ära. Sinu enda arvustusi see ei puutu.
import { existsSync, readFileSync } from 'node:fs';

process.removeAllListeners('warning');
const { DatabaseSync } = await import('node:sqlite');

const URL = 'http://localhost:3000/api/arvustused';
const FAIL = 'server/sookla.db';
let punkte = 0;
let kokku = 0;

function tulemus(ok, tekst, vihje) {
  kokku++;
  if (ok) punkte++;
  console.log((ok ? '  korras  ' : '  VIGA    ') + tekst + (ok || !vihje ? '' : '\n           vihje: ' + vihje));
}

async function paring(meetod, aadress, keha) {
  const seaded = { method: meetod };
  if (keha !== undefined) {
    seaded.headers = { 'Content-Type': 'application/json' };
    seaded.body = JSON.stringify(keha);
  }
  const vastus = await fetch(aadress, seaded);
  let andmed = null;
  try {
    andmed = await vastus.json();
  } catch {}
  return { staatus: vastus.status, andmed };
}

if (!existsSync('server/index.js')) {
  console.log('Faili server/index.js ei leitud. Käivita kontroll projekti peakaustas, seal kus on vite.config.ts.');
  process.exit(1);
}

console.log('Kood: server/index.js');
const kood = readFileSync('server/index.js', 'utf8');
tulemus(!/let\s+arvustused\s*=\s*\[/.test(kood), 'massiivi let arvustused = [ ... ] enam pole',
  'andmed on nüüd andmebaasis, massiivi ja jargmineId võid ära kustutada');
tulemus(!/(prepare|exec)\(\s*`[^`]*\$\{/.test(kood), 'SQL-i teksti sees pole ${...}',
  'kasutaja andmed käivad ?-märgi kohale: .run(id) või .get(id), mitte SQL-i teksti sisse');

let db = null;
function reaArv() {
  try {
    return db.prepare('SELECT COUNT(*) AS n FROM arvustused').get().n;
  } catch {
    return null;
  }
}
function rida(id) {
  try {
    return db.prepare('SELECT * FROM arvustused WHERE id = ?').get(id);
  } catch {
    return undefined;
  }
}

try {
  console.log('GET /api/arvustused');
  const algus = await paring('GET', URL);
  tulemus(algus.staatus === 200 && Array.isArray(algus.andmed), 'vastab 200 ja massiiviga',
    'kas server töötab ja GET-marsruut saadab SELECT-i tulemuse?');

  console.log('Andmebaasi fail');
  tulemus(existsSync(FAIL), 'fail server/sookla.db on olemas',
    "kas koodis on new DatabaseSync('sookla.db') ja server käivitati kaustas server?");
  if (existsSync(FAIL)) db = new DatabaseSync(FAIL, { readOnly: true });
  tulemus(db !== null && reaArv() !== null, 'failis on tabel arvustused',
    'kas CREATE TABLE IF NOT EXISTS arvustused on enne marsruute?');
  tulemus(Array.isArray(algus.andmed) && reaArv() === algus.andmed.length, 'GET annab sama palju arvustusi, kui tabelis on',
    'GET peab lugema andmebaasist: SELECT * FROM arvustused');

  console.log('POST /api/arvustused');
  const uus = await paring('POST', URL, { toit: 'Kontrolli supp', hinne: 4, kommentaar: 'Lisas kontrolli.mjs' });
  const id = uus.andmed?.id;
  tulemus(uus.staatus === 201 && Number.isInteger(id), 'vastab 201 ja uuel arvustusel on id',
    'id tuleb run() tulemusest: tulemus.lastInsertRowid');
  tulemus(Number.isInteger(id) && rida(id)?.toit === 'Kontrolli supp', 'uus arvustus on andmebaasi failis',
    'POST peab tegema INSERT INTO arvustused (toit, hinne, kommentaar) VALUES (?, ?, ?)');
  const vale = await paring('POST', URL, { toit: 'Supp', hinne: 9, kommentaar: 'Hea' });
  tulemus(vale.staatus === 400, 'hinne 9 annab 400', 'kontroll peab jääma enne INSERT-i');

  console.log('DELETE /api/arvustused/:id');
  if (Number.isInteger(id)) {
    const kustuta = await paring('DELETE', `${URL}/${id}`);
    tulemus(kustuta.staatus === 200, 'kustutamine vastab 200', 'kas DELETE-marsruut leiab arvustuse SELECT ... WHERE id = ? abil?');
    tulemus(rida(id) === undefined, 'arvustus on failist kadunud', 'DELETE FROM arvustused WHERE id = ?');
    const uuesti = await paring('DELETE', `${URL}/${id}`);
    tulemus(uuesti.staatus === 404, 'sama arvustuse teist korda kustutamine annab 404',
      'kui SELECT ... WHERE id = ? ei leia midagi, vasta 404');
  } else {
    tulemus(false, 'kustutamist ei saanud proovida, sest POST ei andnud id-d');
  }
} catch {
  console.log('\nServeriga ei saanud ühendust. Kas server töötab? Esimeses terminalis: cd server, node index.js');
}

console.log(`\nKokku ${punkte}/${kokku}.` + (punkte === kokku ? ' Kõik töötab!' : ''));
'''


# ---------------------------------------------------------------- joonis

def flow_drawing():
    d = Drawing(WIDTH, 100)
    w, h, y = 120, 50, 30
    xs = [4, (WIDTH - w) / 2, WIDTH - w - 4]
    box(d, xs[0], y, w, h, 'Brauser', 'React, port 5173')
    box(d, xs[1], y, w, h, 'Server', 'Express, port 3000')
    box(d, xs[2], y, w, h, 'sookla.db', 'fail kettal')
    for a, b, ask, answer in [(0, 1, 'HTTP', 'JSON'), (1, 2, 'SQL', 'read')]:
        arrow(d, xs[a] + w + 4, y + 34, xs[b] - 4, y + 34)
        arrow(d, xs[b] - 4, y + 14, xs[a] + w + 4, y + 14, GREEN)
        text(d, (xs[a] + w + xs[b]) / 2, y + 40, ask, 8)
        text(d, (xs[a] + w + xs[b]) / 2, y + 2, answer, 8, GREEN)
    text(d, WIDTH / 2, 90, 'brauser ei räägi andmebaasiga kunagi otse', 8.5, MUTED)
    text(d, WIDTH / 2, 12, 'server ja andmebaas töötavad samas programmis: SQLite on lihtsalt fail', 8.5, MUTED)
    return d


# ---------------------------------------------------------------- konspekt

konspekt = [
    p('Söökla server saab andmebaasi', title),
    subtitle('12. tund', 'konspekt'),
    note('Eelmises tunnis rääkisime, mis on andmebaas ja kuidas SQL-is küsida. Täna paneme söökla serveri päriselt '
         'SQLite’i andmebaasi kasutama. Tunni esimesed 30 minutit lõpetame eelmise korra esitlusi, ülejäänud aja kirjutame '
         'koodi. Konspekt selgitab kõik ka nendele, kes tunnis ei olnud. „Proovi ise“ vastused on lõpus.<br/><br/>'
         '<b>Pärast seda tundi oskad:</b><br/>'
         '• ühendada Node’i serveri SQLite’i andmebaasiga ja luua seal tabeli;<br/>'
         '• lugeda, lisada ja kustutada andmeid serverist SQL-i abil;<br/>'
         '• selgitada, mis on SQL-i süstimine ja miks kasutaja andmed käivad ?-märgi kohale.'),

    p('Probleem, mille täna lahendame', h2),
    p('Eelmise tunni alguses tegime katse: lisasime arvustuse, taaskäivitasime serveri ja arvustus oli kadunud. Põhjus oli '
      'rida ' + c('let arvustused = [ … ]') + '. Massiiv elab mälus ja mälu tühjeneb, kui programm lõpetab.'),
    p('Täna see massiiv kaob koodist. Arvustused hakkavad elama failis ' + c('sookla.db') + ', mis jääb kettale alles ka '
      'siis, kui server on kinni. Lehe kood, ' + c('App.tsx') + ', ei muutu üldse. React küsib ikka ' + c('/api/arvustused')
      + ' ja saab samasuguse JSON-i. Muutub ainult see, kust server vastuse võtab.'),
    figure(flow_drawing(), 'Brauser räägib serveriga HTTP-s, server räägib andmebaasiga SQL-is.'),

    p('SQLite on Node’i sees juba olemas', h2),
    p('Eelmises tunnis ütlesime, et SQLite on üks fail ja andmebaas töötab sinu programmi sees. Node’i uuemates versioonides '
      'on SQLite kaasas, moodul kannab nime ' + c('node:sqlite') + '. Midagi paigaldama ei pea, ainult Node peab olema '
      'piisavalt uus: vähemalt 22.13. Oma versiooni näed käsuga ' + c('node -v') + '.'),
    p('Serveri käivitamisel kirjutab Node terminali hoiatuse ' + c('ExperimentalWarning: SQLite is an experimental feature')
      + '. See tähendab, et Node’i arendajad võivad mooduli käske veel muuta. Meie koodile see hoiatus ei loe, server '
      'töötab.'),
    p('Ühendus andmebaasiga on kaks rida:'),
    code('''
const { DatabaseSync } = require('node:sqlite');
const db = new DatabaseSync('sookla.db');
'''),
    p('Esimene rida võtab moodulist ' + c('DatabaseSync') + '-i. Teine avab faili ' + c('sookla.db') + ', ja kui faili veel '
      'pole, teeb selle. Fail tekib kausta, kus server käivitati, meil seega kausta ' + c('server') + '. Muutuja ' + c('db')
      + ' on nüüd meie ühendus andmebaasiga ja kõik päringud käivad selle kaudu.'),

    p('Tabel tehakse koodis', h2),
    p('Tühjas andmebaasis pole ühtegi tabelit. Selle loob käsk ' + c('CREATE TABLE') + ':'),
    code('''
db.exec(`
  CREATE TABLE IF NOT EXISTS arvustused (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    toit TEXT NOT NULL,
    hinne INTEGER NOT NULL,
    kommentaar TEXT NOT NULL
  )
`);
'''),
    explain([
        ['CREATE TABLE IF NOT EXISTS\n  arvustused', 'Loo tabel nimega arvustused, kui seda veel pole.'],
        ['id INTEGER PRIMARY KEY', 'id on täisarv ja primaarvõti: kahel real ei saa olla sama id.'],
        ['AUTOINCREMENT', 'Uue rea id annab andmebaas ise. Kustutatud rea numbrit uuesti ei kasutata.'],
        ['toit TEXT NOT NULL', 'toit on tekst ja see peab olemas olema.'],
        ['hinne INTEGER NOT NULL', 'hinne on täisarv.'],
        ['db.exec(`...`)', 'Käivitab SQL-i, millelt vastust ei oodata.'],
    ]),
    Spacer(1, 6),
    p('Miks ' + c('IF NOT EXISTS') + '? See kood jookseb iga kord, kui server käivitub. Esimesel korral tabel tehakse. '
      'Teisel korral on tabel juba olemas ja ilma nende kolme sõnata annaks andmebaas vea „table arvustused already exists“ '
      'ning server ei käivituks.'),
    p('Pikk SQL on tagurpidi ülakomade vahel, sest nendega saab teksti kirjutada mitmele reale.'),

    p('Kolm algset arvustust', h2),
    p('Et leht esimesel käivitamisel tühi poleks, lisame kolm algset arvustust. Aga ainult siis, kui tabel on tühi, muidu '
      'lisanduks neid iga taaskäivitusega kolm juurde:'),
    code(DB_12[DB_12.index('const { kokku }'):].strip('\n')),
    p(c('COUNT(*)') + ' loeb read kokku ja ' + c('AS kokku') + ' annab tulemusele nime. ' + c('.get()') + ' annab ühe rea '
      'objektina, näiteks ' + c('{ kokku: 0 }') + ', ja loogeliste sulgudega võtame sealt välja ' + c('kokku') + '-väärtuse.'),

    p('prepare, all, get ja run', h2),
    p('Peaaegu iga päring käib kahes osas. ' + c('db.prepare(sql)') + ' valmistab SQL-i ette. Siis ütled, mida tulemusega '
      'teha:'),
    KeepTogether([table(['Käsk', 'Millal', 'Mis tuleb tagasi'], [
        [c('.all()'), 'SELECT, mis võib anda mitu rida', 'massiiv objektidest, tühi massiiv, kui midagi ei leitud'],
        [c('.get()'), 'SELECT, mis annab ühe rea', 'üks objekt või ' + c('undefined') + ', kui rida pole'],
        [c('.run()'), 'INSERT, UPDATE, DELETE', 'objekt ' + c('{ changes, lastInsertRowid }')],
        [c('db.exec()'), 'CREATE TABLE ja muu, millelt vastust pole vaja', 'mitte midagi'],
    ], [WIDTH * 0.16, WIDTH * 0.38, WIDTH * 0.46])]),
    Spacer(1, 6),
    p(c('changes') + ' ütleb, mitu rida muutus või kustus. ' + c('lastInsertRowid') + ' on viimati lisatud rea id.'),
    proovi('1', 'Tabelis on read id-dega 1, 2 ja 3. Mis tuleb tagasi: <b>a)</b> '
                + c("db.prepare('SELECT * FROM arvustused WHERE id = ?').get(7)") + '; <b>b)</b> '
                + c("db.prepare('SELECT * FROM arvustused WHERE hinne > 9').all()") + '?'),

    p('GET loeb andmebaasist', h2),
    code(GET_12.strip('\n')),
    p(c('ORDER BY id DESC') + ' paneb suurema id ette, nii et uuemad arvustused on eespool. Nii näeb leht välja samamoodi '
      'nagu enne: uus arvustus ilmus ka siis nimekirja algusesse.'),

    p('POST lisab andmebaasi', h2),
    p('Kontroll jääb täpselt samaks nagu 9. tunnis. Muutub ainult lõpp, kus uus arvustus salvestatakse:'),
    code(NEW_12.strip('\n')),
    explain([
        ["VALUES (?, ?, ?)", 'Kolm kohta, kuhu väärtused tulevad. Väärtused ise ei ole SQL-i tekstis.'],
        ['.run(toit.trim(), hinne,\n  kommentaar.trim())', 'Annab väärtused samas järjekorras: esimene ? saab toidu jne.'],
        ['tulemus.lastInsertRowid', 'Uue rea id, mille andmebaas andis. jargmineId-d pole enam vaja.'],
        ['res.status(201).json(uus);', 'Vastus Reactile on sama mis enne.'],
    ]),

    CondPageBreak(260),
    p('DELETE kustutab andmebaasist', h2),
    code(DELETE_12.strip('\n')),
    p('Kõigepealt otsime rea ' + c('.get()') + '-iga. Kui tulemus on ' + c('undefined') + ', vastame 404. Muidu kustutame '
      'ja saadame kustutatud arvustuse tagasi nagu varemgi. Pane tähele, et ' + c('.find()') + ' ja ' + c('.filter()')
      + ' on kadunud: otsimise ja kustutamise teeb nüüd andmebaas.'),
    proovi('2', 'Viimase arvustuse id oli 7. Kustutad selle ja lisad uue. Mis id saab uus arvustus? Miks?'),

    p('Miks ?-märgid: SQL-i süstimine', h2),
    p('Eelmises tunnis lubasin näidata, kuidas SQL-i süstimine käib. Esimene mõte oleks panna id lihtsalt SQL-i sisse, '
      'sest tagurpidi ülakomadega on see ju mugav:'),
    code("db.prepare(`DELETE FROM arvustused WHERE id = ${req.params.id}`).run();"),
    p('Tavaline päring ' + c('DELETE /api/arvustused/2') + ' töötab ilusti. Aga ' + c('req.params.id') + ' on see, mis on '
      'aadressis, ja aadressi kirjutab kasutaja. Mis siis, kui keegi saadab päringu aadressile '
      + c('/api/arvustused/0 OR 1=1') + '? SQL-i tekstiks saab:'),
    code('DELETE FROM arvustused WHERE id = 0 OR 1=1'),
    p('Tingimus ' + c('1=1') + ' on alati tõene, nii et ' + c('WHERE') + ' sobib igale reale. Üks päring kustutab kõik '
      'arvustused. Proovisin seda: tabel oli pärast seda tühi. Andmebaas ei saa aru, et ' + c('OR 1=1') + ' tuli '
      'kasutajalt, sest see oli tavaline osa SQL-i tekstist.'),
    p('?-märgiga koodis on teisiti:'),
    code("db.prepare('DELETE FROM arvustused WHERE id = ?').run(id);"),
    p('SQL-i tekst on alati sama ja väärtus antakse eraldi. Andmebaas teab, et see, mis tuleb ?-märgi kohale, on '
      '<b>väärtus, mitte käsk</b>. Meie koodis teeb ' + c('Number("0 OR 1=1")') + ' sellest ' + c('NaN') + '-i, sellist '
      'id-d pole ja server vastab 404. Isegi ilma ' + c('Number()') + '-ita otsiks andmebaas rida, mille id on tekst '
      '„0 OR 1=1“, ega leiaks midagi.'),
    note('<b>Reegel:</b> kasutaja andmed (aadress, vorm, päringu keha) ei lähe kunagi SQL-i teksti sisse. Need lähevad alati '
         '?-märgi kohale. Kui näed koodis ' + c('prepare(`... ${') + ', on see viga.'),
    proovi('3', 'Halvas koodis on rida ' + c("db.prepare(`SELECT * FROM arvustused WHERE toit = '${toit}'`).all()") + '. '
                'Kasutaja saadab toiduks ' + c("x' OR '1'='1") + '. Kirjuta SQL, mis tekib. Mida kasutaja tagasi saab?'),

    p('Andmebaasi fail ja Git', h2),
    p('Fail ' + c('sookla.db') + ' sisaldab andmeid, mitte koodi. Kui see Giti satub, saavad kõik, kes su koodi alla '
      'laadivad, ka sinu andmed. Päris rakenduses oleksid seal kasutajate nimed ja e-posti aadressid. Seepärast lisame faili '
      + c('.gitignore') + ' rea ' + c('*.db') + ' ja Git jätab kõik andmebaasifailid vahele. Kui kood uues arvutis '
      'käivitatakse, teeb server endale tühja andmebaasi ja lisab sinna kolm algset arvustust.'),

    CondPageBreak(200),
    p('Mida tunnis teeme', h2),
    *numbered([
        '<b>Esitlused (30 min).</b> Meeskonnad, kes eelmisel korral ei jõudnud, esitavad oma andmebaasi.',
        '<b>Kood (60 min).</b> Teeme tunnijuhendi järgi söökla serveri ümber SQLite’i peale. Lõpus kontrollib '
        + c('kontrolli.mjs') + ', kas kõik töötab.',
        '<b>Kodutöö.</b> Kodutöö tuleb saata hiljemalt <b>07.12 kell 23.59</b>.',
    ]),

    CondPageBreak(300),
    p('Sõnastik', h2),
    table(['Sõna', 'Tähendus'], [
        [c('node:sqlite'), 'Node’i sisseehitatud SQLite’i moodul, vajab Node 22.13 või uuemat'],
        [c('DatabaseSync'), 'avab andmebaasi faili, näiteks ' + c("new DatabaseSync('sookla.db')")],
        [c('CREATE TABLE IF NOT EXISTS'), 'loob tabeli, kui seda veel pole'],
        [c('AUTOINCREMENT'), 'andmebaas annab uuele reale ise järgmise id'],
        [c('prepare'), 'valmistab SQL-i ette. Tulemuse saab ' + c('.all()') + ', ' + c('.get()') + ' või ' + c('.run()')
         + ' abil'],
        [c('lastInsertRowid'), 'viimati lisatud rea id'],
        [c('changes'), 'mitu rida muutus või kustus'],
        ['<b>?-märk</b>', 'koht SQL-is, kuhu väärtus antakse eraldi. Kaitseb SQL-i süstimise eest'],
        ['<b>SQL-i süstimine</b>', 'kasutaja tekst satub SQL-i sisse ja andmebaas täidab selle käsuna'],
    ], [WIDTH * 0.32, WIDTH * 0.68]),

    CondPageBreak(200),
    p('„Proovi ise“ vastused', h2),
    *numbered([
        '<b>a)</b> ' + c('undefined') + ', sest rida id-ga 7 pole. <b>b)</b> tühi massiiv ' + c('[]') + '.',
        '8. ' + c('AUTOINCREMENT') + ' ei kasuta kustutatud rea numbrit uuesti, nii et ükski uus arvustus ei saa kogemata '
        'vana arvustuse id-d.',
        c("SELECT * FROM arvustused WHERE toit = 'x' OR '1'='1'") + '. ' + c("'1'='1'") + ' on alati tõene, nii et '
        'kasutaja saab kõik arvustused, mitte ainult ühe toidu omad.',
    ]),
]


# ---------------------------------------------------------------- tunnijuhend

juhend = [
    p('Tunnijuhend: söökla server SQLite’i peale', title),
    subtitle('12. tund', 'tunnis'),
    p('Täna paned söökla serveri hoidma arvustusi andmebaasis. Lehe koodi ei muuda, ainult faili ' + c('server/index.js')
      + '.'),
    note('<b>Vaja läheb:</b> Node.js vähemalt 22.13, VS Code ja söökla projekt 9. tunnist või kursuse lehelt '
         + c('tunnitoo-sqlite.zip') + '.<br/><br/>'
         '<b>Kaks reeglit.</b> Iga kord, kui muudad faili ' + c('server/index.js') + ', pane server ' + c('Ctrl+C')
         + '-ga kinni ja käivita uuesti ' + c('node index.js') + '. Serveri vead on serveri terminalis.<br/><br/>'
         '<b>Miinimum:</b> sammud 0–3, arvustuste lugemine ja lisamine andmebaasis. Sammud 4–6 on kustutamine, kontroll ja '
         'Git.'),

    p('Samm 0: projekt ja Node’i versioon', h2),
    p('Kontrolli kõigepealt Node’i versiooni:'),
    code('node -v'),
    p('Vaja on vähemalt ' + c('v22.13.0') + '. Kui sinu versioon on vanem, ütle õpetajale.'),
    p('Ava söökla projekt. <b>Kui sul projekti pole</b> või see ei tööta, laadi kursuse lehelt ' + c('tunnitoo-sqlite.zip')
      + ', paki lahti, ava kaust ' + c('sookla') + ' ja tee terminalis ' + c('npm install') + ', siis ' + c('cd server')
      + ', ' + c('npm install') + ' ja ' + c('cd ..') + '. ZIP-is on ka fail ' + c('kontrolli.mjs') + '. Kui kasutad oma '
      'projekti, laadi ZIP ikkagi alla ja kopeeri see fail oma projekti peakausta.'),
    p('Käivita nagu ikka: esimeses terminalis ' + c('cd server') + ' ja ' + c('node index.js') + ', teises ' + c('npm run dev')
      + '.'),
    see('lehel on kolm arvustust ja lisamine ning kustutamine töötavad.'),

    p('Samm 1: ühenda andmebaas', h2),
    p('Ava ' + c('server/index.js') + '. Lisa kohe esimese rea ' + c("const express = require('express');") + ' järele:'),
    code("const { DatabaseSync } = require('node:sqlite');"),
    p('Siis lisa rea ' + c('app.use(express.json());') + ' järele:'),
    code(DB_12.strip('\n')),
    explain([
        ["new DatabaseSync('sookla.db')", 'Avab faili sookla.db. Kui faili pole, teeb selle.'],
        ['db.exec(`CREATE TABLE IF NOT\n  EXISTS arvustused (...)`)', 'Teeb tabeli, kui seda veel pole.'],
        ['SELECT COUNT(*) AS kokku', 'Loeb, mitu rida tabelis on.'],
        ['if (kokku === 0) {', 'Ainult tühja tabeli korral lisa kolm algset arvustust.'],
        ['lisa.run(...)', 'Täidab ettevalmistatud INSERT-i, väärtused lähevad ?-märkide kohale.'],
    ]),
    Spacer(1, 6),
    p('Massiivi ' + c('let arvustused') + ' veel ära ei kustuta, seda kasutavad praegu veel POST ja DELETE. Salvesta ja '
      'käivita server uuesti.'),
    see('terminalis on hoiatus ' + c('ExperimentalWarning') + ', see on korras. VS Code’i failipuus on kaustas '
        + c('server') + ' uus fail ' + c('sookla.db') + '. Seda ei saa VS Code’is lugeda, sest see pole tekstifail.'),
    stuck(c("No such built-in module: node:sqlite") + ' tähendab, et Node on liiga vana: kutsu õpetaja. Kui '
          + c('sookla.db') + ' tekkis projekti peakausta, käivitasid serveri valest kaustast: ' + c('cd server') + '.'),

    p('Samm 2: GET loeb andmebaasist', h2),
    p('Asenda kogu marsruut ' + c("app.get('/api/arvustused', ...)") + ' sellega:'),
    code(GET_12.strip('\n')),
    explain([
        ["db.prepare('SELECT * FROM\n  arvustused ORDER BY id DESC')", 'Valmistab ette päringu: kõik read, suurem id ees.'],
        ['.all()', 'Annab kõik read massiivina.'],
        ['res.json(arvustused);', 'Saadab massiivi Reactile nagu enne.'],
    ]),
    Spacer(1, 6),
    p('Käivita server uuesti ja ava ' + c('http://localhost:3000/api/arvustused') + '.'),
    see('kolm arvustust, aga nüüd tulevad need andmebaasist ja Makaronid on eespool, sest selle id on suurim.'),
    p('<b>Ära muretse, kui lisamine käitub veel imelikult:</b> uus arvustus läheb praegu massiivi ja pärast ' + c('F5')
      + '-i kaob lehelt, sest GET loeb andmebaasi. Järgmine samm parandab selle.'),

    p('Samm 3: POST lisab andmebaasi', h2),
    p('POST-marsruudis jäta kontroll alles. Asenda kõik alates reast ' + c('const uus = {') + ' kuni marsruudi lõpuni '
      'sellega:'),
    code(NEW_12.strip('\n')),
    explain([
        ["INSERT INTO arvustused (toit,\n  hinne, kommentaar) VALUES (?, ?, ?)", 'Lisa rida. Kolm ?-märki on kohad '
                                                                                 'väärtustele.'],
        ['.run(toit.trim(), hinne,\n  kommentaar.trim())', 'Väärtused samas järjekorras nagu veerud.'],
        ['tulemus.lastInsertRowid', 'Id, mille andmebaas uuele reale andis.'],
    ]),
    Spacer(1, 6),
    p('<b>Mis sinu arvates juhtub</b>, kui lisad nüüd arvustuse ja siis taaskäivitad serveri? Proovi: lisa arvustus, pane '
      'server kinni, käivita uuesti ja vajuta lehel ' + c('F5') + '.'),
    see('<b>arvustus on alles!</b> See on tänase tunni põhiline tulemus.'),
    stuck('kui server vastab 500 ja terminalis on ' + c('NOT NULL constraint failed') + ', jõudis INSERT-ini tühi väärtus: '
          'kontrolli, kas kontroll ja ' + c('return;') + ' on alles.'),

    p('Samm 4: DELETE kustutab andmebaasist', h2),
    p('Asenda kogu marsruut ' + c("app.delete('/api/arvustused/:id', ...)") + ' sellega:'),
    code(DELETE_12.strip('\n')),
    explain([
        ["db.prepare('SELECT * FROM\n  arvustused WHERE id = ?').get(id)", 'Otsi üks rida. Kui seda pole, tuleb '
                                                                           'undefined.'],
        ['if (!leitud) {', 'Ei leidnud: 404 nagu enne.'],
        ["db.prepare('DELETE FROM\n  arvustused WHERE id = ?').run(id);", 'Kustuta rida. WHERE on kohustuslik, muidu '
                                                                          'kaoks kõik!'],
    ]),
    Spacer(1, 6),
    see('kustutatud arvustus jääb kadunuks ka pärast serveri taaskäivitust.'),

    p('Samm 5: korista ja kontrolli', h2),
    p('Nüüd ei kasuta massiivi ' + c('arvustused') + ' ega muutujat ' + c('jargmineId') + ' enam keegi. Kustuta need read '
      'failist ära. Käivita server uuesti ja ava kolmas terminal (nupp <b>+</b>). Projekti peakaustas:'),
    code('node kontrolli.mjs', 'kolmas terminal'),
    see('12 rida „korras“ ja lõpus „Kõik töötab!“. Kontroll lisab ühe testarvustuse ja kustutab selle, sinu arvustusi see '
        'ei puutu.'),
    stuck('iga „VIGA“ juures on vihje. „Serveriga ei saanud ühendust“ tähendab, et server ei tööta.'),

    p('Samm 6: .gitignore ja Git', h2),
    p('Ava projekti peakaustas fail ' + c('.gitignore') + ' ja lisa lõppu rida:'),
    code('*.db'),
    p('Andmebaasi fail on andmed, mitte kood, ja Giti see ei lähe. Siis terminalis, kus ükski server ei tööta:'),
    code('''
git add .
git commit -m "Arvustused SQLite'i andmebaasis"
'''),
    p('Kui Git ütleb ' + c('not a git repository') + ', tee enne seda üks kord ' + c('git init') + '.'),

    CondPageBreak(320),
    p('Täielik fail', h2),
    p('Kui midagi ei tööta, võrdle oma faili sellega.'),
    *code_file(SERVER_12, 'server/index.js'),

    CondPageBreak(120),
    p('Kui jõuad varem valmis', h2),
    p('Valikulised väljakutsed. Koodi pole, ainult vihjed.'),
    *bullets(
        '<b>Üks arvustus.</b> ' + c('GET /api/arvustused/2') + ' annab ühe arvustuse või 404. Vihje: sama ' + c('.get(id)')
        + ' nagu DELETE-is.',
        '<b>Muutmine.</b> ' + c("app.put('/api/arvustused/:id', ...)") + ' muudab hinnet ja kommentaari. Vihje: '
        + c('UPDATE arvustused SET hinne = ?, kommentaar = ? WHERE id = ?') + ' ja ' + c('.run()') + '. Kui '
        + c('changes') + ' on 0, vasta 404.',
        '<b>Ühe toidu arvustused.</b> ' + c('GET /api/arvustused?toit=Hernesupp') + '. Vihje: ' + c('req.query.toit')
        + ' ja ' + c('WHERE toit = ?') + '. Mitte ' + c('${...}') + '!',
    ),
]


# ---------------------------------------------------------------- kodutöö

METOODID = [('Server käivitub ja peab tegema tabeli, kui seda pole', 'exec'),
            ('Lehele on vaja kõiki arvustusi', 'all'),
            ('On vaja leida üks arvustus id järgi', 'get'),
            ('On vaja lisada uus arvustus', 'run')]

kodutoo = [
    p('Kodutöö: söökla server ja SQLite', title),
    subtitle('12. tund', 'kodutöö'),
    row([p('Nimi', label_b), Field('nimi', 220), '', p('Kuupäev', label_b), Field('kuupaev', 110), ''],
        [51, 220, 18, 51, 110, WIDTH + 12 - 450], PALE),
    Spacer(1, 8),
    p('Ava see fail kursuse lehel nupuga „Vaata“, täida lahtrid, vajuta „Laadi täidetud PDF alla“ ja saada fail aadressile '
      '<b>mtsopo@taltech.ee</b> hiljemalt <b>07.12 kell 23.59</b>. Abiks on konspekt. 4. ülesande jaoks on vaja tunnis '
      'tehtud projekti.', intro),

    p('1. Mis käsk?', h2),
    p('Kirjuta, millist käsku kasutad: ' + c('exec') + ', ' + c('all') + ', ' + c('get') + ' või ' + c('run') + '.'),
]
for i, (line, _) in enumerate(METOODID):
    kodutoo.append(row([p(line, label), Field(f'kask_{i}', 70)], [WIDTH - 80, 70]))
kodutoo += [
    Spacer(1, 6),
    CondPageBreak(230),
    p('2. Loe tabelit', h2),
    p('Tabelis <b>arvustused</b> on need read. Ridu id-dega 6 ja 7 oli ka, aga need on kustutatud.'),
    table(['id', 'toit', 'hinne'], [['1', 'Kanakaste riisiga', '5'], ['2', 'Hernesupp', '3'], ['3', 'Makaronid hakklihaga', '4'],
                                    ['4', 'Seljanka', '2'], ['5', 'Pannkoogid', '3']],
          [WIDTH * 0.1, WIDTH * 0.5, WIDTH * 0.15]),
    Spacer(1, 6),
    row([p('Lisatakse uus arvustus. Mis on ' + c('lastInsertRowid') + '?', label), Field('tabel_id', 60)], [WIDTH - 70, 60]),
    row([p('Mis on ' + c('changes') + ' pärast ' + c('DELETE FROM arvustused WHERE hinne <= 3') + '?', label),
         Field('tabel_changes', 60)], [WIDTH - 70, 60]),
    row([p('Mis tuleb tagasi ' + c("db.prepare('SELECT * FROM arvustused WHERE id = ?').get(6)") + '?', label),
         Field('tabel_get', 90)], [WIDTH - 100, 90]),
    Spacer(1, 6),

    CondPageBreak(300),
    p('3. Leia turvaviga', h2),
    p('Keegi lisas serverisse marsruudi, mis kustutab kõik ühe toidu arvustused:'),
    code('''
app.delete('/api/toit/:nimi', (req, res) => {
  const nimi = req.params.nimi;
  const tulemus = db.prepare(`DELETE FROM arvustused WHERE toit = '${nimi}'`).run();
  res.json({ kustutati: tulemus.changes });
});
'''),
    p('Tabel on nagu 2. ülesande alguses.'),
    row([p('Tuleb päring ' + c('DELETE /api/toit/Hernesupp') + '. Mitu rida kustub?', label), Field('syst_tavaline', 60)],
        [WIDTH - 70, 60]),
    Spacer(1, 6),
    question('<b>a)</b> Ründaja saadab nimeks ' + c("x' OR 'a'='a") + '. Kirjuta SQL-i tekst, mis tekib.', 'syst_sql'),
    row([p('<b>b)</b> Mitu rida siis kustub?', label), Field('syst_mitu', 60)], [WIDTH - 70, 60]),
    Spacer(1, 6),
    question('<b>c)</b> Kirjuta parandatud rida ' + c('const tulemus = ...') + '.', 'syst_parandus', 32),

    CondPageBreak(230),
    p('4. Kirjuta marsruut: statistika', h2),
    p('Lisa oma projekti marsruut ' + c('GET /api/statistika') + ', mis vastab näiteks '
      + c('{ "kokku": 4, "keskmine": 4.25 }') + '. Kasuta SQL-i:'),
    code('SELECT COUNT(*) AS kokku, AVG(hinne) AS keskmine FROM arvustused'),
    p('Vihje: tulemuseks on üks rida. Käivita server uuesti ja ava brauseris ' + c('http://localhost:3000/api/statistika')
      + '.'),
    question('Kleebi siia oma marsruudi kood.', 'stat_kood', 96),
    question('Mida brauser näitas?', 'stat_vastus'),

    CondPageBreak(180),
    p('5. Mõtle', h2),
    question('<b>a)</b> Miks lisasime faili ' + c('.gitignore') + ' rea ' + c('*.db') + '?', 'mote_git', 40),
    question('<b>b)</b> Mis juhtuks, kui kirjutaksime ' + c('CREATE TABLE arvustused') + ' ilma sõnadeta '
             + c('IF NOT EXISTS') + '?', 'mote_create', 40),
    question('<b>c) Lisaülesanne.</b> Kirjuta marsruut ' + c("app.put('/api/arvustused/:id', ...)") + ', mis muudab '
             'arvustuse hinnet ja kommentaari ' + c('UPDATE') + '-iga. Kui sellist id-d pole, vasta 404. Vihje: '
             + c('changes') + '.', 'lisa', 110),
]


BUILDS = {
    'sqlite-konspekt': ('Söökla server saab andmebaasi', konspekt),
    'tunnijuhend-sqlite': ('Tunnijuhend: söökla server SQLite’i peale', juhend),
    'kodutoo-sqlite': ('Kodutöö: söökla server ja SQLite', kodutoo),
}

if __name__ == '__main__':
    for name in sys.argv[1:] or BUILDS:
        doc_title, story = BUILDS[name]
        build(f'public/files/{name}.pdf', doc_title, f'{SUBJECT} · {doc_title}', story, SUBJECT)
