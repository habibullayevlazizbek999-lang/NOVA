"""Curated static English -> Uzbek vocabulary bank.

All data is authored locally: no network calls, no APIs, no generated audio.
Each source line has the compact form::

    word;uzbek;pos;level;ipa;synonyms;antonyms[;custom_en::custom_uz]

A trailing ``~`` on the English word marks a noun used without an article in
the generated example (mass nouns, plural-only nouns, abstract nouns).
"""

CATEGORIES = [
    {"id": "people", "title": "People", "title_uz": "Odamlar", "description": "People, groups and social roles.", "description_uz": "Odamlar, guruhlar va ijtimoiy rollar.", "icon": "users"},
    {"id": "family", "title": "Family", "title_uz": "Oila", "description": "Relatives and family life.", "description_uz": "Qarindoshlar va oilaviy hayot.", "icon": "heart"},
    {"id": "home", "title": "Home and House", "title_uz": "Uy va xonadon", "description": "Rooms, furniture and household objects.", "description_uz": "Xonalar, mebel va uy buyumlari.", "icon": "home"},
    {"id": "food", "title": "Food and Drink", "title_uz": "Oziq-ovqat va ichimlik", "description": "Ingredients, meals and cooking.", "description_uz": "Masalliqlar, taomlar va pishirish.", "icon": "utensils"},
    {"id": "health", "title": "Health and Medicine", "title_uz": "Sog'liq va tibbiyot", "description": "Body, illness and medical care.", "description_uz": "Tana, kasallik va tibbiy yordam.", "icon": "heartbeat"},
    {"id": "travel", "title": "Travel", "title_uz": "Sayohat", "description": "Trips, bookings and sightseeing.", "description_uz": "Safar, bron qilish va sayohat.", "icon": "plane"},
    {"id": "transport", "title": "Transport", "title_uz": "Transport", "description": "Vehicles, roads and traffic.", "description_uz": "Transport vositalari, yo'llar va harakat.", "icon": "car"},
    {"id": "work", "title": "Work", "title_uz": "Ish", "description": "Jobs, workplace and daily tasks.", "description_uz": "Kasb, ish joyi va kundalik vazifalar.", "icon": "briefcase"},
    {"id": "education", "title": "Education", "title_uz": "Ta'lim", "description": "School, learning and assessment.", "description_uz": "Maktab, o'qish va baholash.", "icon": "book"},
    {"id": "technology", "title": "Technology", "title_uz": "Texnologiya", "description": "Computers, internet and digital life.", "description_uz": "Kompyuter, internet va raqamli hayot.", "icon": "laptop"},
    {"id": "nature", "title": "Nature and Weather", "title_uz": "Tabiat va ob-havo", "description": "Landscapes, seasons and weather.", "description_uz": "Manzaralar, fasllar va ob-havo.", "icon": "leaf"},
    {"id": "animals", "title": "Animals", "title_uz": "Hayvonlar", "description": "Wild and domestic animals.", "description_uz": "Yovvoyi va uy hayvonlari.", "icon": "paw"},
    {"id": "city", "title": "City and Places", "title_uz": "Shahar va joylar", "description": "Urban places and buildings.", "description_uz": "Shahar joylari va binolar.", "icon": "building"},
    {"id": "clothing", "title": "Clothing", "title_uz": "Kiyim-kechak", "description": "Clothes, fabrics and fashion.", "description_uz": "Kiyim, matolar va moda.", "icon": "shirt"},
    {"id": "money", "title": "Money and Finance", "title_uz": "Pul va moliya", "description": "Payments, banking and value.", "description_uz": "To'lovlar, banking va qiymat.", "icon": "coins"},
    {"id": "sports", "title": "Sports", "title_uz": "Sport", "description": "Games, training and competition.", "description_uz": "O'yinlar, mashg'ulot va musobaqa.", "icon": "trophy"},
    {"id": "media", "title": "Media", "title_uz": "Ommaviy axborot", "description": "News, publishing and broadcasting.", "description_uz": "Yangiliklar, nashriyot va eshittirish.", "icon": "newspaper"},
    {"id": "emotions", "title": "Emotions", "title_uz": "His-tuyg'ular", "description": "Feelings and moods.", "description_uz": "Hislar va kayfiyatlar.", "icon": "smile"},
    {"id": "personality", "title": "Personality", "title_uz": "Shaxs xususiyatlari", "description": "Character traits and behaviour.", "description_uz": "Xarakter xususiyatlari va xulq-atvor.", "icon": "user"},
    {"id": "academic", "title": "Academic Language", "title_uz": "Akademik til", "description": "Reasoning, research and argument.", "description_uz": "Fikrlash, tadqiqot va dalil.", "icon": "graduation"},
    {"id": "business", "title": "Business", "title_uz": "Biznes", "description": "Companies, markets and strategy.", "description_uz": "Kompaniyalar, bozorlar va strategiya.", "icon": "chart"},
    {"id": "law", "title": "Law and Justice", "title_uz": "Huquq va adolat", "description": "Courts, crime and legal rules.", "description_uz": "Sudlar, jinoyat va huquqiy qoidalar.", "icon": "scale"},
    {"id": "science", "title": "Science", "title_uz": "Fan", "description": "Scientific concepts and discoveries.", "description_uz": "Ilmiy tushunchalar va kashfiyotlar.", "icon": "flask"},
    {"id": "arts", "title": "Arts and Culture", "title_uz": "San'at va madaniyat", "description": "Music, literature and visual arts.", "description_uz": "Musiqa, adabiyot va tasviriy san'at.", "icon": "palette"},
    {"id": "advanced-phrases", "title": "Advanced Phrases", "title_uz": "Yuqori daraja iboralari", "description": "Linking and rhetorical expressions.", "description_uz": "Bog'lovchi va notiq iboralari.", "icon": "link"},
]

LEVELS = ("A1", "A2", "B1", "B2", "C1")
PARTS_OF_SPEECH = {
    "noun", "verb", "adjective", "adverb", "preposition", "conjunction",
    "pronoun", "phrase", "interjection", "determiner",
}

DEFAULT_TEMPLATES = {
    "noun": ("I read about {a}{w} in the book.", "Kitobda men {t} haqida o'qidim."),
    "verb": ("I want to {w}.", "Men {t}ni xohlayman."),
    "adjective": ("The idea is {w}.", "Bu fikr {t}."),
    "adverb": ("He answered {w}.", "U {t} javob berdi."),
    "preposition": ("The keys are {w} the desk.", "Kalitlar stol {t}."),
    "conjunction": ("I stayed home {w} it was late.", "Kech bo'lgani {t} uyda qoldim."),
    "pronoun": ("{w} is my friend.", "{t} mening do'stim."),
    "interjection": ("{w}! What a surprise.", "{t}! Bu kutilmagan hol."),
    "determiner": ("{w} people are waiting outside.", "{t} odamlar tashqarida kutishmoqda."),
    "phrase": ("We used the expression '{w}' today.", "Biz bugun '{t}' iborasini ishlatdik."),
}

TEMPLATES = {
    "emotions": {"adjective": ("She felt {w} after the news.", "Xabardan keyin u o'zini {t} his qildi.")},
    "personality": {"adjective": ("He is a {w} person.", "U {t} odam.")},
    "health": {"adjective": ("The patient looked {w}.", "Bemor {t} ko'rinardi.")},
    "technology": {
        "verb": ("I learned how to {w} a file.", "Men faylni {t}ni o'rgandim."),
    },
    "advanced-phrases": {
        "phrase": ("We used '{w}' in the discussion.", "Biz munozarada '{t}' ishlatdik."),
        "adverb": ("{w}, the answer was clear.", "{t}, javob aniq edi."),
    },
}

_DATA = {}


def _add(category_id, text):
    _DATA[category_id] = [line for line in text.strip().splitlines() if line.strip()]


_add("people", """
person;odam;noun;A1
man;erkak;noun;A1
woman;ayol;noun;A1
boy;o'g'il;noun;A1
girl;qiz;noun;A1
baby;chaqaloq;noun;A1
people~;odamlar;noun;A1
male;erkak;noun;A2
female;ayol;noun;A2
guy;yigit;noun;A2
lady;xonim;noun;A2
neighbor;qo'shni;noun;A2
guest;mehmon;noun;A1
host;mezbon;noun;A2
customer;mijoz;noun;A2
client; mijoz;noun;B1
worker;ishchi;noun;A2
crowd;olomon;noun;A2
group;guruh;noun;A1
team;jamoa;noun;A1
member;a'zo;noun;A2
population;aholi;noun;B1
community;jamoat;noun;B1
society;jamiyat;noun;B1
citizen;fuqaro;noun;B1
resident;yashovchi;noun;B1
adult;voyaga yetgan odam;noun;A2
teenager;o'smir;noun;A2
youth;yoshlar;noun;B1
elder;keksa odam;noun;B1
toddler;yosh bola;noun;B2
newborn;yangi tug'ilgan bola;noun;B2
ancestor;ajdod;noun;B2
descendant;avlod;noun;B2
relative;qarindosh;noun;A2
guardian;vasiy;noun;B2
orphan;yetim;noun;B2
widow;beva;noun;B2
widower;beva erkak;noun;B2
partner;hamkor;noun;B1
companion;hamroh;noun;B1
colleague;hamkasb;noun;B1
audience;tomoshabinlar;noun;B1
speaker;ma'ruzachi;noun;B1
listener;tinglovchi;noun;B1
reader;o'quvchi;noun;A2
writer;yozuvchi;noun;B1
owner;egasi;noun;B1
user;foydalanuvchi;noun;B1
winner;g'olib;noun;A2
loser;mag'lub;noun;A2
helper;yordamchi;noun;A2
visitor;tashrif buyuruvchi;noun;B1
stranger;notanish odam;noun;B1
pilot;uchuvchi;noun;A2
sailor;matros;noun;B1
farmer;dehqon;noun;A1
baker;novvoy;noun;A2
cook;oshpaz;noun;A2
doctor;shifokor;noun;A1
nurse;hamshira;noun;A2
dentist;tish shifokori;noun;B1
artist;rassom;noun;A2
singer;qo'shiqchi;noun;A2
actor;aktyor;noun;A2
athlete;sportchi;noun;B1
driver;haydovchi;noun;A2
mechanic;mexanik;noun;B1
engineer;muhandis;noun;B1
scientist;olim;noun;B1
professor;professor;noun;B1
lawyer;advokat;noun;B1
judge;sudya;noun;B1
politician;siyosatchi;noun;B1
leader;yetakchi;noun;B1
follower;ergashuvchi;noun;B1
employer;ish beruvchi;noun;B1
employee;xizmatchi;noun;B1
retiree;pensioner;noun;B2
villager;qishloq aholi;noun;B1
townsman;shahar aholi;noun;B2
foreigner;chet ellik;noun;B1
tourist;sayyoh;noun;A2
guide;yo'l boshlovchi;noun;B1
customer;mijoz;noun;A2
volunteer;ko'ngilli;noun;B1
hero;qahramon;noun;A2
idol;but;noun;B2
celebrity;mashhur shaxs;noun;B2
genius;dahi;noun;B2
fool;ahmoq;noun;B1
patient;bemor;noun;B1
victim;jabrlanuvchi;noun;B2
suspect;gumonlanuvchi;noun;B2
witness;guvoh;noun;B1
judge;sudya;noun;B1
referee;hakam;noun;B1
captain;sardor;noun;A2
officer;ofitser;noun;B1
soldier;askar;noun;A2
king;qirol;noun;A2
queen;qirolicha;noun;A2
president;prezident;noun;A2
minister;vazir;noun;B1
mayor;hokim;noun;B1
principal;direktor;noun;B1
director;direktor;noun;B1
assistant;yordamchi;noun;B1
secretary;kotiba;noun;B1
receptionist;rostis;noun;B2
seller;sotuvchi;noun;A2
buyer;xaridor;noun;A2
trader;savdogar;noun;B1
banker;bankir;noun;B1
accountant;buxgalter;noun;B1
architect;me'mor;noun;B1
journalist;jurnalist;noun;B1
painter;rassom;noun;A2
dancer;raqqos;noun;B1
musician;musiqachi;noun;A2
composer;bastakor;noun;B1
poet;shoir;noun;B1
novelist;roman yozuvchi;noun;B2
teacher;o'qituvchi;noun;A1
student;talaba;noun;A1
pupil;o'quvchi;noun;A2
graduate;bitiruvchi;noun;B1
trainee;staжyor;noun;B2
intern;amaliyotchi;noun;B2
apprentice;shogird;noun;B2
""")

_add("family", """
family;oila;noun;A1
parent;ota-ona;noun;A1
father;ota;noun;A1
mother;ona;noun;A1
son;o'g'il;noun;A1
daughter;qiz;noun;A1
sibling;aka-uka;noun;B1
brother;aka;noun;A1
sister;singil;noun;A1
grandfather;bobo;noun;A1
grandmother;buvi;noun;A1
grandparent;bobo-buvi;noun;A2
grandson;nevara;noun;A2
granddaughter;nevara qiz;noun;A2
uncle;amaki;noun;A1
aunt;opaxola;noun;A1
cousin;amakivachcha;noun;A2
nephew;jivarga;noun;B1
niece;jivarga qiz;noun;B1
husband;er;noun;A2
wife;xotin;noun;A2
spouse;turmush o'rtoq;noun;B1
marriage;nikoh;noun;B1
wedding;to'y;noun;A2
divorce;ajralish;noun;B2
engagement;unashish;noun;B2
fianc;unashgan yigit;noun;C1
bride;kelin;noun;B1
groom;kuyov;noun;B1
child;bola;noun;A1
children;bolalar;noun;A1
baby;chaqaloq;noun;A1
twin;egizak;noun;B1
triplet;uch egizak;noun;B2
adult;voyaga yetgan;noun;A2
teenager;o'smir;noun;A2
stepfather;o'gay ota;noun;B1
stepmother;o'gay ona;noun;B1
stepson;o'gay o'g'il;noun;B2
stepdaughter;o'gay qiz;noun;B2
stepsister;o'gay singil;noun;B2
stepbrother;o'gay aka;noun;B2
half-brother;bir ota yoki onali aka;noun;B2
godfather;cho'qintirgan ota;noun;C1
godmother;cho'qintirgan ona;noun;C1
in-law;qayn qarindosh;noun;B2
father-in-law;qaynota;noun;B2
mother-in-law;qaynona;noun;B2
brother-in-law;qayn aka;noun;B2
sister-in-law;kelin opa;noun;B2
relative;qarindosh;noun;A2
relation;qarindoshlik;noun;B1
ancestor;ajdod;noun;B2
descendant;avlod;noun;B2
forefather;ajdod;noun;C1
 offspring;farzand;noun;B2
offspring;farzand;noun;B2
kid;bola;noun;A1
lad;yigit;noun;A2
lass;qiz;noun;A2
newborn;yangi tug'ilgan bola;noun;B2
toddler;yosh bola;noun;B2
adolescent;o'smir;noun;B2
youth;yoshlik;noun;B1
elder;keksa;noun;B1
senior;keksa odam;noun;B1
guardian;vasiy;noun;B2
ward;vasiylikdagi bola;noun;C1
orphan;yetim;noun;B2
widow;beva;noun;B2
widower;beva erkak;noun;B2
family~;oila;noun;A1
household;xonadon;noun;B1
home;uy;noun;A1
childhood;bolalik;noun;B1
upbringing;tarbiya;noun;B2
parenting;ota-ona bo'lish;noun;B2
parenthood;ota-onalik;noun;B2
kinship;garindoshlik;noun;C1
genealogy;nasabnoma;noun;C1
heritage;meros;noun;B2
tradition;an'ana;noun;B1
custom;odat;noun;B1
generation;avlod;noun;B1
ancestor;ajdod;noun;B2
posterity;kelajak avlod;noun;C1
progeny;nasl;noun;C1
lineage;nasl-nasab;noun;C1
clan;urug';noun;B2
tribe;qabila;noun;B2
nation;millat;noun;B1
race;irq;noun;B2
ethnicity;etnik guruh;noun;C1
""")
_add("home", """
house;uy;noun;A1
apartment;kvartira;noun;A1
flat;kvartira;noun;A2
room;xona;noun;A1
kitchen;oshxona;noun;A1
bedroom;yotoqxona;noun;A1
bathroom;hammom;noun;A1
lounge;mehmonxona;noun;A2
toilet;hojatxona;noun;A1
hallway;koridor;noun;A2
corridor;koridor;noun;A2
stairs~;zina;noun;A1
staircase;zina;noun;A2
floor;pol;noun;A1
ceiling;ship;noun;A2
roof;tom;noun;A1
wall;devor;noun;A1
door;eshik;noun;A1
window;deraza;noun;A1
gate;darvoza;noun;A2
fence;to'siq;noun;A2
balcony;balkon;noun;A2
basement;yerto'la;noun;B1
attic;chordon;noun;B1
garage;garaj;noun;A2
garden;bog';noun;A1
yard;hovli;noun;A2
courtyard;hovli;noun;B1
porch;ayvon;noun;B1
entrance;kirish;noun;A2
exit;chiqish;noun;A2
key;kalit;noun;A1
lock;quluf;noun;A2
doorbell;eshik qo'ng'irogi;noun;B1
mailbox;pochta qutisi;noun;B1
intercom;domofon;noun;B2
furniture~;mebel;noun;A2
table;stol;noun;A1
desk;stol;noun;A1
chair;stul;noun;A1
armchair;kreslo;noun;B1
sofa;divan;noun;A1
couch;divan;noun;A2
bed;karavot;noun;A1
mattress;matras;noun;B1
pillow;yostiq;noun;A1
blanket;ko'rpa;noun;A2
sheet;choyshab;noun;A2
quilt;ko'rpa;noun;B1
wardrobe;garderob;noun;B1
closet;garderob;noun;B1
cupboard;shkaf;noun;A2
cabinet;shkaf;noun;B1
shelf;polka;noun;A2
shelves;polkalar;noun;A2
drawer;tortma;noun;B1
mirror;ko'zgu;noun;A2
lamp;lampa;noun;A1
chandelier;lyustra;noun;B2
clock;soat;noun;A1
carpet;gilam;noun;A2
rug;gilam;noun;A2
curtain;parda;noun;A2
blind;jalyuzi;noun;B2
mat;gilamcha;noun;A2
towel;sochiq;noun;A1
bathrobe;xalat;noun;B2
soap;sovun;noun;A1
toothbrush;tish cho'tkasi;noun;A2
toothpaste;tish pastasi;noun;A2
shampoo;shampun;noun;A2
comb;taroq;noun;A2
brush;cho'tka;noun;A2
razor;ustara;noun;B1
tissue;salvetka;noun;B1
napkin;salvetka;noun;A2
basket;savat;noun;A2
bin;axlat qutisi;noun;A2
bucket;chelak;noun;A2
broom;supurgi;noun;A2
mop;shvabr;noun;B1
vacuum;changyutgich;noun;B1
washer;yuvgi;noun;B1
refrigerator;muzlatgich;noun;A2
fridge;muzlatgich;noun;A1
freezer;muzlatgich;noun;B1
stove;plita;noun;A2
oven;pech;noun;A2
microwave;mikroto'lqinli pech;noun;B1
sink;rakovina;noun;A2
faucet;kran;noun;B1
tap;kran;noun;A2
pot;qozon;noun;A2
pan;skovoroda;noun;A2
kettle;choynak;noun;A2
teapot;choynak;noun;B1
cup;piyola;noun;A1
mug;krujka;noun;A2
glass;stakan;noun;A1
plate;tovoq;noun;A1
dish;idish;noun;A2
bowl;piyola;noun;A1
spoon;qoshiq;noun;A1
fork;vilka;noun;A1
knife;pichog';noun;A1
bottle;shisha;noun;A1
jar;banka;noun;A2
container;idish;noun;B1
box;quti;noun;A1
bag;xalta;noun;A1
lantern;fonar;noun;B1
candle;sham;noun;A2
match;gugurt;noun;A2
lighter;zajigalka;noun;B1
vase;vaza;noun;B1
poster;plakat;noun;A2
calendar;taqvim;noun;A2
telephone;telefon;noun;A1
remote;pult;noun;A2
socket;rozetka;noun;B1
switch;vklyuchatel;noun;B1
wire;sim;noun;A2
heater;isitgich;noun;B1
fan;ventilyator;noun;A2
conditioner;konditsioner;noun;B1
thermostat;termostat;noun;B2
alarm;signal;noun;B1
ladder;narvon;noun;A2
tool;asbob;noun;A2
hammer;bolg'a;noun;A2
screw;vint;noun;A2
screwdriver;otvyortka;noun;B1
nail;mix;noun;A2
rope;arqon;noun;A2
string;ip;noun;A2
tape;skotch;noun;B1
glue;yelim;noun;A2
scissors~;qaychi;noun;A2
needle;igna;noun;A2
thread;ip;noun;A2
cloth;mato;noun;A2
dwelling;turar joy;noun;B2
residence;yashash joyi;noun;B2
shelter;boshpana;noun;B1
rent;ijara;noun;A2
landlord;uy egasi;noun;B1
tenant;ijarachi;noun;B1
lease;ijara shartnomasi;noun;B2
mortgage;ipoteka;noun;B2
property;mulk;noun;B1
pantry;omborxona;noun;B2
storage;saqlash joyi;noun;B1
laundry;kir yuvish;noun;B1
ironing;dazmollash;noun;B2
iron;dazmol;noun;A2
dryer;quritgich;noun;B2
cleaning;tozalash;noun;A2
dust;chang;noun;A2
dirt;ifloslik;noun;A2
rubbish;axlat;noun;A2
garbage;axlat;noun;A2
trash;axlat;noun;A2
litter;axlat;noun;B1
mess;tartibsizlik;noun;B1
renovation;ta'mirlash;noun;B2
repair;ta'mirlash;noun;A2
maintenance;texnik xizmat;noun;B2
construction;qurilish;noun;B1
foundation;poydevor;noun;B1
beam;to'sin;noun;B2
brick;g'isht;noun;B1
cement;sement;noun;B1
concrete;beton;noun;B1
paint;bo'yoq;noun;A2
wallpaper;devor qog'ozi;noun;B2
tile;plitka;noun;B1
insulation;izolyatsiya;noun;B2
plumbing;santexnika;noun;B2
drain;drenaj;noun;B2
pipe;truba;noun;B1
chimney;baca;noun;B2
ventilation;ventilatsiya;noun;B2
rust;zang;noun;B2
leak;oqish;noun;B2
crack;yoriq;noun;B1
hole;teshik;noun;A2
corner;burchak;noun;A2
edge;qirra;noun;B1
surface;yuz;noun;B1
bottom;tag;noun;A2
top;ust;noun;A2
side;yon;noun;A2
middle;o'rta;noun;A2
inside;ich;noun;A2
outside;tashqari;noun;A2
upstairs;yuqori qavat;noun;A2
downstairs;pastki qavat;noun;A2
""")

_add("food", """
apple;olma;noun;A1
banana;banan;noun;A1
orange;apelsin;noun;A1
potato;kartoshka;noun;A1
tomato;pomidor;noun;A1
cucumber;bodring;noun;A2
carrot;sabzi;noun;A1
onion;piyoz;noun;A1
garlic;sarimsoq;noun;A2
pepper;qalampir;noun;A2
egg;tuxum;noun;A1
meat;go'sht;noun;A1
beef;mol go'shti;noun;A2
chicken;tovuq go'shti;noun;A2
pasta;makaron;noun;A2
noodles~;lag'mon;noun;A2
butter;sariyog';noun;A1
oil;yog';noun;A1
sugar;shakar;noun;A1
salt;tuz;noun;A1
tea;choy;noun;A1
coffee;qahva;noun;A1
juice;sharbat;noun;A1
water~;suv;noun;A1
yogurt;qatiq;noun;A1
honey;asal;noun;A2
jam;murabbo;noun;A2
chocolate;shokolad;noun;A1
cake;tort;noun;A1
cookie;pryanik;noun;A2
pancake;blinchik;noun;A2
porridge;bo'tqa;noun;B1
cereal~;donli mahsulot;noun;B1
flour;un;noun;A2
dough;xamir;noun;B1
yeast;achitqi;noun;B2
bicarbonate;soda;noun;B2
vanilla;vanil;noun;B2
cinnamon;darchin;noun;B2
ginger;zanjabil;noun;B2
lemon;limon;noun;A1
lime;laym;noun;B1
grape;uzum;noun;A1
peach;shaftoli;noun;A1
pear;nok;noun;A1
plum;olxo'ri;noun;A2
cherry;gilos;noun;A2
strawberry;qulupnay;noun;A2
raspberry;malina;noun;B1
blueberry;ko'k meva;noun;B1
watermelon;tarvuz;noun;A2
melon;qovun;noun;A2
pineapple;ananas;noun;A2
mango;mango;noun;B1
papaya;papayya;noun;B2
coconut;kokos;noun;B1
avocado;avokado;noun;B2
olive;zaytun;noun;B1
date;xurmo;noun;B1
fig;anjir;noun;B2
pomegranate;anor;noun;B1
quince;behi;noun;B2
apricot;o'rik;noun;A2
berry;rezavor;noun;A2
beans~;loviya;noun;A2
peas~;no'xat;noun;A2
lentils~;yasmoq;noun;B1
corn~;makkajo'xori;noun;A2
cabbage;karam;noun;A2
lettuce;salat bargi;noun;B1
spinach;ismaloq;noun;B1
broccoli;brokkoli;noun;B1
cauliflower;gulkaram;noun;B1
eggplant;bodimjon;noun;A2
zucchini;kabachok;noun;B1
pumpkin;oshoqova;noun;A2
mushroom;mo'gu;noun;A1
radish;turb;noun;B1
turnip;shalgam;noun;B1
beet;lavlagi;noun;B1
celery;selyap;noun;B2
asparagus;selyan?;noun;B2
artichoke;artishok;noun;C1
fish;baliq;noun;A1
salmon;losos;noun;B1
tuna;tunets;noun;B1
shrimp;chayon balig'i;noun;B1
squid;kalmar;noun;B2
crab;qisqichbaqa;noun;B1
lobster;omar;noun;B2
sardine;sardina;noun;B2
anchovy;anchous;noun;C1
turkey;kurka;noun;B1
duck;o'rdak;noun;A2
goose;g'oz;noun;B1
lamb;qo'zichoq go'shti;noun;B1
pork;cho'chqa go'shti;noun;B1
bacon;bekon;noun;B2
sausage;kolbasa;noun;A2
ham;vetchina;noun;B1
hamburger;gamburger;noun;A2
sandwich;buterbrod;noun;A2
hotdog;hotdog;noun;A2
pizza;pitsa;noun;A1
bread~;non;noun;A1
bagel;bubel;noun;B2
croissant;kruassan;noun;B2
muffin;maffin;noun;B1
donut;donat;noun;B1
pie;pirog;noun;A2
tart;tort;noun;B2
brownie;brauni;noun;B2
pudding;puding;noun;B1
custard;krem;noun;B2
icecream;muzqaymoq;noun;A1
candy;konfet;noun;A1
sweets~;shirinliklar;noun;A1
marmalade;marmelad;noun;B2
halva;halvo;noun;B2
baklava;baklava;noun;B2
sambusa;samsa;noun;A2
plov;plov;noun;A1
dumplings~;chuchvara;noun;A2
soup~;sho'rva;noun;A1
borscht;borshch;noun;B1
salad~;salat;noun;A1
stew;shurva;noun;B2
curry;karri;noun;B1
sauce;sous;noun;B1
ketchup;ketçup;noun;A1
mayonnaise;mayonez;noun;A2
mustard;gorchitsa;noun;B1
vinegar;sirka;noun;B2
pepper;salat?;noun;A2
breakfast~;nonushta;noun;A1
lunch~;tushlik;noun;A1
dinner~;kechki ovqat;noun;A1
supper~;kechki ovqat;noun;A2
snack;gazak;noun;A2
meal;taom;noun;A1
dish;taom;noun;A1
course;taom turi;noun;B1
dessert;desert;noun;A2
appetizer;zagushka;noun;B2
recipe;retsept;noun;A2
cooking;pishirish;noun;A2
baking;pishirish;noun;A2
boiling;qaynatish;noun;A2
frying;qovurish;noun;A2
roasting;qovurish;noun;B1
grilling;panjara qilish;noun;B1
chopping;to'g'rash;noun;B2
mixing;aralashtirish;noun;B2
seasoning;ziravor;noun;B1
spice;ziravor;noun;B1
herb;o't;noun;B1
cumin;zira;noun;B1
coriander;koriandr;noun;B1
parsley;petrushka;noun;B1
dill;ukrop;noun;B1
basil;rayhon;noun;B1
turmeric;kurkuma;noun;B2
saffron;za'faron;noun;B2
nut;yong'oq;noun;A2
almond;bodom;noun;B1
walnut;yong'oq;noun;A1
peanut;yer yong'og'i;noun;B1
cashew;keju;noun;B2
pistachio;pista;noun;B2
seed;urug';noun;A2
bean;loviya;noun;A2
grain;don;noun;B1
wheat;bug'doy;noun;A2
barley;arpa;noun;B1
rye;javdar;noun;B2
oat;suli;noun;B1
buckwheat;grechka;noun;B2
millet;tarig';noun;B2
sorghum;sorgo;noun;C1
tofu;tofu;noun;B2
soy;soya;noun;B1
tofu~;tofu;noun;B2
vegetarian;vegetarian;noun;B1
vegan;vegan;noun;B2
diet;diet;noun;B1
nutrition;ovqatlanish;noun;B1
calorie;kaloriya;noun;B1
vitamin;vitamin;noun;B1
protein;oqsil;noun;B1
carbohydrate;uglevod;noun;B2
fat;yog';noun;A2
fiber;tolа;noun;B2
cholesterol;xolesterin;noun;B2
flavor;ta'm;noun;B1
taste;ta'm;noun;A1
aroma;aromat;noun;B2
texture;tekstura;noun;B2
freshness;yangilik;noun;B2
appetite;ishtaha;noun;B1
hunger;ochlik;noun;A2
thirst;chanqoqlik;noun;A2
breakfast;nonushta;noun;A1
""")
_add("health", """
health;sog'liq;noun;A1
body;tana;noun;A1
head;bosh;noun;A1
face;yuz;noun;A1
eye;ko'z;noun;A1
ear;quloq;noun;A1
nose;burun;noun;A1
mouth;og'iz;noun;A1
tooth;tish;noun;A1
teeth;tishlar;noun;A1
tongue;til;noun;A2
throat;halqum;noun;A2
neck;bo'yin;noun;A1
shoulder;yelka;noun;A2
arm;qo'l;noun;A1
hand;qo'l;noun;A1
finger;barmoq;noun;A1
thumb;bosh barmoq;noun;A2
nail;tirnoq;noun;A2
chest;ko'krak;noun;A2
heart;yurak;noun;A1
lung;o'pka;noun;A2
stomach;oshqozon;noun;A2
liver;jigar;noun;A2
kidney;buyrak;noun;B1
intestine;ichak;noun;B1
bone;suyak;noun;A2
muscle;mushak;noun;B1
skin;teri;noun;A2
blood;qon;noun;A1
brain;miya;noun;A2
nerve;nerv;noun;B1
spine;umurtqa;noun;B2
joint;bo'g'in;noun;B2
knee;tizza;noun;A2
leg;oyoq;noun;A1
foot;oyoq;noun;A1
toe;oyoq barmog'i;noun;A2
elbow;tirsak;noun;A2
wrist;bilak;noun;B1
waist;bel;noun;A2
back;orqa;noun;A2
hip;son;noun;B1
hair;soch;noun;A1
beard;soqol;noun;A2
mustache;mo'ylov;noun;B1
illness;kasallik;noun;A2
disease;kasallik;noun;B1
sickness;kasallik;noun;A2
healthy;sog'lom;adjective;A1
sick;kasal;adjective;A1
ill;kasal;adjective;A2
fever;isitma;noun;A2
cold;shamollash;noun;A2
cough;yo'tal;noun;A2
headache;bosh og'riqi;noun;A2
stomachache;oshqozon og'riqi;noun;A2
toothache;tish og'riqi;noun;A2
backache;bel og'riqi;noun;B1
pain;og'riq;noun;A2
ache;og'riq;noun;A2
cramp;spazm;noun;B2
injury;jarohat;noun;B1
wound;jarohat;noun;B1
cut;kesik;noun;A2
bruise;ko'karish;noun;B1
burn;kuyish;noun;A2
fracture;sinish;noun;B2
sprain;cho'zilish;noun;B2
bleeding;qonash;noun;B1
infection;infektsiya;noun;B1
inflammation;yallig'lanish;noun;B2
allergy;allergiya;noun;B1
rash;qizarish;noun;B2
itch;qichish;noun;B2
nausea;ko'ngil aynishi;noun;B2
dizziness;bosh aylanishi;noun;B2
diarrhea;ich ketish;noun;B2
constipation;ich qotish;noun;B2
vomiting;qusish;noun;B1
asthma;astma;noun;B1
diabetes;diabet;noun;B1
hypertension;gipertoniya;noun;B2
cancer;sarak;noun;B1
tumor;o'sma;noun;B2
infarkt;infarkt;noun;B2
stroke;insult;noun;B2
paralysis;falaj;noun;B2
epilepsy;epilepsiya;noun;B2
arthritis;artrit;noun;B2
osteoporosis;osteoporoz;noun;C1
migraine;migren;noun;B2
insomnia;uyqusizlik;noun;B2
depression;depressiya;noun;B2
anxiety;tashvish;noun;B2
stress;stress;noun;B1
fatigue;charchoq;noun;B1
exhaustion;charchash;noun;B2
weakness;zaiflik;noun;B2
numbness;uyushish;noun;B2
swelling;shish;noun;B2
scar;chandiq;noun;B2
disability;nogironlik;noun;B2
recovery;tiklanish;noun;B2
treatment;davolash;noun;B1
therapy;terapiya;noun;B2
medicine;dori;noun;A2
medication;dori;noun;B1
drug;dori;noun;B1
prescription;retsept;noun;B2
pill;tabletka;noun;A2
tablet;tabletka;noun;B1
capsule;kapsula;noun;B2
syrup;sirop;noun;B2
injection;ukol;noun;B1
vaccine;vaksina;noun;B2
vaccination;vaksinatsiya;noun;B2
antibiotic;antibiotik;noun;B2
painkiller;og'riq qoldiruvchi vosita;noun;B2
anesthetic;anestezik;noun;C1
sedative;sedativ;noun;C1
sterile;steril;adjective;C1
disinfectant;dezinfektant;noun;C1
bandage;bint;noun;B1
gauze;gaza;noun;B2
suture;chok;noun;B2
cast;gips;noun;B2
crutch;qo'ltiq tayoq;noun;B2
wheelchair;nogironlar aravachasi;noun;B2
ambulance;shoshilinch yordam mashinasi;noun;B1
clinic;klinika;noun;B1
hospital;kasalxona;noun;A2
pharmacy;dorixona;noun;A2
surgeon;jarroh;noun;B2
therapist;terapevt;noun;B2
pediatrician;pediatr;noun;B2
gynecologist;ginekolog;noun;B2
cardiologist;kardiolog;noun;B2
neurologist;nevrolog;noun;B2
ophthalmologist;oftalmolog;noun;C1
psychiatrist;psixiatr;noun;B2
psychologist;psixolog;noun;B2
midwife;tug'ruqchi;noun;C1
paramedic;shoshilinch yordam xodimi;noun;B2
diagnosis;tashxis;noun;B2
symptom;simptom;noun;B2
checkup;tekshiruv;noun;B1
screening;skrining;noun;B2
test;test;noun;A2
sample;namuna;noun;B1
biopsy;biopsiya;noun;C1
scan;skan;noun;B2
xray;rentgen;noun;B2
ultrasound;ultratovush;noun;B2
surgery;operatsiya;noun;B2
operation;operatsiya;noun;B2
transplant;transplantatsiya;noun;C1
donor;donor;noun;B2
rehabilitation;reabilitatsiya;noun;C1
fizioterapiya;fizioterapiya;noun;C1
massage;massaj;noun;B1
acupuncture;akupunktura;noun;C1
homeopathy;gomeopatiya;noun;C1
placebo;plasebo;noun;C1
overdose;orat doza;noun;C1
addiction;qaramlik;noun;B2
immunity;immunitet;noun;B2
antibody;antitana;noun;C1
virus;virus;noun;B1
bacteria;bakteriya;noun;B1
fungus;zamburug';noun;B2
parasite;parazit;noun;B2
contagious;yuqumli;adjective;B2
infectious;yuqumli;adjective;B2
chronic;surunkali;adjective;B2
acute;o'tkir;adjective;B2
benign;yaxshi sifatli;adjective;C1
malignant;yomon sifatli;adjective;C1
congenital;tug'ma;adjective;C1
genetic;genetik;adjective;B2
hereditary;nasliy;adjective;C1
autoimmune;autoimmun;adjective;C1
degenerative;degenerativ;adjective;C1
heal;shifo topmoq;verb;B1
recover;tiklanmoq;verb;B1
treat;davolamoq;verb;B1
diagnose;tashxis qo'ymoq;verb;B2
prescribe;buyurmoq;verb;B2
inject;ukol qilmoq;verb;B2
vaccinate;vaksina qilmoq;verb;B2
operate;operatsiya qilmoq;verb;B2
examine;tekshirmoq;verb;B1
monitor;kuzatmoq;verb;B2
prevent;oldini olmoq;verb;B2
infect;yuqtirmoq;verb;B2
spread;tarqalmoq;verb;B2
""")

_add("travel", """
travel;sayohat;noun;A1
trip;sayohat;noun;A1
tour;turne;noun;A2
tourism;tourizm;noun;A2
sightseeing;shahar bo'ylab sayohat;noun;B1
excursion;ekskursiya;noun;B1
expedition;ekspeditsiya;noun;B2
voyage;safar;noun;B1
hike;piyoda sayohat;noun;B1
camping;kemping;noun;A2
campsite;kemping joyi;noun;B1
reservation;bron;noun;A2
booking;bron;noun;A2
itinerary;yo'l rejasi;noun;B2
destination;manzil;noun;B1
departure;jo'nash;noun;A2
arrival;kelish;noun;A2
delay;kechikish;noun;A2
boarding;bortga chiqish;noun;B1
customs;bojxona;noun;B1
immigration;immigratsiya;noun;B2
visa;viza;noun;A2
airport;aeroport;noun;A1
airline;aviakompaniya;noun;B1
airplane;samolyot;noun;A1
terminal;terminal;noun;B1
aisle;yo'lakcha;noun;B2
suitcase;chamodon;noun;A2
backpack;ryukzak;noun;A2
baggage;bagaj;noun;B1
hostel;yotoqxona;noun;B1
motel;motel;noun;B1
resort;kurort;noun;B1
inn;mehmonxona;noun;B1
souvenir;esdalik sovg'asi;noun;A2
guidebook;qo'llanma;noun;B2
compass;kompas;noun;A2
gps;gps;noun;B1
direction;yo'nalish;noun;A2
route;marshrut;noun;A2
distance;masofa;noun;A2
mile;milya;noun;B1
kilometer;kilometr;noun;A1
meter;metr;noun;A1
border;chegara;noun;B1
crossing;o'tish joyi;noun;B2
entry;kirish;noun;A2
transfer;transfer;noun;B2
connection;aloqa;noun;B1
layover;vaqtinchalik to'xtash;noun;B2
stop;to'xtash;noun;A2
sight;manzara;noun;B1
landmark;diqqatga sazovor joy;noun;B2
museum;muzey;noun;A2
attraction;attraksion;noun;B2
festival;festival;noun;A2
event;tadbir;noun;B1
forecast;prognoz;noun;B1
reserve;bron qilmoq;verb;A2
confirm;tasdiqlamoq;verb;B1
cancel;bekor qilmoq;verb;B1
board;bortga chiqmoq;verb;B1
land;qo'nmoq;verb;B1
depart;jo'namoq;verb;B1
arrive;yetib kelmoq;verb;A2
explore;o'rganmoq;verb;B1
wander;sayr qilmoq;verb;B2
roam;kezmoq;verb;B2
climb;chiqmoq;verb;A2
visit;tashrif buyurmoq;verb;A2
stay;qolmoq;verb;A2
camp;lager qurmoq;verb;A2
""")

_add("transport", """
car;mashina;noun;A1
bus;avtobus;noun;A1
tram;tramvay;noun;A2
trolleybus;trolleybus;noun;B1
subway;metro;noun;A2
metro;metro;noun;A2
railway;temir yo'l;noun;A2
taxi;taksi;noun;A1
cab;taksi;noun;A2
bicycle;velosiped;noun;A1
bike;velosiped;noun;A1
motorcycle;motosikl;noun;A2
scooter;skuter;noun;B1
moped;moped;noun;B2
plane;samolyot;noun;A1
aircraft;samolyot;noun;B1
helicopter;vertolyot;noun;B1
ship;kema;noun;A1
boat;qayiq;noun;A1
ferry;parom;noun;A2
cruise;sayohat kemasi;noun;B1
yacht;yaxta;noun;B2
canoe;kanoe;noun;B1
kayak;kayak;noun;B2
raft;sal;noun;B2
truck;yuk mashinasi;noun;A2
lorry;yuk mashinasi;noun;B1
van;furgon;noun;A2
minibus;marshrutka;noun;B1
vehicle;transport vositasi;noun;B1
transport~;transport;noun;A2
traffic;trafik;noun;A1
road;yo'l;noun;A1
street;ko'cha;noun;A1
avenue;prospekt;noun;A2
highway;magistral;noun;B1
motorway;magistral;noun;B1
freeway;tezkor yo'l;noun;B2
lane;yo'lak;noun;B1
sidewalk;piyoda yo'li;noun;A2
pavement;piyoda yo'li;noun;B1
crossroad;kesishma;noun;B1
intersection;kesishma;noun;B1
roundabout;aylanma;noun;B2
bridge;ko'prik;noun;A2
tunnel;tunnel;noun;B1
depot;depo;noun;B2
parking;parking;noun;A2
passenger;yo'lovchi;noun;A2
pedestrian;piyoda;noun;B1
cyclist;velosipedchi;noun;A2
motorist;avtomobilchi;noun;B2
rider;minuvchi;noun;B1
speed;tezlik;noun;A2
brake;tormoz;noun;B1
engine;dvigatel;noun;A2
motor;motor;noun;A2
wheel;g'ildirak;noun;A2
tire;shina;noun;A2
seat;o'rindiq;noun;A1
seatbelt;xavfsizlik kamari;noun;B1
horn;signal;noun;B2
headlight;far;noun;B1
windshield;shamol oynasi;noun;B2
fuel;yoqilg'i;noun;B1
petrol;benzin;noun;A2
gasoline;benzin;noun;A2
diesel;dizel;noun;B1
charge;zaryad;noun;B2
battery;batareya;noun;A2
exhaust;egzoz;noun;B2
emission;emissiya;noun;B2
accident;baxtsiz hodisa;noun;B1
crash;avariya;noun;B1
collision;to'qnashuv;noun;B2
jam;tiqilish;noun;A2
congestion;tiqilish;noun;B2
detour;aylanma yo'l;noun;B2
shortcut;qisqa yo'l;noun;B1
fare;chipta narxi;noun;A2
toll;yo'l yig'imi;noun;B2
drive;haydamoq;verb;A1
ride;minmoq;verb;A1
cycle;velosipedda yurmoq;verb;A2
sail;suzmoq;verb;A2
fly;uchmoq;verb;A1
steer;boshqarmoq;verb;B1
braking;tormozlash;noun;B2
overtake;quvib o'tmoq;verb;B2
reverse;orqaga yurmoq;verb;B2
tow;tortmoq;verb;B2
refuel;benzin quyish;verb;B1
""")
_add("work", """
work;ish;noun;A1
career;karera;noun;B1
profession;kasb;noun;B1
occupation;kasb;noun;B2
workplace;ish joyi;noun;A2
coworker;hamkasb;noun;B1
shift;smena;noun;A2
overtime;qo'shimcha ish;noun;B1
wage;ish haqi;noun;A2
bonus;bonus;noun;B1
promotion;ko'tarilish;noun;B2
resignation;iste'fo;noun;B2
retirement;pensionga chiqish;noun;B2
contract;shartnoma;noun;B1
hire;yollash;noun;B1
dismissal;ishdan bo'shatish;noun;B2
consultant;maslahatchi;noun;B2
freelancer;frilanser;noun;B2
task;vazifa;noun;A2
assignment;topshiriq;noun;B1
report;hisobot;noun;A2
memo;memorandum;noun;B2
agenda;kun tartibi;noun;B2
conference;konferensiya;noun;B1
workshop;mahorat darsi;noun;B2
negotiation;muzokara;noun;B2
strategy;strategiya;noun;B2
budget;byudjet;noun;B1
profit;foyda;noun;B1
loss;yo'qotish;noun;B1
revenue;daromad;noun;B2
expense;xarajat;noun;B2
invoice;faktura;noun;B2
receipt;kvitansiya;noun;B1
audit;audit;noun;B2
headquarters;bosh qarorgoh;noun;B2
branch;filial;noun;B1
department;bo'lim;noun;B1
subordinate;bo'ysunuvchi;noun;B2
performance;faoliyat;noun;B2
target;maqsad;noun;B1
goal;maqsad;noun;A2
objective;maqsad;noun;B2
productivity;mahsuldorlik;noun;B2
efficiency;samaradorlik;noun;B2
planning;rejalashtirish;noun;A2
coordination;muvofiqlashtirish;noun;B2
supervision;nazorat;noun;B2
training;trening;noun;B1
development;rivojlanish;noun;B1
management;boshqaruv;noun;B1
leadership;yetakchilik;noun;B2
workforce;ishchi kuchi;noun;B2
recruitment;ishga qabul qilish;noun;B2
selection;tanlash;noun;B1
employment;ish bilan ta'minlash;noun;B2
unemployment;ishsizlik;noun;B2
labor;mehnat;noun;B2
manage;boshqarmoq;verb;B1
supervise;nazorat qilmoq;verb;B2
delegate;vakil qilmoq;verb;B2
coordinate;muvofiqlashtirmoq;verb;B2
collaborate;hamkorlik qilmoq;verb;B2
cooperate;hamkorlik qilmoq;verb;B1
negotiate;muzokara qilmoq;verb;B2
recruit;ishga olmoq;verb;B2
resign;iste'fo bermoq;verb;B2
retire;pensionga chiqmoq;verb;B2
promote;rag'batlantirmoq;verb;B2
dismiss;ishdan bo'shatmoq;verb;B2
train;o'rgatmoq;verb;A2
report;hisobot bermoq;verb;B1
plan;rejalashtirmoq;verb;A2
organize;tashkil qilmoq;verb;A2
implement;amalga oshirmoq;verb;B2
execute;bajarmoq;verb;B2
deliver;yetkazmoq;verb;B1
achieve;erishmoq;verb;B2
improve;yaxshilamoq;verb;A2
increase;ko'paytirmoq;verb;A2
reduce;kamaytirmoq;verb;A2
maintain;saqlamoq;verb;B1
establish;barpo etmoq;verb;B2
develop;rivojlantirmoq;verb;B1
evaluate;baholamoq;verb;B2
assess;baholamoq;verb;B2
outline;qisqacha bayon qilmoq;verb;B2
summarize;xulosa qilmoq;verb;B2
present;taqdim etmoq;verb;B1
discuss;muhokama qilmoq;verb;B1
explain;tushuntirmoq;verb;A2
suggest;taklif qilmoq;verb;B1
propose;taklif qilmoq;verb;B2
approve;tasdiqlamoq;verb;B1
reject;rad etmoq;verb;B1
decide;hal qilmoq;verb;A2
solve;yechmoq;verb;A2
handle;hal qilmoq;verb;B1
cope;yengmoq;verb;B2
struggle;kurashmoq;verb;B1
succeed;muvaffaqiyat qozonmoq;verb;B1
""")

_add("education", """
school;maktab;noun;A1
college;kollej;noun;A2
university;universitet;noun;A2
classroom;sinf;noun;A1
class;sinf;noun;A1
lecture;ma'ruza;noun;B1
seminar;seminar;noun;B2
tutorial; mashg'ulot;noun;B2
revision;takrorlash;noun;B1
practice;mashq;noun;A2
essay;insho;noun;B1
thesis;dissertatsiya;noun;C1
research;tadqiqot;noun;B2
experiment;tajriba;noun;B1
laboratory;laboratoriya;noun;B1
degree;akademik daraja;noun;B2
diploma;diplom;noun;B1
certificate;sertifikat;noun;B1
scholarship;stipendiya;noun;B2
tuition;o'qish to'lovi;noun;B2
semester;semestr;noun;B1
term;semestr;noun;B1
vacation;ta'til;noun;A2
timetable;dars jadvali;noun;A2
attendance;davomat;noun;B2
absence;yo'qlik;noun;B1
knowledge;bilim;noun;A2
skill;ko'nikma;noun;A2
comprehension;tushunish;noun;B2
literacy;savodlilik;noun;B2
numeracy;hisoblash savodi;noun;C1
pedagogy;pedagogika;noun;C1
curriculum;o'quv dasturi;noun;C1
syllabus;dars dasturi;noun;C1
assessment;baholash;noun;B2
evaluation;baholash;noun;B2
feedback;fikr-mulohaza;noun;B2
qualification;malaka;noun;B2
undergraduate;bakalavr talabasi;noun;C1
postgraduate;aspirant;noun;C1
tutor;repetitor;noun;B2
dean;dekan;noun;B2
headmaster;maktab direktori;noun;B2
textbook;darslik;noun;A2
chalkboard;doska;noun;A2
whiteboard;oq doska;noun;B1
page;sahifa;noun;A1
chapter;bob;noun;A2
paragraph;xatboshi;noun;B1
sentence;gap;noun;A1
word;so'z;noun;A1
vocabulary;lug'at boyligi;noun;B1
grammar;grammatika;noun;A2
spelling;imlo;noun;A2
pronunciation;talaffuz;noun;B1
accent;aksent;noun;B2
meaning;ma'no;noun;A2
definition;ta'rif;noun;B2
translation;tarjima;noun;B1
language;til;noun;A1
linguistics;tilshunoslik;noun;C1
phonetics;fonetika;noun;C1
syntax;sintaksis;noun;C1
semantics;semantika;noun;C1
morphology;morfologiya;noun;C1
dialect;lahja;noun;C1
slang;sleng;noun;B2
idiom;idioma;noun;C1
proverb;maqol;noun;B2
quote;sitata;noun;B2
note;qayd;noun;A2
notes;konspekt;noun;A2
summary;xulosa;noun;B1
draft;qoralama;noun;B2
highlight;belgilash;noun;B2
underline;tagiga chizish;noun;B2
rewrite;qayta yozish;noun;B2
memorize;yod olmoq;verb;B1
learn;o'rganmoq;verb;A1
teach;o'rgatmoq;verb;A1
translate;tarjima qilmoq;verb;B1
recite;yoddan aytmoq;verb;B2
revise;takrorlamoq;verb;B1
""")

_add("technology", """
computer;kompyuter;noun;A1
laptop;noutbuk;noun;A2
phone;telefon;noun;A1
smartphone;smartfon;noun;A2
screen;ekran;noun;A1
keyboard;klaviatura;noun;A2
mouse;sichqoncha;noun;A2
monitor;monitor;noun;A2
printer;printer;noun;A2
scanner;skaner;noun;B1
camera;fotoaparat;noun;A2
internet;internet;noun;A1
website;veb-sayt;noun;A1
browser;brauzer;noun;A2
search;qidirish;noun;A2
password;parol;noun;A2
software;dasturiy ta'minot;noun;B1
hardware;apparat ta'minoti;noun;B2
app;ilova;noun;A2
program;dastur;noun;A2
code;kod;noun;B1
coding;dasturlash;noun;B1
developer;dasturchi;noun;B1
database;ma'lumotlar bazasi;noun;B2
server;server;noun;B2
cloud;bulut;noun;A2
wifi;vay-fay;noun;A2
bluetooth;blyutuz;noun;B1
charger;zaryadlovchi;noun;A2
cable;kabel;noun;A2
usb;usb;noun;A2
file;fayl;noun;A1
folder;papka;noun;A2
document;hujjat;noun;B1
spreadsheet;elektron jadval;noun;B2
click;bosish;noun;A2
type;terish;noun;A2
upload;yuklash;noun;B1
download;yuklab olish;noun;B1
install;o'rnatish;noun;B1
update;yangilash;noun;B1
delete;o'chirish;noun;A2
paste;joylashtirish;noun;B1
save;saqlash;noun;A2
share;ulashish;noun;A2
link;havola;noun;A2
online;onlayn;adjective;A2
offline;oflayn;adjective;A2
digital;raqamli;adjective;A2
virtual;virtual;adjective;B1
robot;robot;noun;A2
artificial;sun'iy;adjective;B2
algorithm;algoritm;noun;B2
data;ma'lumot;noun;B1
byte;bayt;noun;B2
pixel;piksel;noun;B2
encryption;shifrlash;noun;C1
cybersecurity;kiberxavfsizlik;noun;C1
hacker;xaker;noun;B2
malware;zararli dastur;noun;C1
firewall;xavfsizlik devori;noun;C1
network;tarmoq;noun;B1
message;xabar;noun;A2
notification;bildirishnoma;noun;B1
emoji;emoji;noun;A2
resolution;aniqlik;noun;B2
memory;xotira;noun;A2
processor;protsessor;noun;B2
chip;chip;noun;B2
circuit;zanjir;noun;B2
electric;elektr;adjective;A2
electronic;elektron;adjective;A2
device;qurilma;noun;B1
gadget;gadget;noun;B2
machine;mashina;noun;A2
automation;avtomatlashtirish;noun;C1
interface;interfeys;noun;B2
login;kirish;noun;B2
logout;chiqish;noun;B2
multimedia;multimedia;noun;B2
audio;audio;noun;B1
video;video;noun;A2
stream;translyatsiya;noun;B2
blog;blog;noun;A2
vlog;vlog;noun;B2
forum;forum;noun;B2
chat;chat;noun;A2
troll;troll;noun;B2
spam;spam;noun;B2
backup;zaxira nusxasi;noun;B2
restore;tiklash;noun;B2
sync;sinxronlash;noun;B2
format;format;noun;A2
compatible;mos;adjective;B2
portable;ko'chma;adjective;B2
wireless;simsiz;adjective;B2
mobile;mobil;adjective;A2
touch;teginish;noun;A2
gesture;ishora;noun;B2
voice;ovoz;noun;A1
microphone;mikrofon;noun;A2
headphones~;naushnik;noun;A2
webcam;vebkamera;noun;B2
cursor;kursor;noun;B2
icon;ikonka;noun;B2
menu;menyu;noun;A2
tab;tab;noun;B2
site;sayt;noun;A2
domain;domen;noun;B2
wiki;viki;noun;B2
compute;hisoblamoq;verb;B2
debug;xatolik tuzatmoq;verb;C1
compile;kompilyatsiya qilmoq;verb;C1
encrypt;shifrlamoq;verb;C1
hack;buzib kirmoq;verb;C1
upgrade;yangilash;noun;B2
installation;o'rnatish;noun;B2
configuration;sozlash;noun;C1
settings;sozlamalar;noun;A2
""")
_add("nature", """
nature;tabiat;noun;A1
mountain;tog';noun;A1
hill;tepalik;noun;A1
valley;vodi;noun;B1
river;daryo;noun;A1
lake;ko'l;noun;A1
sea;dengiz;noun;A1
ocean;okean;noun;A2
beach;sohil;noun;A1
forest;o'rmon;noun;A1
wood;yog'och;noun;A2
tree;daraxt;noun;A1
flower;gul;noun;A1
grass;o't;noun;A1
leaf;barg;noun;A1
branch;shox;noun;A2
root;ildiz;noun;A2
soil;tuproq;noun;A2
sand;qum;noun;A1
stone;tosh;noun;A1
rock;tosh;noun;A2
cliff;jarlik;noun;B1
cave;g'or;noun;A2
desert;cho'l;noun;A2
island;orol;noun;A2
waterfall;sharshara;noun;B1
stream;soy;noun;B1
pond;hovuz;noun;A2
field;dala;noun;A1
meadow;o'tloq;noun;B1
sky;osmon;noun;A1
sun;quyosh;noun;A1
moon;oy;noun;A1
star;yulduz;noun;A1
rain;yomg'ir;noun;A1
snow;qor;noun;A1
wind;shamol;noun;A1
storm;bo'ron;noun;A2
thunder;gumburlash;noun;B1
lightning;chaqmoq;noun;A2
rainbow;kamalak;noun;A2
frost;ayoz;noun;B1
fog;tuman;noun;A2
mist;tuman;noun;B2
heat;issiqlik;noun;A2
weather;ob-havo;noun;A1
climate;iqlim;noun;B1
season;fasl;noun;A1
spring;bahor;noun;A1
summer;yoz;noun;A1
autumn;kuz;noun;A1
winter;qish;noun;A1
drought;qurg'ochilik;noun;B2
flood;suv toshqini;noun;B1
earthquake;zilzila;noun;B1
volcano;vulqon;noun;B1
erosion;eroziya;noun;C1
habitat;yashash muhiti;noun;C1
ecology;ekologiya;noun;B2
ecosystem;ekosistema;noun;C1
environment;atrof-muhit;noun;B1
pollution;ifloslanish;noun;B1
recycling;qayta ishlash;noun;B1
conservation;tabiatni muhofaza qilish;noun;C1
biodiversity;biologik xilma-xillik;noun;C1
extinction;yo'q bo'lib ketish;noun;C1
wilderness;yovvoyi tabiat;noun;B2
canyon;kanyon;noun;B2
plateau;plato;noun;C1
dune;barxan;noun;C1
marsh;botqoq;noun;B2
swamp;botqoq;noun;B2
jungle;o'rmon chakalagi;noun;B1
savanna;savanna;noun;C1
tundra;tundra;noun;C1
taiga;tayga;noun;C1
steppe;dasht;noun;C1
prairie;preriya;noun;C1
horizon;ufq;noun;B1
sunrise;tong otishi;noun;A2
sunset;quyosh botishi;noun;A2
twilight;qorong'ulik;noun;B2
dawn;tong;noun;B1
dusk;shom;noun;B1
breeze;mayin shamol;noun;B1
gale;bo'ron;noun;B2
hurricane;xurrikan;noun;B2
tornado;tornado;noun;B2
typhoon;tayfun;noun;B2
blizzard;qor bo'roni;noun;B2
hail;do'l;noun;B2
humidity;namlik;noun;B2
temperature;harorat;noun;A2
frozen;muzlagan;adjective;A2
melting;erish;noun;B1
flow;oqim;noun;B1
tide;suv to'lqini;noun;B2
shore;qirg'oq;noun;A2
coast;sohil;noun;A2
peninsula;yarim orol;noun;C1
strait;bo'g'oz;noun;C1
gulf;ko'rfaz;noun;B2
bay;ko'rfaz;noun;A2
lagoon;laguna;noun;C1
reef;rif;noun;B2
coral;marjon;noun;B2
shell;chig'anoq;noun;A2
pearl;marvarid;noun;B1
mineral;mineral;noun;B2
crystal;kristall;noun;B2
granite;granit;noun;B2
marble;marmar;noun;B2
sandstone;qumtosh;noun;C1
clay;loy;noun;A2
mud;loy;noun;A2
ash;kul;noun;B1
smoke;tutun;noun;A2
dew;shudring;noun;B2
ice;muz;noun;A1
snowflake;qor parchasi;noun;B1
glacier;muzlik;noun;B2
polar;polar;adjective;B2
tropical;tropik;adjective;B2
temperate;mo'tadil;adjective;C1
arid;quruq;adjective;C1
fertile;unumli;adjective;B2
barren;unumsiz;adjective;C1
lush;yam-yashil;adjective;C1
green;yashil;adjective;A1
blue;ko'k;adjective;A1
red;qizil;adjective;A1
white;oq;adjective;A1
black;qora;adjective;A1
yellow;sariq;adjective;A1
brown;qo'ng'ir;adjective;A1
gray;kulrang;adjective;A1
purple;binafsha;adjective;A2
pink;pushti;adjective;A1
golden;oltin;adjective;A2
silver;kumush;adjective;A2
dark;qorong'i;adjective;A1
bright;yorqin;adjective;A1
""")

_add("animals", """
animal;hayvon;noun;A1
pet;uy hayvoni;noun;A1
dog;it;noun;A1
cat;mushuk;noun;A1
horse;ot;noun;A1
cow;sigir;noun;A1
sheep;qo'y;noun;A1
goat;echki;noun;A1
pig;cho'chqa;noun;A1
rabbit;quyon;noun;A2
mouse;chichqon;noun;A1
rat;kalamush;noun;A2
squirrel;olmaxon;noun;B1
fox;tulki;noun;A2
wolf;bo'ri;noun;A2
bear;ayiq;noun;A1
lion;sher;noun;A1
tiger;yo'lbars;noun;A1
elephant;fil;noun;A1
monkey;maymun;noun;A1
camel;tuya;noun;A2
donkey;eshak;noun;A2
deer;kiyik;noun;A2
giraffe;jirafa;noun;A2
zebra;zebra;noun;A2
snake;ilon;noun;A1
lizard;kaltakesak;noun;A2
turtle;toshbaqa;noun;A2
frog;baqa;noun;A2
bird;qush;noun;A1
eagle;burgut;noun;A2
owl;boyo'g'li;noun;B1
parrot;to'ti;noun;A2
crow;qarg'a;noun;A2
sparrow;chumchuq;noun;A2
bee;ari;noun;A1
ant;chumoli;noun;A2
butterfly;kapalak;noun;A1
beetle;qo'ng'iz;noun;A2
spider;o'rgimchak;noun;A2
mosquito;chivin;noun;A2
worm;chuvalchang;noun;A2
snail;shilliqurt;noun;A2
octopus;osminog;noun;B1
whale;kit;noun;A2
dolphin;delfin;noun;A2
shark;akula;noun;A2
seal;muhr balig'i;noun;B2
penguin;pingvin;noun;A2
kangaroo;kenguru;noun;A2
panda;panda;noun;A2
koala;koala;noun;B1
rhinoceros;karkidon;noun;B2
hippopotamus;begemot;noun;B2
crocodile;timsoh;noun;A2
alligator;alligator;noun;B2
tortoise;toshbaqa;noun;B2
chick;jo'ja;noun;A2
hen;tovuq;noun;A1
rooster;xo'roz;noun;A2
calf;buzoq;noun;A2
foal;tay;noun;B2
piglet;cho'chqa bola;noun;A2
kitten;mushukcha;noun;A2
puppy;kuchuk;noun;A2
cub;bola hayvon;noun;B2
nest;uya;noun;A2
den;in;noun;B2
herd;poda;noun;B1
flock;gala;noun;B1
swarm;uyurma;noun;B2
pack;to'da;noun;B1
predator;yirtqich;noun;B2
prey;ov hayvon;noun;B2
migration;ko'chish;noun;C1
hibernation;qish uyqusi;noun;C1
breeding;ko'paytirish;noun;B2
breed;zot;noun;B1
wild;yovvoyi;adjective;A2
domestic;uy;adjective;B1
tame;qo'lga o'rgatilgan;adjective;B2
savage;vahshiy;adjective;C1
fierce;shafqatsiz;adjective;B2
gentle;muloyim;adjective;A2
ferocious;shafqatsiz;adjective;C1
carnivore;yirtqich;noun;C1
herbivore;o't yeyuvchi;noun;C1
omnivore;hamma yeyuvchi;noun;C1
insect;hasharot;noun;A2
reptile;sudraluvchi;noun;B2
amphibian;amfibiya;noun;C1
mammal;sutemizuvchi;noun;B2
poultry;parranda;noun;B2
livestock;chorva;noun;B2
veterinarian;veterinar;noun;B2
zoo;hayvonot bog'i;noun;A1
aquarium;akvarium;noun;A2
""")

_add("city", """
city;shahar;noun;A1
town;shaharcha;noun;A1
village;qishloq;noun;A1
square;maydon;noun;A2
park;park;noun;A1
market;bozor;noun;A1
mall;savdo markazi;noun;A2
shop;do'kon;noun;A1
store;do'kon;noun;A1
restaurant;restoran;noun;A1
cafe;kafe;noun;A1
bank;bank;noun;A2
post;pochta;noun;A2
theater;teatr;noun;A2
cinema;kinoteatr;noun;A1
stadium;stadion;noun;A2
tower;minor;noun;A2
monument;haykal;noun;A2
statue;haykal;noun;A2
fountain;favvora;noun;A2
playground;o'yin maydoni;noun;A1
suburb;shahar cheti;noun;B2
downtown;shahar markazi;noun;B1
district;tuman;noun;B1
block;blok;noun;B2
skyscraper;osmono'par bino;noun;B2
architecture;arxitektura;noun;B2
urban;shahar;adjective;B2
rural;qishloq;adjective;B2
public;jamoat;adjective;B1
private;xususiy;adjective;B1
address;manzil;noun;A2
postcode;pochta indeksi;noun;B1
sewer;kanalizatsiya;noun;B2
electricity;elektr energiyasi;noun;A2
gas;gaz;noun;A2
kindergarten;bog'cha;noun;A2
nursery;chaqaloqlar bo'limi;noun;B2
orphanage;yetimxona;noun;C1
prison;qamoqxona;noun;B1
courthouse;sud binosi;noun;B2
police;politsiya;noun;A2
kiosk;kiosk;noun;B2
stall;do'koncha;noun;B2
arcade;o'yin zali;noun;B2
opera;opera;noun;B1
bar;bar;noun;A2
pub;pab;noun;B2
bakery;nonvoyxona;noun;A2
butcher;qassobxona;noun;B1
laundromat;kir yuvish joyi;noun;B2
factory;fabrika;noun;A2
port;port;noun;B1
harbor;bandargoh;noun;B1
marketplace;bozor maydoni;noun;B1
bazaar;bozor;noun;B2
boutique;butik;noun;B2
supermarket;supermarket;noun;A2
warehouse;ombor;noun;B2
office;ofis;noun;A1
palace;saroy;noun;A2
castle;qal'a;noun;A2
fortress;mustahkam qal'a;noun;B2
ruins~;xarobalar;noun;B2
arch;ark;noun;B2
viaduct;viaduk;noun;C1
overpass;osma ko'prik;noun;B2
underpass;yer osti o'tish joyi;noun;B2
bench;skameyka;noun;A2
sign;belgi;noun;A2
billboard;reklama taxtasi;noun;B2
neon;neon;noun;B2
noise;shovqin;noun;A2
smog;smog;noun;B2
graffiti~;graffiti;noun;B2
mural;devor rasmi;noun;C1
""")

_add("clothing", """
clothes~;kiyim;noun;A1
clothing~;kiyim;noun;A1
shirt;ko'ylak;noun;A1
trousers~;shim;noun;A1
pants~;shim;noun;A1
jeans~;jinsi;noun;A1
dress;libos;noun;A1
skirt;yubka;noun;A1
jacket;jaket;noun;A1
coat;palto;noun;A1
sweater;sviter;noun;A1
hoodie;xudi;noun;A2
blouse;bluza;noun;A2
vest;jilet;noun;A2
suit;kostyum;noun;A2
tie;galstuk;noun;A1
scarf;sharf;noun;A2
hat;shlyapa;noun;A1
cap;kepka;noun;A1
gloves~;qo'lqop;noun;A1
socks~;paypoq;noun;A1
shoes~;poyabzal;noun;A1
boots~;botinka;noun;A1
sandals~;sandal;noun;A2
slippers~;shippak;noun;A2
belt;belbog';noun;A2
buttons~;tugma;noun;A2
zipper;fermuar;noun;A2
pocket;cho'ntak;noun;A1
sleeve;yeng;noun;A2
collar;yoqa;noun;A2
fabric;mato;noun;B1
cotton;paxta;noun;A2
wool;jun;noun;A1
silk;ipak;noun;A2
leather;charm;noun;B1
denim;denim;noun;B2
uniform;forma;noun;B1
pajamas~;pijama;noun;A2
underwear~;ich kiyim;noun;A2
swimsuit;kupalnik;noun;A2
raincoat;yomg'irlik;noun;A2
waterproof;suv o'tkazmaydigan;adjective;B1
fashion;moda;noun;A1
style;stil;noun;A2
outfit;libos;noun;B1
tailor;tikuvchi;noun;A2
stitch;tikish;noun;B2
seam;chok;noun;B2
yarn;kalava;noun;B2
knitting;to'qish;noun;B1
embroidery;kashtachilik;noun;B2
lace;tordoq;noun;B2
fur;mo'yna;noun;B1
feather;par;noun;B1
elastic;elastik;adjective;B2
tight;tor;adjective;A2
loose;bo'sh;adjective;A2
comfortable;qulay;adjective;A1
uncomfortable;noqulay;adjective;A2
warm;issiq;adjective;A1
cool;salqin;adjective;A1
wet;ho'l;adjective;A1
dry;quruq;adjective;A1
clean;toza;adjective;A1
dirty;iflos;adjective;A1
new;yangi;adjective;A1
old;eski;adjective;A1
elegant;nafis;adjective;B2
casual;kundalik;adjective;B2
formal;rasmiy;adjective;B1
traditional;an'anaviy;adjective;B1
modern;zamonaviy;adjective;A2
vintage;vintage;adjective;B2
colorful;rangli;adjective;A2
plain;oddiy;adjective;A2
striped;chiziqchali;adjective;A2
patterned;naqshli;adjective;B2
woolen;jun;adjective;A2
suede;zamsha;noun;C1
velvet;baxmal;noun;B2
linen;zig'ir;noun;B2
nylon;neylon;noun;B2
polyester;poliester;noun;C1
handbag;sumka;noun;A2
umbrella;soyabon;noun;A1
sunglasses;quyosh ko'zoynagi;noun;A2
glasses~;ko'zoynak;noun;A1
watch;soat;noun;A1
ring;uzuk;noun;A1
necklace;bo'yinbog';noun;A2
earrings~;sirg'a;noun;A2
bracelet;bilaguzuk;noun;B1
brooch;brosh;noun;C1
costume;libos;noun;B1
robe;xalat;noun;B2
sweatshirt;svitshot;noun;B2
jumpsuit;kombinezon;noun;B2
overalls~;kombinezon;noun;B2
apron;fartuk;noun;A2
mittens~;mitenka;noun;B2
shoelace;poyabzal bog'ichi;noun;A2
heel;tovon;noun;B2
sole;taglik;noun;B2
laces~;shnur;noun;A2
""")
_add("money", """
money;pul;noun;A1
cash;naqd;noun;A1
coin;tanga;noun;A1
banknote;banknot;noun;A2
wallet;hamyon;noun;A1
purse;sumka;noun;A2
cost;narx;noun;A2
value;qiymat;noun;A2
worth;arziydigan;adjective;B1
pay;to'lamoq;verb;A1
spend;sarflamoq;verb;A2
save;saqlamoq;verb;A2
earn;ishlab topmoq;verb;A2
borrow;qarz olmoq;verb;A2
lend;qarz bermoq;verb;A2
owe;qarzdor bo'lmoq;verb;B1
debt;qarz;noun;B1
loan;kredit;noun;B1
interest;foiz;noun;B1
credit;kredit;noun;B1
debit;debet;noun;B2
savings~;jamg'arma;noun;B1
account;bank hisobi;noun;A2
deposit;depozit;noun;A2
withdraw;yechib olmoq;verb;B2
exchange;valyuta almashinuvi;noun;B1
currency;valyuta;noun;B1
dollar;dollar;noun;A1
euro;yevro;noun;A1
sum;so'm;noun;A1
tax;soliq;noun;B1
fee;yig'im;noun;B1
income;daromad;noun;B1
investment;investitsiya;noun;B2
stock;aksiya;noun;B2
share;ulush;noun;B2
insurance;sug'urta;noun;B2
donation;xayr-ehson;noun;B2
charity;xayriya;noun;B2
refund;pul qaytarish;noun;B2
discount;chegirma;noun;A2
bargain;savdo;noun;A2
affordable;qulay narxli;adjective;B1
expensive;qimmat;adjective;A1
cheap;arzon;adjective;A1
costly;qimmat;adjective;B2
free;be pul;adjective;A1
payment;to'lov;noun;A2
check;chek;noun;A2
cheque;chek;noun;B2
overdraft;overdraf;noun;C1
bankruptcy;bankrotlik;noun;C1
poverty;qashshoqlik;noun;B2
wealth;boylik;noun;B2
rich;boy;adjective;A1
poor;kambag'al;adjective;A1
finance;moliya;noun;B2
financial;moliyaviy;adjective;B2
economic;iqtisodiy;adjective;B2
economy;iqtisod;noun;B1
inflation;inflatsiya;noun;B2
deflation;deflyatsiya;noun;C1
rate;foiz stavkasi;noun;B2
installment;to'lov qismi;noun;C1
collateral;garov;noun;C1
guarantee;kafolat;noun;B2
guarantor;kafil;noun;C1
borrower;qarz oluvchi;noun;B2
lender;qarz beruvchi;noun;B2
creditor;kreditor;noun;C1
debtor;qarzdor;noun;C1
treasury;xazina;noun;C1
dividend;dividend;noun;C1
balance;balans;noun;B1
statement;hisobot;noun;B2
transaction;tranzaksiya;noun;B2
coupon;kupon;noun;B2
voucher;talon;noun;B2
loyalty;sodiqlik;noun;B2
rebate;qaytariladigan pul;noun;C1
surcharge;qo'shimcha to'lov;noun;C1
allowance;nafaqa;noun;B2
pension;pensiya;noun;B1
grant;mablag';noun;B2
subsidy;subsidiya;noun;C1
fund;fond;noun;B1
funding;mablag' bilan ta'minlash;noun;C1
cashier;kassir;noun;A2
teller;kassir;noun;B2
spending;sarflash;noun;B2
saving;jamg'arish;noun;B2
lending;qarz berish;noun;B2
borrowing;qarz olish;noun;B2
priceless;bebaho;adjective;C1
valuable;qimmatli;adjective;B1
worthless;qimmatssiz;adjective;B2
profitable;foydali;adjective;B2
lucrative;serdaromad;adjective;C1
overpriced;qimmatlashgan;adjective;C1
""")

_add("sports", """
sport;sport;noun;A1
football;futbol;noun;A1
soccer;futbol;noun;A1
basketball;basketbol;noun;A1
volleyball;voleybol;noun;A1
tennis;tennis;noun;A1
badminton;badminton;noun;A2
baseball;beysbol;noun;A2
cricket;kriket;noun;A2
rugby;regbi;noun;A2
hockey;xokkey;noun;A1
golf;golf;noun;A2
swimming;suzish;noun;A1
running;yugurish;noun;A1
jogging;sekin yugurish;noun;A2
cycling;velosport;noun;A2
boxing;boks;noun;A2
wrestling;kurash;noun;A2
judo;dzyudo;noun;A2
karate;karate;noun;A2
taekwondo;taekvondo;noun;B2
skiing;chang'ida yurish;noun;A2
skating;sirpanish;noun;A2
surfing;surfing;noun;B1
sailing;yaxta sporti;noun;B1
climbing;tog'ga chiqish;noun;A2
gymnastics;gimnastika;noun;A2
athletics;atletika;noun;B1
match;o'yin;noun;A1
game;o'yin;noun;A1
player;o'yinchi;noun;A1
coach;trener;noun;A2
arena;arena;noun;B1
score;hisob;noun;A2
point;ball;noun;A1
win;yutuq;noun;A2
draw;durang;noun;B1
champion;chempion;noun;A2
victory;g'alaba;noun;A2
defeat;mag'lubiyat;noun;A2
trophy;kubok;noun;A2
medal;medal;noun;A2
tournament;turnir;noun;A2
league;liga;noun;B1
fitness;fitness;noun;A2
strength;kuch;noun;A2
endurance;chiday olish;noun;B2
flexibility;egiluvchanlik;noun;B2
workout;trening;noun;A2
spectator;ko'ruvchi;noun;B1
fan;muxlis;noun;A1
sportsmanship;sport axloqi;noun;C1
court;kort;noun;A2
track;yo'lak;noun;A2
pool;basseyn;noun;A1
gym;sport zali;noun;A2
club;klub;noun;A1
olympics;olimpiya o'yinlari;noun;B1
olympic;olimpiya;adjective;B1
record;rekord;noun;A2
final;final;noun;A2
semifinal;yarim final;noun;B2
qualifier;saralash;noun;B2
playoff;pley-off;noun;B2
tie;durang;noun;B2
scoreboard;hisob taxtasi;noun;B2
whistle;hushtak;noun;A2
penalty;penalti;noun;A2
foul;qoidabuzarlik;noun;B2
teamwork;jamoaviy ish;noun;B2
tactic;taktika;noun;B2
drill;qayta mashq;noun;B2
warmup;tayyorgarlik;noun;B2
stretch;cho'zilish;noun;B2
lifting;og'irlik ko'tarish;noun;B1
weight;og'irlik;noun;A2
weightlifting;og'irlik ko'tarish;noun;B2
bodybuilding;bodybuilding;noun;B2
yoga;yoga;noun;A2
pilates;pilates;noun;B2
aerobics;aerobika;noun;B2
fencing;qilichbozlik;noun;C1
archery;kamonbozlik;noun;B2
shooting;o'q otish;noun;A2
equestrian;ot chavandozligi;noun;C1
rowing;eshkak eshish;noun;B2
diving;suvga sho'ng'ish;noun;A2
waterpolo;vaterpolo;noun;C1
handball;gandbol;noun;A2
netball;netbol;noun;C1
softball;softbol;noun;C1
lacrosse;lakros;noun;C1
pingpong;ping-pong;noun;A2
darts;darts;noun;B2
billiards;bilyard;noun;B2
snooker;snuker;noun;C1
chess;shaxmat;noun;A1
checkers;shashka;noun;A2
poker;poker;noun;A2
dominoes;domino;noun;A2
scrabble;skrabl;noun;C1
sprint;tezkor yugurish;noun;B2
marathon;marafon;noun;B1
relay;estafeta;noun;B2
hurdles~;to'siqlar;noun;C1
jump;sakrash;noun;A2
throw;otish;noun;A2
lift;ko'tarish;noun;A2
reflex;refleks;noun;B2
reaction;reaktsiya;noun;B1
timing;vaqtlanish;noun;B2
focus;e'tibor;noun;B1
motivation;motivatsiya;noun;B2
determination;qat'iylik;noun;B2
spirit;ma'naviyat;noun;B2
fairplay;halol o'yin;noun;C1
""")

_add("media", """
newspaper;gazeta;noun;A1
reporter;muhbir;noun;B1
editor;muharrir;noun;B2
publisher;noshi;noun;B2
press;matbuot;noun;B1
column;ustun;noun;B2
feature;reportaj;noun;B2
story;hikoya;noun;A2
documentary;hujjatli film;noun;B2
series;serial;noun;B1
episode;epizod;noun;B2
channel;kanal;noun;A1
radio;radio;noun;A1
television;televideniye;noun;A1
streaming;striming;noun;B2
subscriber;obonachi;noun;B2
viewer;ko'ruvchi;noun;B1
advertisement;reklama;noun;A2
advert;reklama;noun;B2
commercial;reklama roligi;noun;B2
campaign;kampaniya;noun;B2
sponsor;homiy;noun;B1
publicity;ommaviy e'tibor;noun;C1
propaganda;targ'ibot;noun;C1
source;manba;noun;B1
comment;izoh;noun;A2
commentary;sharh;noun;B2
editorial;tahririy maqola;noun;C1
gossip;g'iybat;noun;B2
rumor;mish-mish;noun;B2
influencer;influenser;noun;B2
viral;mashhur bo'lgan;adjective;B2
trend;tendensiya;noun;B1
hashtag;heshteg;noun;B2
coverage;qamrov;noun;C1
expose;fosh qilish;noun;C1
scandal;janjal;noun;B2
censorship;tsenzura;noun;C1
newsroom;tahririyat;noun;C1
copywriter;kopirayter;noun;C1
proofreader;korrektor;noun;C1
printing;chop etish;noun;A2
print;bosma;noun;A1
publication;nashr;noun;B2
issue;son;noun;B1
volume;jild;noun;B2
edition;tahrir;noun;B2
subscription;obona;noun;B2
feed;lenta;noun;B2
timeline;xronika;noun;C1
tweet;tvit;noun;B2
like;layk;noun;A2
follow;ergashish;noun;A2
mute;ovozsizlantirish;noun;B2
filter;filtr;noun;B2
tag;yorliq;noun;B2
caption;taglavha;noun;C1
layout;tartib;noun;C1
graphic;grafik;adjective;B1
illustration;illustratsiya;noun;B2
photograph;surat;noun;A2
photo;surat;noun;A1
image;tasvir;noun;A2
clip;klip;noun;A2
trailer;treyler;noun;B1
preview;tizer;noun;B2
release;chiqarish;noun;B2
premiere;premyera;noun;B2
rating;reyting;noun;B1
critic;tanqidchi;noun;B2
criticism;tanqid;noun;B2
satire;satira;noun;C1
cartoon;karikatura;noun;A2
comic;komiks;noun;B2
meme;mem;noun;B2
streamer;strimer;noun;B2
podcaster;podkast muallifi;noun;C1
broadcaster;translyator;noun;C1
frequency;chastota;noun;B2
antenna;antenna;noun;B2
""")
_add("emotions", """
sad;g'amgin;adjective;A1
angry;g'azablangan;adjective;A1
afraid;qo'rqqan;adjective;A1
scared;qo'rqqan;adjective;A1
bored;zerikkan;adjective;A1
tired;charchagan;adjective;A1
lonely;yolg'iz;adjective;A1
jealous;rashkli;adjective;A2
envious;hasadli;adjective;A2
curious;qiziquvchan;adjective;A2
surprised;hayron bo'lgan;adjective;A1
shocked;hayratda qolgan;adjective;A2
embarrassed;uyalgan;adjective;A2
ashamed;uyalgan;adjective;A2
guilty;aybdor;adjective;A2
delighted;juda xursand;adjective;A2
pleased;mamnun;adjective;A2
content;qanoatlangan;adjective;B1
miserable;azobli;adjective;B1
depressed;tushkun;adjective;B2
anxious;tashvishli;adjective;B1
tense;tarang;adjective;B1
relaxed;taskinlangan;adjective;A2
cheerful;kayfiyati ko'tarinki;adjective;A2
gloomy;qayg'uli;adjective;B1
furious;g'azabli;adjective;B2
annoyed;bezovta qilingan;adjective;A2
irritated;achchiqlangan;adjective;A2
frustrated;ezilgan;adjective;B2
confused;sarosimaga tushgan;adjective;A2
puzzled;hayron;adjective;A2
amazed;hayratlangan;adjective;A2
astonished;hayratda qolgan;adjective;B2
terrified;qattiq qo'rqqan;adjective;B2
hopeful;umidli;adjective;A2
hopeless;umidsiz;adjective;A2
desperate;juda umidsiz;adjective;B2
homesick;uydan sog'inch;adjective;B1
nostalgic;nostaljik;adjective;C1
sentimental;sentimental;adjective;C1
affectionate;mehribon;adjective;B1
loving;sevuvchi;adjective;A2
hateful;nafratli;adjective;B2
resentful;norozi;adjective;C1
bitter;achchiq;adjective;B1
spiteful;yomon niyatli;adjective;C1
compassionate;mehribon;adjective;C1
sympathetic;hamdard;adjective;B2
empathetic;empatik;adjective;C1
indifferent;be'parvo;adjective;B2
apathetic;be'parvo;adjective;C1
passionate;ehtirosli;adjective;B2
eager;intiluvchan;adjective;A2
keen;intiluvchan;adjective;B1
willing;tayyor;adjective;A2
reluctant;istamaydigan;adjective;B2
hesitant;qaror qilolmaydigan;adjective;B2
determined;qat'iy;adjective;B2
stubborn;o'jar;adjective;A2
brave;botir;adjective;A1
cowardly;qo'rqoq;adjective;B2
fearless;qo'rqmas;adjective;B2
bold;dadil;adjective;B1
timid;qo'rqoq;adjective;B1
cautious;ehtiyotkor;adjective;B1
reckless;ehtiyotsiz;adjective;B2
optimistic;optimist;adjective;B1
pessimistic;pessimist;adjective;B1
realistic;realist;adjective;B1
idealistic;idealist;adjective;B2
shy;uyatchan;adjective;A1
sensitive;sezgir;adjective;B1
thoughtful;e'tiborli;adjective;B1
considerate;e'tiborli;adjective;B2
careless;e'tiborsiz;adjective;A2
meticulous;juda ehtiyotkor;adjective;C1
organized;tartibli;adjective;A2
messy;tartibsiz;adjective;A1
neat;ozoda;adjective;A1
sloppy;pala-partish;adjective;B2
disciplined;intizomli;adjective;B1
spontaneous;spontan;adjective;C1
predictable;oldindan bilinadigan;adjective;C1
unpredictable;oldindan bilib bo'lmaydigan;adjective;C1
charismatic;jozibali;adjective;C1
authoritative;obro'li;adjective;C1
dominant;ustun;adjective;B2
submissive;bo'ysunuvchan;adjective;C1
assertive;o'z fikrini himoya qiluvchi;adjective;C1
emotional;hissiy;adjective;B1
rational;ratsional;adjective;B2
irrational;irratsional;adjective;C1
sincere;samimiy;adjective;B1
insincere;samimiy emas;adjective;C1
genuine;haqiqiy;adjective;B1
fake;soxta;adjective;A2
loyal;sodiq;adjective;B1
disloyal;besodiq;adjective;C1
affection;mehr;noun;C1
gratitude;minnatdorchilik;noun;B2
sorrow;qayg'u;noun;B2
joy;quvonch;noun;A1
grief;motam;noun;C1
anger;g'azab;noun;A1
fear;qo'rquv;noun;A1
love;sevgi;noun;A1
hate;nafrat;noun;A1
hope;umid;noun;A1
despair;umidsizlik;noun;C1
pride;g'urur;noun;B1
shame;uyat;noun;B1
guilt;ayb;noun;B2
pity;achinish;noun;B2
mercy;shafqat;noun;C1
envy;rashk;noun;B2
jealousy;rashk;noun;B2
curiosity;qiziqish;noun;B1
surprise;hayrat;noun;A2
wonder;mo'jiza;noun;B1
awe;tahsin;noun;C1
respect;hurmat;noun;A2
admiration;tahsin;noun;B2
dislike;yoqtirmaslik;noun;A2
resentment;norozilik;noun;C1
bitterness;achchiqlik;noun;C1
melancholy;g'amginlik;noun;C1
serenity;osoyishtalik;noun;C1
contentment;qanoat;noun;C1
satisfaction;qoniqish;noun;B2
frustration;ezilish;noun;C1
irritation;achchiqlanish;noun;C1
nervousness;asabiylik;noun;B2
""")

_add("personality", """
honest;halol;adjective;A1
dishonest;nohalol;adjective;A2
kind;mehribon;adjective;A1
rude;qo'pol;adjective;A2
polite;odobli;adjective;A2
generous;saxiy;adjective;B1
selfish;xudbin;adjective;B1
humble;kamtar;adjective;B2
arrogant;mag'rur;adjective;B2
modest;kamtar;adjective;B1
patient;sabrli;adjective;A2
impatient;sabrsiz;adjective;A2
reliable;ishonchli;adjective;B1
unreliable;ishonchsiz;adjective;B2
responsible;mas'uliyatli;adjective;B1
irresponsible;mas'uliyatsiz;adjective;B2
punctual;o'z vaqtida;adjective;B2
lazy;dangasa;adjective;A1
hardworking;mehnatsevar;adjective;A2
clever;aqlli;adjective;A1
smart;aqlli;adjective;A1
stupid;ahmoq;adjective;A1
foolish;ahmoqona;adjective;A2
wise;donishmand;adjective;B1
silly;ahmoq;adjective;A1
witty;o'tkir zehnli;adjective;C1
humorous;hazilkash;adjective;B2
serious;jiddiy;adjective;A1
talkative;so'zchan;adjective;A2
quiet;jim;adjective;A1
outgoing;muloqotchan;adjective;B1
extroverted;ekstravert;adjective;C1
introverted;introvert;adjective;C1
sociable;muloqotchan;adjective;B2
antisocial;antisotsial;adjective;C1
trustworthy;ishonchli;adjective;B2
suspicious;gumonkor;adjective;B2
skeptical;shubhali;adjective;C1
naive;sodda;adjective;C1
cunning;makkor;adjective;C1
sly;makkor;adjective;C1
crafty;makkor;adjective;C1
ambitious;intiluvchan;adjective;B2
greedy;ochko'z;adjective;B1
stingy;xasis;adjective;B2
thrifty;tejamkor;adjective;C1
pragmatic;pragmatik;adjective;C1
flexible;moslashuvchan;adjective;B2
adaptable;moslashuvchan;adjective;C1
resilient;bardoshli;adjective;C1
aggressive;tajovuzkor;adjective;B2
passive;passiv;adjective;B2
active;faol;adjective;A2
energetic;faol;adjective;A2
idle;ishlamaydigan;adjective;B2
diligent;tirishqoq;adjective;C1
persistent;qat'iy harakat qiluvchi;adjective;C1
conscientious;vijdonli;adjective;C1
scrupulous;vijdonli;adjective;C1
thorough;puxta;adjective;B2
careful;ehtiyotkor;adjective;A1
carefree;g'amsiz;adjective;B2
easygoing;yumshoq fe'l;adjective;C1
temperamental;tezkor kayfiyatli;adjective;C1
moody;kayfiyati o'zgaruvchan;adjective;B2
sulky;xafa bo'lib yuruvchi;adjective;C1
grumpy;g'udur;adjective;C1
lively;jonli;adjective;A2
dull;zerikarli;adjective;B1
boring;zerikarli;adjective;A1
interesting;qiziqarli;adjective;A1
funny;kulki;adjective;A1
sensible;esli;adjective;B2
rash;shoshqaloq;adjective;C1
impulsive;shoshqaloq;adjective;C1
mature;yetuk;adjective;B2
immature;yetilmagan;adjective;B2
childish;bolalarcha;adjective;B1
childlike;bolalarga xos;adjective;C1
elderly;keksa;adjective;A2
youthful;yosh;adjective;B2
friendly;do'stona;adjective;A1
unfriendly;do'stona emas;adjective;A2
hospitable;mehmondo'st;adjective;C1
cooperative;hamkorlikka tayyor;adjective;B2
obstinate;qaysar;adjective;C1
compliant;bo'ysunuvchi;adjective;C1
obedient;itoatkor;adjective;B1
disobedient;itoatsiz;adjective;B2
rebellious;qo'zg'olonchi;adjective;C1
independent;mustaqil;adjective;B1
dependent;qaram;adjective;B1
altruistic;fidoiy;adjective;C1
cruel;shafqatsiz;adjective;B1
brutal;vahshiy;adjective;B2
tender;muloyim;adjective;B1
rough;dag'al;adjective;B1
harsh;shafqatsiz;adjective;B2
mild;yumshoq;adjective;B1
moderate;mo'tadil;adjective;B2
extreme;ekstremal;adjective;B2
balanced;muvozanatli;adjective;B2
stable;barqaror;adjective;B2
unstable;nobarqaror;adjective;C1
consistent;izchil;adjective;C1
inconsistent;izchil emas;adjective;C1
methodical;tizimli;adjective;C1
systematic;tizimli;adjective;C1
chaotic;tartibsiz;adjective;B2
orderly;tartibli;adjective;B2
disorderly;tartibsiz;adjective;C1
efficient;samarali;adjective;B1
inefficient;samarasiz;adjective;C1
capable;qobiliyatli;adjective;B2
incapable;qobiliyatsiz;adjective;C1
competent;malakali;adjective;C1
incompetent;malakasiz;adjective;C1
talented;iqtidorli;adjective;B1
gifted;iqtidorli;adjective;B2
average;o'rtacha;adjective;A2
mediocre;o'rtacha;adjective;C1
outstanding;alohida;adjective;B2
exceptional;alohida;adjective;C1
ordinary;oddiy;adjective;A2
unique;o'ziga xos;adjective;B1
common;keng tarqalgan;adjective;A2
rare;kam uchraydigan;adjective;B1
""")
_add("academic", """
analysis;tahlil;noun;B2
synthesis;sintez;noun;C1
critique;tanqid;noun;C1
hypothesis;gipoteza;noun;C1
theory;nazariya;noun;B2
evidence;dalil;noun;B2
argument;dalil;noun;B2
premise;asos;noun;C1
conclusion;xulosa;noun;B2
inference;xulosa;noun;C1
deduction;deduktsiya;noun;C1
induction;induktsiya;noun;C1
methodology;metodologiya;noun;C1
framework;asos;noun;C1
paradigm;paradigma;noun;C1
phenomenon;hodisa;noun;C1
empirical;empirik;adjective;C1
theoretical;nazariy;adjective;C1
conceptual;konseptual;adjective;C1
abstract;mavhum;adjective;C1
concrete;aniq;adjective;B2
objective;obyektiv;adjective;C1
subjective;subyektiv;adjective;C1
valid;asosli;adjective;B2
validity;asoslilik;noun;C1
credible;ishonarli;adjective;C1
bias;tarafkashlik;noun;C1
biased;tarafkash;adjective;C1
rigorous;puxta;adjective;C1
comprehensive;keng qamrovli;adjective;C1
succinct;lo'nda;adjective;C1
concise;qisqa;adjective;C1
elaborate;batafsil;adjective;C1
expand;kengaytirmoq;verb;B2
contrast;qarama-qarshilik;noun;B2
compare;taqqoslamoq;verb;B1
correlate;bog'lamoq;verb;C1
correlation;o'zaro bog'liqlik;noun;C1
causal;sababiy;adjective;C1
cause;sabab;noun;B1
effect;natija;noun;B1
implication;oqibat;noun;C1
significance;ahamiyat;noun;C1
relevant;tegishli;adjective;B2
irrelevant;tegishsiz;adjective;C1
perspective;nuqtai nazar;noun;B2
viewpoint;nuqtai nazar;noun;C1
stance;pozitsiya;noun;C1
citation;iqtibos;noun;C1
reference;havola;noun;B2
bibliography;adabiyotlar ro'yxati;noun;C1
plagiarism;plagiat;noun;C1
interpret;talqin qilmoq;verb;C1
interpretation;talqin;noun;C1
clarify;aniqlamoq;verb;B2
justify;asoslamoq;verb;C1
refute;inkor etmoq;verb;C1
rebut;inkor etmoq;verb;C1
contradict;zid bo'lmoq;verb;C1
consistency;izchillik;noun;C1
coherent;izchil;adjective;C1
cohesion;uyushqoqlik;noun;C1
nuance;noans;noun;C1
ambiguity;noaniqlik;noun;C1
ambiguous;noaniq;adjective;C1
explicit;aniq;adjective;B2
implicit;yashirin;adjective;C1
assumption;faraz;noun;C1
assert;da'vo qilmoq;verb;C1
claim;da'vo;noun;C1
counterargument;qarshi dalil;noun;C1
qualitative;sifat;adjective;C1
quantitative;miqdor;adjective;C1
method;usul;noun;B1
procedure;protsedura;noun;C1
process;jarayon;noun;B1
approach;yondashuv;noun;C1
technique;usul;noun;B2
synthesize;birlashtirmoq;verb;C1
deduce;xulosa chiqarmoq;verb;C1
infer;xulosa chiqarmoq;verb;C1
generalize;umumlashtirmoq;verb;C1
specify;aniqlashtirmoq;verb;B2
distinguish;farqlamoq;verb;B2
differentiate;farqlamoq;verb;C1
identify;aniqlamoq;verb;B2
define;ta'riflamoq;verb;B2
classify;tasniflamoq;verb;C1
categorize;toifalamoq;verb;C1
quantify;miqdorlamoq;verb;C1
verify;tasdiqlamoq;verb;B2
disprove;inkor etmoq;verb;C1
challenge;qarshi chiqmoq;verb;B2
support;qo'llab-quvvatlamoq;verb;B1
undermine;zaiflatmoq;verb;C1
reinforce;kuchaytirmoq;verb;C1
indicate;ko'rsatmoq;verb;B2
demonstrate;namoyish etmoq;verb;B2
illustrate;misol bilan tushuntirmoq;verb;C1
exemplify;misol keltirmoq;verb;C1
cite;iqtibos keltirmoq;verb;C1
acknowledge;tan olmoq;verb;B2
admit;tan olmoq;verb;B2
concede;iro qilmoq;verb;C1
rebuttal;raddiya;noun;C1
counterclaim;qarshi da'vo;noun;C1
grounds;asoslar;noun;C1
basis;asos;noun;B2
core;yadro;noun;B2
fundamental;asosiy;adjective;C1
underlying;asosiy;adjective;C1
primary;asosiy;adjective;B1
secondary;ikkinchi darajali;adjective;B2
ancillary;qo'shimcha;adjective;C1
supplementary;qo'shimcha;adjective;C1
substantive;mohiyatli;adjective;C1
trivial;ahamiyatsiz;adjective;C1
pertinent;tegishli;adjective;C1
salient;muhim;adjective;C1
crucial;hal qiluvchi;adjective;C1
pivotal;hal qiluvchi;adjective;C1
vital;hayotiy;adjective;B2
essential;muhim;adjective;B1
significant;muhim;adjective;B2
marginal;kam ahamiyatli;adjective;C1
potential;ehtimoliy;adjective;B2
plausible;ishonarli;adjective;C1
implausible;ishonarsiz;adjective;C1
reasonable;oqilona;adjective;B1
unreasonable;nooqilona;adjective;B2
logical;mantiqiy;adjective;B2
illogical;mantiqsiz;adjective;C1
incoherent;izchil emas;adjective;C1
random;tasodifiy;adjective;B2
arbitrary;ixtiyoriy;adjective;C1
neutral;neytral;adjective;C1
unbiased;tarafkash emas;adjective;C1
detached;be'taraf;adjective;C1
detachment;be'taraflik;noun;C1
dispassionate;be'taraf;adjective;C1
appraisal;baholash;noun;C1
scrutiny;sinchkovlik;noun;C1
examination;tekshiruv;noun;B2
probe;surov;noun;C1
inquiry;tadqiqot;noun;C1
""")

_add("business", """
company;kompaniya;noun;A2
firm;firma;noun;B1
corporation;korporatsiya;noun;B2
enterprise;korxona;noun;B2
startup;startap;noun;B2
industry;sanoat;noun;B1
sector;sektor;noun;B2
demand;talab;noun;B2
supply;ta'minot;noun;B2
competition;raqobat;noun;B1
competitor;raqobatchi;noun;B2
monopoly;monopoliya;noun;C1
margin;marja;noun;C1
overhead;umumiy xarajat;noun;C1
capital;kapital;noun;B2
asset;aktiv;noun;B2
liability;majburiat;noun;C1
equity;ulush;noun;C1
projection;prognoz;noun;B2
mission;missiya;noun;B2
vision;qarash;noun;B2
brand;brend;noun;B1
trademark;tovar belgisi;noun;C1
patent;patent;noun;B2
copyright;mualliflik huquqi;noun;C1
franchise;franchayz;noun;C1
merger;birlashish;noun;C1
acquisition;sotib olish;noun;C1
takeover;egallash;noun;C1
shareholder;aktsiyador;noun;C1
investor;investor;noun;B2
stakeholder;manfaatdor tomon;noun;C1
board;kengash;noun;B2
executive;rahbar;noun;C1
ceo;bosh direktor;noun;C1
governance;korporativ boshqaruv;noun;C1
compliance;talablarga rioya qilish;noun;C1
accounting;buxgalteriya;noun;B2
bookkeeping;buxgalteriya hisobi;noun;C1
ledger;buxgalteriya kitobi;noun;C1
negotiator;muzokarachi;noun;C1
clause;modda;noun;C1
agreement;kelishuv;noun;B1
partnership;hamkorlik;noun;B2
vendor;yetkazib beruvchi;noun;C1
supplier;yetkazib beruvchi;noun;B2
distributor;tarqatuvchi;noun;B2
wholesaler;ulgurji sotuvchi;noun;B2
retailer;chakana sotuvchi;noun;B2
consumer;iste'molchi;noun;B2
demographic;demografik;adjective;C1
packaging;qadoqlash;noun;B2
logistics;logistika;noun;C1
inventory;ombor zaxirasi;noun;C1
shipment;jo'natma;noun;B2
delivery;yetkazib berish;noun;B1
export;eksport;noun;B1
import;import;noun;B1
tariff;tarif;noun;C1
trade;savdo;noun;B1
commerce;tijorat;noun;C1
entrepreneur;tadbirkor;noun;C1
innovation;innovatsiya;noun;C1
disruption;bozorni o'zgartirish;noun;C1
scalability;kengaytirish imkoniyati;noun;C1
outsourcing;autsorsing;noun;C1
expansion;kengayish;noun;B2
diversification;diversifikatsiya;noun;C1
liquidity;likvidlik;noun;C1
solvency;to'lov qobiliyati;noun;C1
valuation;qiymat baholash;noun;C1
stake;manfaat;noun;C1
divestment;aktivlardan voz kechish;noun;C1
hedging;xavfni kamaytirish;noun;C1
speculation;spekulyatsiya;noun;C1
arbitrage;arbitraj;noun;C1
benchmark;o'lchov me'yori;noun;C1
optimization;optimallashtirish;noun;C1
streamline;soddalashtirmoq;verb;C1
standard;standart;noun;B1
quality;sifat;noun;A2
quantity;miqdor;noun;B1
specification;spetsifikatsiya;noun;C1
requirement;talab;noun;B2
criteria;mezonlar;noun;C1
metric;metrika;noun;C1
benefit;foyda;noun;B1
drawback;kamchilik;noun;B2
risk;xavf;noun;B1
hazard;xavf;noun;C1
opportunity;imkoniyat;noun;B1
threat;tahdid;noun;B2
roadmap;yo'l xaritasi;noun;C1
milestone;muhim bosqich;noun;C1
deliverable;topshiriq natijasi;noun;C1
workflow;ish jarayoni;noun;C1
turnover;aylanma;noun;B2
throughput;o'tkazuvchanlik;noun;C1
capacity;sig'im;noun;B2
utilization;foydalanish darajasi;noun;C1
bottleneck;tiqin joy;noun;C1
contingency;zaxira rejasi;noun;C1
adaptability;moslashuvchanlik;noun;C1
sustainability;barqarorlik;noun;C1
ethics;etika;noun;C1
transparency;shaffoflik;noun;C1
accountability;hisobdorlik;noun;C1
""")
_add("law", """
law;qonun;noun;A2
legal;huquqiy;adjective;B1
illegal;noqonuniy;adjective;B1
court;sud;noun;A2
jury;sud hakamlari;noun;C1
attorney;advokat;noun;C1
prosecutor;prokuror;noun;C1
defendant;sudlanuvchi;noun;C1
plaintiff;da'vogar;noun;C1
testimony;guvohlik;noun;C1
verdict;hukm;noun;C1
sentence;jazo;noun;B2
crime;jinoyat;noun;A2
criminal;jinoyatchi;noun;B1
theft;o'g'irlik;noun;B1
robbery;talonchilik;noun;B2
fraud;firibgarlik;noun;C1
assault;hujum;noun;B2
murder;qotillik;noun;A2
rape;nomusga tegish;noun;C1
arrest;hibsga olish;noun;B2
charge;ayblov;noun;C1
sue;da'vo qilmoq;verb;C1
lawsuit;sud ishi;noun;C1
trial;sud;noun;B2
hearing;sud majlisi;noun;C1
appeal;apellyatsiya;noun;C1
ruling;qaror;noun;C1
decree;farmon;noun;C1
statute;statut;noun;C1
regulation;tartibga solish;noun;C1
legislation;qonunchilik;noun;C1
constitution;konstitutsiya;noun;B2
amendment;o'zgartirish;noun;C1
treaty;xalqaro shartnoma;noun;C1
breach;buzish;noun;C1
violation;buzilish;noun;B2
negligence;be'parvolik;noun;C1
fault;ayb;noun;B2
culprit;jinoyatchi;noun;C1
innocent;begunoh;adjective;B2
punish;jazolamoq;verb;B2
punishment;jazo;noun;B2
fine;jarima;noun;B1
jail;qamoqxona;noun;B1
parole;shartli ozod qilish;noun;C1
probation;sinov muddati;noun;C1
bail;garov;noun;C1
justice;adolat;noun;B1
injustice;adolatsizlik;noun;C1
fair;adolatli;adjective;A2
unfair;adolatsiz;adjective;A2
equality;tenglik;noun;B2
liberty;erkinlik;noun;C1
freedom;ozodlik;noun;A2
obligation;majburiat;noun;C1
duty;burch;noun;B1
authority;hokimiyat;noun;B2
jurisdiction;yurisdiktsiya;noun;C1
courtroom;sud zali;noun;C1
litigation;sudlashish;noun;C1
arbitration;arbitraj;noun;C1
mediation;vositachilik;noun;C1
settlement;kelishuv;noun;B2
compensation;kompensatsiya;noun;C1
damages;tovon;noun;C1
burglary;o'g'irlik;noun;C1
vandalism;vandalizm;noun;C1
bribery;poraxo'rlik;noun;C1
corruption;korruptsiya;noun;C1
embezzlement;o'zlashtirish;noun;C1
counterfeiting;soxtakorlik;noun;C1
smuggling;kontrabanda;noun;C1
trafficking;noqonuniy savdo;noun;C1
homicide;qotillik;noun;C1
manslaughter;qasdsiz qotillik;noun;C1
kidnapping;garovga olish;noun;C1
abduction;majburiy olib ketish;noun;C1
harassment;ta'qib;noun;C1
discrimination;kamsitish;noun;C1
defamation;obro'ga tegish;noun;C1
slander;tuhmat;noun;C1
libel;yozma tuhmat;noun;C1
perjury;yolg'on guvohlik;noun;C1
contempt;hurmatsizlik;noun;C1
indictment;ayblov xulosasi;noun;C1
acquittal;oqlanish;noun;C1
conviction;ayblov;noun;C1
exoneration;oqlanish;noun;C1
restitution;tovon;noun;C1
custody;hibs;noun;C1
detention;ushlab turish;noun;C1
extradition;ekstraditsiya;noun;C1
deportation;deportatsiya;noun;C1
asylum;boshpana;noun;C1
refugee;qochqin;noun;B2
migrant;muhojir;noun;B2
naturalization;fuqarolik olish;noun;C1
citizenship;fuqarolik;noun;B2
statelessness;fuqarosizlik;noun;C1
privacy;maxfiylik;noun;C1
confidentiality;maxfiylik;noun;C1
disclosure;oshkor qilish;noun;C1
consent;rozilik;noun;B2
testament;vasiyatnoma;noun;C1
will;vasiyat;noun;B2
heir;merosxor;noun;C1
inheritance;meros;noun;B2
notary;notarius;noun;C1
affidavit;yozma guvohlik;noun;C1
deposition;ko'rsatma;noun;C1
subpoena;sud chaqiruvi;noun;C1
summons;chaqiruv;noun;C1
complaint;shikoyat;noun;B2
petition;ariza;noun;C1
motion;sud taklifi;noun;C1
objection;e'tiroz;noun;C1
enforce;ijro etmoq;verb;C1
enact;qonun chiqarmoq;verb;C1
repeal;bekor qilmoq;verb;C1
amend;o'zgartirmoq;verb;B2
ratify;tasdiqlamoq;verb;C1
sanction;sanksiya;noun;C1
exempt;istisno;adjective;C1
exemption;istisno;noun;C1
liable;javobgar;adjective;C1
accountable;hisobdor;adjective;C1
culpable;aybdor;adjective;C1
negligent;be'parvo;adjective;C1
willful;atayin;adjective;C1
malicious;yomon niyatli;adjective;C1
fraudulent;soxta;adjective;C1
legitimate;qonuniy;adjective;C1
legitimacy;qonuniylik;noun;C1
unlawful;noqonuniy;adjective;C1
constitutional;konstitutsiyaviy;adjective;C1
statutory;statut bo'yicha;adjective;C1
judicial;sudga oid;adjective;C1
legislative;qonun chiqaruvchi;adjective;C1
administrative;ma'muriy;adjective;C1
civil;fuqarolik;adjective;B2
""")

_add("science", """
science;fan;noun;A1
biology;biologiya;noun;A2
chemistry;kimyo;noun;A2
physics;fizika;noun;A2
mathematics;matematika;noun;A2
geography;geografiya;noun;A2
astronomy;astronomiya;noun;B1
geology;geologiya;noun;B2
botany;botanika;noun;B2
zoology;zoologiya;noun;B2
measurement;o'lchash;noun;B1
unit;birlik;noun;B1
variable;o'zgaruvchi;noun;C1
constant;konstanta;noun;C1
formula;formula;noun;B1
equation;tenglama;noun;B1
calculation;hisoblash;noun;B1
molecule;molekula;noun;B2
atom;atom;noun;A2
electron;elektron;noun;B2
proton;proton;noun;B2
neutron;neytron;noun;C1
nucleus;yadro;noun;B2
cell;hujayra;noun;A2
gene;gen;noun;B2
enzyme;ferment;noun;C1
organism;organizm;noun;B2
species;tur;noun;B2
evolution;evolyutsiya;noun;B2
gravity;gravitatsiya;noun;B1
force;kuch;noun;A2
energy;energiya;noun;A2
mass;massa;noun;B1
velocity;tezlik;noun;B2
acceleration;tezlashish;noun;B2
pressure;bosim;noun;B1
volume;hajm;noun;B1
density;zichlik;noun;B2
solution;eritma;noun;B1
acid;kislota;noun;B1
base;ishqor;noun;B1
catalyst;katalizator;noun;C1
compound;birikma;noun;B2
mixture;aralashma;noun;B1
element;element;noun;B1
planet;sayyora;noun;A2
galaxy;galaktika;noun;B2
universe;koinot;noun;A2
orbit;orbita;noun;B2
telescope;teleskop;noun;B1
microscope;mikroskop;noun;B1
satellite;yo'ldosh;noun;B2
radiation;radiatsiya;noun;B2
nuclear;yadroviy;adjective;C1
quantum;kvant;noun;C1
particle;zarracha;noun;C1
wave;to'lqin;noun;B1
magnetic;magnit;adjective;B1
current;oqim;noun;B1
voltage;kuchlanish;noun;B2
model;namuna;noun;B1
simulation;simulyatsiya;noun;C1
statistic;ko'rsatkich;noun;C1
statistics;statistika;noun;B2
probability;ehtimollik;noun;C1
percentage;foiz;noun;A2
ratio;nisbat;noun;B2
proportion;proportsiya;noun;C1
median;mediana;noun;C1
deviation;chetlashish;noun;C1
survey;so'rov;noun;B2
apparat;qurilma;noun;C1
instrument;asbob;noun;B1
scale;shkala;noun;B2
calibration;kalibrlash;noun;C1
precision;aniqlik;noun;C1
accuracy;to'g'rilik;noun;C1
tolerance;ruxsat etilgan chegara;noun;C1
error;xato;noun;A2
fission;yadro bo'linishi;noun;C1
fusion;termoyadro sintezi;noun;C1
isotope;izotop;noun;C1
radioactive;radioaktiv;adjective;C1
half-life;yarim yemirilish davri;noun;C1
photosynthesis;fotosintez;noun;C1
respiration;nafas olish;noun;B2
digestion;ovqat hazm qilish;noun;B2
metabolism;metabolizm;noun;C1
heredity;irsiyat;noun;C1
mutation;mutatsiya;noun;C1
adaptation;moslashish;noun;C1
speciation;turlanish;noun;C1
biome;biom;noun;C1
symbiosis;simbioz;noun;C1
predation;yirtqichlik;noun;C1
niche;ekologik joy;noun;C1
succession;o'zgarish ketma-ketligi;noun;C1
sediment;cho'kindi;noun;C1
fossil;qazilma;noun;B2
stratum;qatlam;noun;C1
tectonic;tektonik;adjective;C1
seismic;seysmik;adjective;C1
atmosphere;atmosfera;noun;B2
hydrosphere;gidrosfera;noun;C1
biosphere;biosfera;noun;C1
litosfera;litosfera;noun;C1
solar;quyosh;adjective;B1
lunar;oy;adjective;B1
stellar;yulduz;adjective;C1
interstellar;yulduzlararo;adjective;C1
cosmic;kosmik;adjective;C1
astronomical;astronomik;adjective;C1
optical;optik;adjective;C1
thermal;issiqlik;adjective;B2
chemical;kimyoviy;adjective;B1
biological;biologik;adjective;B2
geological;geologik;adjective;C1
mathematical;matematik;adjective;B2
statistical;statistik;adjective;C1
experimental;tajribaviy;adjective;C1
computational;hisoblash;adjective;C1
interdisciplinary;fanlararo;adjective;C1
groundbreaking;yangi bosqich ochuvchi;adjective;C1
novel;yangi;adjective;B2
obsolete;eskirgan;adjective;C1
emerging;rivojlanayotgan;adjective;C1
""")

_add("arts", """
art;san'at;noun;A1
painting;rasm;noun;A2
drawing;rasm chizish;noun;A1
sketch;eskiz;noun;B1
portrait;portret;noun;A2
landscape;manzara;noun;A2
gallery;galereya;noun;B2
exhibition;ko'rgazma;noun;B2
music;musiqa;noun;A1
song;qo'shiq;noun;A1
melody;melodiya;noun;A2
rhythm;ritm;noun;A2
harmony;garmoniya;noun;B2
piano;piano;noun;A1
violin;skripka;noun;A2
guitar;gitara;noun;A1
drum;baraban;noun;A2
flute;fleyta;noun;B1
orchestra;orkestr;noun;A2
concert;konsert;noun;A1
composition;kompozitsiya;noun;C1
dance;raqs;noun;A1
ballet;balet;noun;A2
actress;aktrisa;noun;A2
performance;ijro;noun;B2
script;stsenariy;noun;B2
playwright;dramaturg;noun;C1
novel;roman;noun;A2
author;muallif;noun;A2
poetry;she'riyat;noun;B2
genre;janr;noun;C1
fiction;badiiy asar;noun;C1
nonfiction;hujjatli adabiyot;noun;C1
biography;tarjimai hol;noun;B2
aesthetic;estetik;adjective;C1
design;dizayn;noun;A2
designer;dizayner;noun;A2
craft;qo'l hunari;noun;B2
handicraft;hunarmandchilik;noun;C1
pottery;sopolchilik;noun;B2
photography;fotografiya;noun;A2
screenplay;stsenariy;noun;C1
animation;animatsiya;noun;B2
comedy;komediya;noun;A2
tragedy;fojia;noun;B2
drama;drama;noun;A2
choreography;xoreografiya;noun;C1
choreographer;xoreograf;noun;C1
stage;sahna;noun;A2
rehearsal;repetitsiya;noun;B2
makeup;bo'yanish;noun;A2
lighting;yoritish;noun;B2
sound;tovush;noun;A1
acoustic;akustik;adjective;C1
amplify;kuchaytirmoq;verb;C1
perform;ijro etmoq;verb;B1
compose;bastalamoq;verb;B2
conduct;dirijyorlik qilmoq;verb;C1
rehearse;mashq qilmoq;verb;B2
improvise;improvisatsiya qilmoq;verb;C1
improvised;improvisatsiya qilingan;adjective;C1
exhibit;namoyish etmoq;verb;C1
curate;ko'rgazma tashkil qilmoq;verb;C1
appreciate;qadrlamoq;verb;B2
criticize;tanqid qilmoq;verb;B2
inspire;ilham bermoq;verb;B2
inspired;ilhomlangan;adjective;B2
creative;ijodiy;adjective;B2
creativity;ijodkorlik;noun;C1
imagination;tasavvur;noun;B2
imaginary;xayoliy;adjective;B2
fantasy;fantaziya;noun;B2
myth;afsona;noun;B2
legend;afsona;noun;B2
folklore;xalq og'zaki ijodi;noun;C1
epic;doston;noun;C1
irony;ironiya;noun;C1
symbol;timsol;noun;B2
symbolism;simvolizm;noun;C1
metaphor;metafora;noun;C1
simile;tashbeh;noun;C1
allegory;allegoriya;noun;C1
tone;ohang;noun;B2
mood;kayfiyat;noun;A2
masterpiece;shoh asar;noun;C1
sensation;sensatsiya;noun;C1
hit;mashhur asar;noun;A2
classic;klassik;adjective;B2
avantgarde;avangard;noun;C1
underground;yer osti madaniyati;noun;C1
mainstream;ommaviy;adjective;C1
subculture;submadaniyat;noun;C1
artifact;artefakt;noun;C1
antique;antik buyum;noun;C1
restoration;restavratsiya;noun;C1
preservation;saqlash;noun;C1
archive;arxiv;noun;B2
auction;auksion;noun;B2
collection;kolleksiya;noun;B1
collector;kolleksioner;noun;B2
amateur;havaskor;noun;B2
professional;professional;noun;B1
virtuoso;virtuoz;noun;C1
prodigy;vunderkind;noun;C1
inspiration;ilhom;noun;B2
""")
_add("advanced-phrases", """
in spite of;ga qaramay;phrase;C1
on behalf of;nomidan;phrase;C1
with regard to;bo'yicha;phrase;C1
in terms of;nuqtai nazaridan;phrase;C1
by virtue of;tufayli;phrase;C1
in the event of;yuz berganda;phrase;C1
provided that;sharti bilan;phrase;C1
assuming that;faraz qilinsa;phrase;C1
given that;hisobga olinsa;phrase;C1
insofar as;darajada;phrase;C1
even though;garchi;phrase;B2
as though;go'yo;phrase;C1
as if;go'yo;phrase;B2
in order to;maqsadida;phrase;B2
so as to;maqsadida;phrase;C1
for the sake of;hatiri;phrase;C1
in the process of;jarayonida;phrase;B2
on the verge of;bo'sag'asida;phrase;C1
at the expense of;hisobiga;phrase;C1
in the midst of;o'rtasida;phrase;C1
under the circumstances;bu sharoitlarda;phrase;B2
in light of;hisobga olib;phrase;C1
on the whole;umuman olganda;phrase;C1
by and large;umuman olganda;phrase;C1
all things considered;hamma narsani hisobga olganda;phrase;C1
that is to say;ya'ni;phrase;C1
needless to say;albatta;phrase;C1
to be honest;halol aytganda;phrase;B2
in other words;boshqacha aytganda;phrase;B2
for instance;masalan;phrase;B2
namely;ya'ni;phrase;C1
likewise;shuningdek;phrase;B2
similarly;shunga o'xshash tarzda;phrase;B2
conversely;aksicha;phrase;C1
alternatively;boshqacha qilib;phrase;C1
furthermore;bundan tashqari;phrase;C1
moreover;bundan ham muhimi;phrase;C1
additionally;qo'shimcha ravishda;phrase;C1
notwithstanding;qaramay;phrase;C1
albeit;garchi;phrase;C1
although;garchi;phrase;B2
whereas;holbuki;phrase;C1
since;chunki;phrase;B2
unless;bo'lmasa;phrase;B2
until;gacha;phrase;B2
even if;hatto agar;phrase;B2
in case;agar taqdirda;phrase;B2
supposing that;faraz qilaylikki;phrase;C1
in conclusion;xulosada;phrase;B2
to sum up;xulasalab;phrase;B2
in summary;qisqacha;phrase;B2
on balance;muvozanatni hisobga olsak;phrase;C1
having said that;shunga qaramay;phrase;C1
be that as it may;har qanday bo'lsa ham;phrase;C1
at any rate;har qalay;phrase;C1
in any case;har holda;phrase;B2
as a matter of fact;aslini olganda;phrase;C1
in practice;amalda;phrase;B2
in theory;nazariyada;phrase;B2
as far as i know;men bilishimcha;phrase;B2
to tell the truth;haqiqatni aytganda;phrase;B2
on the contrary;aksicha;phrase;C1
by contrast;farqli o'laroq;phrase;C1
in comparison;taqqoslashda;phrase;B2
compared with;bilan solishtirganda;phrase;B2
in the long run;uzoq muddatda;phrase;C1
in the short term;qisqa muddatda;phrase;C1
at first glance;bir qarashda;phrase;B2
on closer inspection;yaqindan tekshirganda;phrase;C1
with that in mind;buni hisobga olgan holda;phrase;C1
taking into account;hisobga olib;phrase;C1
bearing in mind;e'tiborda tutib;phrase;C1
make no mistake;hech shubha yo'q;phrase;C1
what is more;bundan ham muhimi;phrase;C1
even more so;ayniqsa;phrase;C1
not only;faqat emas;phrase;B2
but also;balki ham;phrase;B2
just as;xuddi shunday;phrase;B2
only then;shundagina;phrase;C1
not until;gacha emas;phrase;C1
now that;endi bo'lgani uchun;phrase;C1
seeing that;chunki;phrase;C1
in view of;hisobga olib;phrase;C1
owing to;tufayli;phrase;C1
due to;sababli;phrase;B2
thanks to;tufayli;phrase;B2
because of;sababli;phrase;B2
in connection with;munosabati bilan;phrase;C1
with reference to;bo'yicha;phrase;C1
with respect to;borasida;phrase;C1
regarding;haqida;phrase;B2
concerning;borasida;phrase;B2
as regards;haqida;phrase;C1
as for;haqida;phrase;B2
when it comes to;haqida gap ketganda;phrase;C1
speaking of;haqida gapirganda;phrase;C1
that said;shuni aytish kerakki;phrase;C1
on condition that;sharti bilan;phrase;C1
whether or not;bo'lsa ham bo'lmasa ham;phrase;C1
even so;shunga qaramay;phrase;C1
even then;unda ham;phrase;C1
all the same;baribir;phrase;C1
after all;oxir-oqibat;phrase;B2
above all;hammadan oldin;phrase;C1
first and foremost;eng avvalo;phrase;C1
last but not least;oxirgi, lekin kam ahamiyatli emas;phrase;C1
to begin with;avvalo;phrase;B2
to conclude;yakunlab;phrase;B2
in a nutshell;qisqa qilib;phrase;C1
to put it simply;oddiy qilib aytganda;phrase;C1
put another way;boshqa tomondan aytganda;phrase;C1
from my perspective;mening nuqtai nazarimdan;phrase;C1
from this standpoint;bu nuqtai nazardan;phrase;C1
from that angle;shu burchakdan;phrase;C1
in my view;mening fikrimcha;phrase;B2
it seems that;ko'rinishicha;phrase;B2
it is clear that;aniqki;phrase;B2
it is likely that;ehtimol;phrase;B2
it is unlikely that;ehtimol emas;phrase;C1
there is no doubt that;shubha yo'qki;phrase;C1
one might argue;ba'zilar dalil keltirishi mumkin;phrase;C1
it could be argued;dalil keltirish mumkin;phrase;C1
admittedly;e'tirof etish kerakki;phrase;C1
granted that;e'tirof etilgan holda;phrase;C1
while it is true that;to'g'ri bo'lsa ham;phrase;C1
for fear that;dan qo'rqib;phrase;C1
so that;shunday qilib;phrase;B2
lest;bo'lmasligi uchun;phrase;C1
in order not to;masligi uchun;phrase;C1
with a view to;maqsadida;phrase;C1
with the aim of;maqsadi bilan;phrase;C1
by means of;vositasida;phrase;C1
by dint of;kuchi bilan;phrase;C1
through the use of;foydalanish orqali;phrase;C1
in accordance with;ga muvofiq;phrase;C1
in compliance with;talablarga muvofiq;phrase;C1
in line with;mos holda;phrase;C1
in contrast with;farqli ravishda;phrase;C1
in relation to;bo'yicha;phrase;C1
in response to;javoban;phrase;C1
in reaction to;munosabat sifatida;phrase;C1
in the wake of;dan keyin;phrase;C1
on the grounds of;asosida;phrase;C1
on the basis of;asosida;phrase;C1
on the part of;tomondan;phrase;C1
on the side of;tomonda;phrase;C1
from the point of view of;nuqtai nazaridan;phrase;C1
taking that into account;buni hisobga olgan holda;phrase;C1
with this in mind;buni hisobga olgan holda;phrase;C1
as things stand;hozirgi holatda;phrase;C1
under these conditions;bu sharoitlarda;phrase;C1
in such a case;bunday holatda;phrase;C1
in that case;unda;phrase;B2
if so;agar shunday bo'lsa;phrase;B2
if not;agar unday bo'lmasa;phrase;B2
otherwise;aks holda;phrase;B2
""")
def _extend(category_id, text):
    _DATA[category_id].extend([line for line in text.strip().splitlines() if line.strip()])


_extend("travel", """
safari;safari;noun;B1
trek;piyoda sayohat;noun;B2
odyssey;uzun sayohat;noun;C1
pilgrimage;ziyorat;noun;C1
pilgrim;ziyoratchi;noun;C1
backpacker;ryukzakli sayyoh;noun;B2
wanderlust;sayohat ishtiyoqi;noun;C1
nomad;ko'chmanchi;noun;C1
nomadic;ko'chmanchi;adjective;C1
sightseer;sayyoh;noun;B2
traveler;sayyoh;noun;A2
lodging;turar joy;noun;B2
checkout;hisob-kitob;noun;B2
lobby;lobbi;noun;B1
suite;lyuks xona;noun;B2
occupancy;to'ldirish darajasi;noun;C1
vacancy;bo'sh joy;noun;C1
availability;mavjudlik;noun;C1
cancellation;bekor qilish;noun;B2
offseason;past mavsum;noun;C1
seasonal;mavsumiy;adjective;B2
altitude;balandlik;noun;B2
longitude;geografik uzunlik;noun;C1
latitude;geografik kenglik;noun;C1
equator;ekvator;noun;B2
hemisphere;yarim sharik;noun;C1
jetlag;vaqt farqi charchogi;noun;C1
postcard;pochta kartochkasi;noun;A2
stamp;marka;noun;A1
telegram;telegramma;noun;B2
""")

_extend("city", """
alley;tor ko'cha;noun;B2
boulevard;bulvar;noun;B2
slum;kambag'al mahalla;noun;C1
ghetto;geto;noun;C1
metropolis;metropol;noun;C1
megacity;megapolis;noun;C1
hamlet;qishloqcha;noun;B2
outskirts;shahar chetlari;noun;B2
centre;markaz;noun;A2
circus;sirk;noun;A2
planetarium;planetariy;noun;C1
observatory;rasadxona;noun;C1
philharmonic;filarmoniya;noun;C1
conservatory;konservatoriya;noun;C1
academy;akademiya;noun;B2
institute;institut;noun;B2
streetlight;ko'cha chirog'i;noun;B2
manhole;kanalizatsiya qopqog'i;noun;C1
""")

_extend("family", """
betrothed;unashgan;adjective;C1
bridegroom;kuyov;noun;C1
newlywed;yangi turmush qurgan;noun;C1
couple;juftlik;noun;A2
foster;vasiy;noun;C1
adopted;farzand qilingan;adjective;B2
adoptive;farzand olgan;adjective;C1
adoption;farzand olish;noun;B2
stepfamily;o'gay oila;noun;C1
kin;qarindosh;noun;B2
kinsman;qarindosh;noun;C1
kinswoman;qarindosh ayol;noun;C1
matriarch;oila boshlig'i ayol;noun;C1
patriarch;oila boshlig'i erkak;noun;C1
matrimony;nikoh;noun;C1
nuptials;to'y;noun;C1
honeymoon;to'ydan keyingi sayohat;noun;B2
courtship;uchrashuv davri;noun;C1
betrothal;unashish;noun;C1
widowhood;bevalik;noun;C1
orphanhood;yetimlik;noun;C1
childlessness;farzandsizlik;noun;C1
""")

_extend("media", """
newsagent;gazeta sotuvchisi;noun;C1
newscast;yangiliklar dasturi;noun;C1
newsflash;tezkor xabar;noun;C1
subheading;pastki sarlavha;noun;C1
columnist;ustun muallifi;noun;C1
correspondent;muhbir;noun;B2
anchor;boshlovchi;noun;C1
commentator;sharhlovchi;noun;C1
announcer;diktor;noun;B2
narrator;hikoyachi;noun;B2
tabloid;tabloid;noun;B2
broadsheet;broadsheet;noun;C1
periodical;davriy nashr;noun;C1
newsletter;yangiliklar xati;noun;C1
fact-check;fakt tekshirish;noun;C1
misinformation;noto'g'ri ma'lumot;noun;C1
disinformation;yolg'on ma'lumot;noun;C1
clickbait;klikbait;noun;C1
spin;targ'ibot;noun;C1
paywall;pullik devor;noun;C1
""")

_extend("education", """
preschool;bola bog'chasi;noun;A2
elementary;boshlang'ich;adjective;A2
alumni;bitiruvchilar;noun;C1
alumnus;bitiruvchi;noun;C1
alumna;bitiruvchi ayol;noun;C1
faculty;fakultet;noun;C1
orientation;tanishuv darsi;noun;B2
enrollment;ro'yxatga olish;noun;B2
admission;qabul;noun;B2
dropout;o'qishni tashlagan;noun;C1
truant;maktabdan qochuvchi;noun;C1
suspension;darsdan chetlashtirish;noun;C1
expulsion;maktabdan haydash;noun;C1
cheating;aldash;noun;B2
merit;munosiblik;noun;C1
baccalaureate;bakalavriat;noun;C1
scholar;olim;noun;C1
""")

_extend("transport", """
monorail;monorels;noun;C1
maglev;maglev;noun;C1
hovercraft;havo yostig'ida suzuvchi kema;noun;C1
balloon;havo shari;noun;A2
glider;planer;noun;B2
paraglider;paraplaner;noun;C1
segway;segvey;noun;C1
unicycle;bir g'ildirakli velosiped;noun;C1
skateboard;skatebord;noun;A2
railcar;vagon;noun;C1
locomotive;lokomotiv;noun;B2
carriage;vagon;noun;B1
wagon;vagon;noun;B1
freight;yuk;noun;B2
pallet;taglik;noun;C1
forklift;yuk ko'targich;noun;C1
crane;ko'tarish krani;noun;B2
submarine;suv osti kemasi;noun;B1
""")

_extend("work", """
workload;ish hajmi;noun;C1
workaholic;ishqorda;noun;C1
workstation;ish stansiyasi;noun;C1
minutes;bayonnoma;noun;C1
memorandum;memorandum;noun;C1
circular;aylanma xat;noun;C1
payroll;ish haqi ro'yxati;noun;C1
timesheet;ish vaqti jadvali;noun;C1
internship;amaliyot;noun;B2
apprenticeship;shogirdlik;noun;C1
certification;sertifikatlashtirish;noun;C1
licence;litsenziya;noun;B2
license;litsenziya;noun;B2
permit;ruxsatnoma;noun;B2
recruiter;ishga oluvchi;noun;C1
headhunter;xodim qidiruvchi;noun;C1
placement;ishga joylashtirish;noun;C1
attrition;xodimlar ketishi;noun;C1
morale;jamoa ruhi;noun;C1
""")


CONFIDENT_IPA = {
    "apple": "/ˈæpl/", "banana": "/bəˈnɑːnə/", "orange": "/ˈɒrɪndʒ/",
    "potato": "/pəˈteɪtəʊ/", "tomato": "/təˈmɑːtəʊ/", "carrot": "/ˈkærət/",
    "egg": "/eɡ/", "milk": "/mɪlk/", "bread": "/bred/", "rice": "/raɪs/",
    "water": "/ˈwɔːtə/", "tea": "/tiː/", "coffee": "/ˈkɒfi/",
    "sugar": "/ˈʃʊɡə/", "salt": "/sɔːlt/", "house": "/haʊs/",
    "home": "/həʊm/", "room": "/ruːm/", "door": "/dɔː/",
    "window": "/ˈwɪndəʊ/", "table": "/ˈteɪbl/", "chair": "/tʃeə/",
    "bed": "/bed/", "book": "/bʊk/", "pen": "/pen/", "pencil": "/ˈpensl/",
    "school": "/skuːl/", "teacher": "/ˈtiːtʃə/", "student": "/ˈstjuːdnt/",
    "friend": "/frend/", "mother": "/ˈmʌðə/", "father": "/ˈfɑːðə/",
    "sister": "/ˈsɪstə/", "brother": "/ˈbrʌðə/", "dog": "/dɒɡ/",
    "cat": "/kæt/", "horse": "/hɔːs/", "cow": "/kaʊ/", "bird": "/bɜːd/",
    "fish": "/fɪʃ/", "tree": "/triː/", "flower": "/ˈflaʊə/",
    "sun": "/sʌn/", "moon": "/muːn/", "star": "/stɑː/", "rain": "/reɪn/",
    "snow": "/snəʊ/", "wind": "/wɪnd/", "sea": "/siː/",
    "mountain": "/ˈmaʊntən/", "river": "/ˈrɪvə/", "city": "/ˈsɪti/",
    "street": "/striːt/", "car": "/kɑː/", "bus": "/bʌs/",
    "train": "/treɪn/", "plane": "/pleɪn/", "bicycle": "/ˈbaɪsɪkl/",
    "road": "/rəʊd/", "money": "/ˈmʌni/", "price": "/praɪs/",
    "time": "/taɪm/", "day": "/deɪ/", "night": "/naɪt/",
    "morning": "/ˈmɔːnɪŋ/", "evening": "/ˈiːvnɪŋ/", "week": "/wiːk/",
    "month": "/mʌnθ/", "year": "/jɪə/", "hour": "/ˈaʊə/",
    "minute": "/ˈmɪnɪt/", "second": "/ˈsekənd/", "happy": "/ˈhæpi/",
    "sad": "/sæd/", "angry": "/ˈæŋɡri/", "good": "/ɡʊd/",
    "bad": "/bæd/", "big": "/bɪɡ/", "small": "/smɔːl/",
    "long": "/lɒŋ/", "short": "/ʃɔːt/", "hot": "/hɒt/",
    "cold": "/kəʊld/", "new": "/njuː/", "old": "/əʊld/",
    "fast": "/fɑːst/", "slow": "/sləʊ/", "work": "/wɜːk/",
    "play": "/pleɪ/", "read": "/riːd/", "write": "/raɪt/",
    "speak": "/spiːk/", "listen": "/ˈlɪsn/", "look": "/lʊk/",
    "see": "/siː/", "go": "/ɡəʊ/", "come": "/kʌm/",
    "eat": "/iːt/", "drink": "/drɪŋk/", "sleep": "/sliːp/",
    "walk": "/wɔːk/", "run": "/rʌn/", "know": "/nəʊ/",
    "think": "/θɪŋk/", "learn": "/lɜːn/", "teach": "/tiːtʃ/",
    "help": "/help/", "love": "/lʌv/", "like": "/laɪk/",
    "want": "/wɒnt/", "need": "/niːd/", "make": "/meɪk/",
    "take": "/teɪk/", "give": "/ɡɪv/", "find": "/faɪnd/",
    "buy": "/baɪ/", "sell": "/sel/", "pay": "/peɪ/",
    "open": "/ˈəʊpən/", "close": "/kləʊz/", "start": "/stɑːt/",
    "stop": "/stɒp/", "name": "/neɪm/", "question": "/ˈkwestʃən/",
    "answer": "/ˈɑːnsə/", "lesson": "/ˈlesn/", "library": "/ˈlaɪbrəri/",
    "exam": "/ɪɡˈzæm/", "hotel": "/həʊˈtel/", "ticket": "/ˈtɪkɪt/",
    "station": "/ˈsteɪʃn/", "journey": "/ˈdʒɜːni/", "passport": "/ˈpɑːspɔːt/",
    "map": "/mæp/", "flight": "/flaɪt/", "luggage": "/ˈlʌɡɪdʒ/",
    "salary": "/ˈsæləri/", "meeting": "/ˈmiːtɪŋ/", "project": "/ˈprɒdʒekt/",
    "email": "/ˈiːmeɪl/", "film": "/fɪlm/", "music": "/ˈmjuːzɪk/",
    "art": "/ɑːt/", "color": "/ˈkʌlə/", "green": "/ɡriːn/",
    "blue": "/bluː/", "red": "/red/", "white": "/waɪt/",
    "black": "/blæk/", "yellow": "/ˈjeləʊ/", "brown": "/braʊn/",
    "clean": "/kliːn/", "dirty": "/ˈdɜːti/", "young": "/jʌŋ/",
    "strong": "/strɒŋ/", "weak": "/wiːk/", "easy": "/ˈiːzi/",
    "hard": "/hɑːd/", "right": "/raɪt/", "left": "/left/",
}

RELATIONS = {
    "big": ("large|huge", "small|little"),
    "small": ("little|tiny", "big|large"),
    "happy": ("glad|pleased", "sad|unhappy"),
    "sad": ("unhappy|gloomy", "happy|glad"),
    "angry": ("furious|annoyed", "calm|pleased"),
    "hot": ("warm", "cold"),
    "cold": ("cool", "hot"),
    "fast": ("quick|rapid", "slow"),
    "slow": ("gradual", "fast|quick"),
    "new": ("fresh|modern", "old"),
    "old": ("ancient|elderly", "new|young"),
    "rich": ("wealthy", "poor"),
    "poor": ("needy", "rich|wealthy"),
    "cheap": ("inexpensive", "expensive|costly"),
    "expensive": ("costly", "cheap"),
    "clean": ("tidy", "dirty"),
    "dirty": ("filthy|untidy", "clean"),
    "strong": ("powerful", "weak"),
    "brave": ("courageous|bold", "cowardly|timid"),
    "honest": ("truthful", "dishonest"),
    "kind": ("gentle", "rude|cruel"),
    "generous": ("charitable", "selfish|stingy"),
    "selfish": ("greedy", "generous"),
    "polite": ("courteous", "rude"),
    "rude": ("impolite", "polite"),
    "patient": ("tolerant", "impatient"),
    "lazy": ("idle", "hardworking"),
    "clever": ("smart|intelligent", "stupid|foolish"),
    "stupid": ("foolish|silly", "clever|smart"),
    "wise": ("prudent", "foolish"),
    "start": ("begin", "stop|finish"),
    "stop": ("halt|end", "start|continue"),
    "borrow": ("", "lend"),
    "lend": ("", "borrow"),
    "increase": ("grow|rise", "reduce|decrease"),
    "reduce": ("decrease|lower", "increase"),
    "improve": ("enhance", "worsen"),
    "question": ("query", "answer"),
    "answer": ("reply", "question"),
    "love": ("adore", "hate"),
    "hate": ("detest", "love"),
    "dry": ("", "wet"),
    "wet": ("", "dry"),
}

ROWS = []
_seen_words = set()
for _category_id, _lines in _DATA.items():
    for _line in _lines:
        _parts = _line.split(";")
        _raw_word = _parts[0].strip()
        _bare = _raw_word.endswith("~")
        _word = _raw_word[:-1] if _bare else _raw_word
        _translation = _parts[1].strip()
        _pos = _parts[2].strip()
        _level = _parts[3].strip()
        _ipa = _parts[4].strip() if len(_parts) > 4 else ""
        _syn = _parts[5].strip() if len(_parts) > 5 else ""
        _ant = _parts[6].strip() if len(_parts) > 6 else ""
        _ipa = CONFIDENT_IPA.get(_word, _ipa)
        if _word in RELATIONS:
            _syn, _ant = RELATIONS[_word]
        _custom = _parts[7].strip() if len(_parts) > 7 else ""
        if _word in _seen_words:
            continue
        _seen_words.add(_word)
        _synonyms = "|".join(s.strip() for s in _syn.split(",") if s.strip())
        _antonyms = "|".join(s.strip() for s in _ant.split(",") if s.strip())
        _template = TEMPLATES.get(_category_id, {}).get(_pos, DEFAULT_TEMPLATES[_pos])
        _article = "" if _bare else ("an " if _word[:1] in "aeiou" else "a ")
        _example = _template[0].format(w=_word, a=_article, t=_translation)
        _example_translation = _template[1].format(w=_word, t=_translation)
        if _custom:
            _example, _example_translation = (piece.strip() for piece in _custom.split("::", 1))
            _example = _example.format(w=_word, a=_article, t=_translation)
            _example_translation = _example_translation.format(w=_word, t=_translation)
        ROWS.append((
            _word, _translation, _example, _example_translation,
            _category_id, _level, _ipa, _pos, _synonyms, _antonyms,
        ))


def build_words():
    """Return fully formed vocabulary dictionaries from ROWS."""
    result = []
    for index, row in enumerate(ROWS, start=1):
        (word, translation, example, example_translation, category, level,
         ipa, part_of_speech, synonyms, antonyms) = row
        result.append({
            "id": "wb-%04d" % index,
            "word": word,
            "translation": translation,
            "example": example,
            "example_translation": example_translation,
            "category": category,
            "level": level,
            "pronunciation": ipa,
            "part_of_speech": part_of_speech,
            "synonyms": [item for item in synonyms.split("|") if item],
            "antonyms": [item for item in antonyms.split("|") if item],
            "audio_url": None,
            "source": "wordbank",
        })
    return result


WORDS = build_words()


def validate_wordbank():
    """Validate the static bank. Raises ValueError on any data problem."""
    category_ids = {c["id"] for c in CATEGORIES}
    if len(category_ids) != len(CATEGORIES):
        raise ValueError("Duplicate category ids")
    if len(ROWS) < 3000:
        raise ValueError("Word bank has fewer than 3000 rows: %d" % len(ROWS))
    seen = set()
    for index, row in enumerate(ROWS, start=1):
        if len(row) != 10:
            raise ValueError("Row %d is not a 10-tuple" % index)
        (word, translation, example, example_translation, category, level,
         ipa, pos, synonyms, antonyms) = row
        for name, value in (
            ("word", word), ("translation", translation), ("example", example),
            ("example_translation", example_translation), ("category", category),
            ("level", level), ("part_of_speech", pos),
        ):
            if not value or not value.strip():
                raise ValueError("Row %d has empty %s" % (index, name))
        if word != word.lower():
            raise ValueError("Row %d word is not lowercase: %s" % (index, word))
        if not (" " not in word or category == "advanced-phrases"):
            raise ValueError("Row %d multi-word headword outside advanced phrases" % index)
        if word in seen:
            raise ValueError("Duplicate word: %s" % word)
        seen.add(word)
        if category not in category_ids:
            raise ValueError("Row %d unknown category: %s" % (index, category))
        if level not in LEVELS:
            raise ValueError("Row %d unknown level: %s" % (index, level))
        if pos not in PARTS_OF_SPEECH:
            raise ValueError("Row %d unknown part of speech: %s" % (index, pos))
        if ipa and not (ipa.startswith("/") and ipa.endswith("/")):
            raise ValueError("Row %d has malformed IPA" % index)
        for field_name, field_value in (("synonyms", synonyms), ("antonyms", antonyms)):
            if field_value.startswith("|") or field_value.endswith("|") or "||" in field_value:
                raise ValueError("Row %d bad %s separator" % (index, field_name))
            for token in field_value.split("|"):
                if not token:
                    continue
                if token != token.lower() or " " in token or ";" in token:
                    raise ValueError("Row %d bad %s token: %s" % (index, field_name, token))
    for item in WORDS:
        if item.get("audio_url") is not None:
            raise ValueError("Word %s has audio_url" % item["word"])
        if item.get("source") != "wordbank":
            raise ValueError("Word %s has wrong source" % item["word"])
    for level in LEVELS:
        count = sum(1 for item in WORDS if item["level"] == level)
        if count < 300:
            raise ValueError("Level %s has only %d words" % (level, count))


validate_wordbank()
