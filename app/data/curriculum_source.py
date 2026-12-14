"""Source curriculum for the offline C++ Learning Studio course."""

MODULES = [
    ("Basics", "C++ asoslari", [
        "C++ bilan tanishuv", "Dastur tuzilishi", "Hello World", "cout va oddiy chiqarish", "Yozish, kompilyatsiya va ishga tushirish"]),
    ("Variables", "O'zgaruvchilar", [
        "O'zgaruvchilar", "E'lon qilish va boshlang'ich qiymat", "O'zgarmaslar va scope"]),
    ("Data Types", "Ma'lumot turlari", [
        "Asosiy ma'lumot turlari", "String va character", "Tur o'zgartirish va casting"]),
    ("Operators", "Operatorlar", [
        "Arifmetik va tayinlash operatorlari", "Taqqoslash operatorlari", "Mantiqiy operatorlar va ustuvorlik"]),
    ("Conditions", "Shart operatorlari", [
        "if va else", "else if zanjiri", "switch va case", "Ichma-ich shartlar va ternary"]),
    ("Loops", "Sikllar", [
        "while sikli", "do while sikli", "for sikli", "break va continue", "Ichma-ich sikllar"]),
    ("Functions", "Funksiyalar", [
        "Funksiya asoslari", "Parametrlar va argumentlar", "Qaytariladigan qiymatlar", "Standart parametrlar", "Funksiya overloading", "Lokal va global scope"]),
    ("Arrays", "Massivlar", [
        "Massiv asoslari", "Indekslash va aylanib chiqish", "Massivga kiritish va chiqarish", "Ko'p o'lchamli massivlar", "Massiv va funksiyalar"]),
    ("Pointers", "Ko'rsatkichlar", [
        "Pointer asoslari", "Manzil operatori", "Dereference operatori", "Pointer va massiv", "Reference", "Dinamik xotira ajratish"]),
    ("OOP", "Obyektga yo'naltirilgan dasturlash", [
        "Class va object", "Class a'zolari", "Constructor", "Destructor", "Encapsulation", "Inheritance", "Polymorphism", "Abstraction", "Static a'zolar va composition", "OOP yakuniy mashqi"]),
    ("STL", "Standard Template Library", [
        "STL bilan tanishuv", "Vector", "String amallari", "Map va set", "Stack va queue", "Iteratorlar", "STL algoritmlari"]),
    ("Projects", "Amaliy loyihalar", [
        "Loyiha tuzilmasi", "Kalkulyator", "Talabalarni boshqarish", "Ombor boshqaruvi", "Bank tizimi", "Matnli RPG o'yini", "OOP o'yin tizimi", "Yakuniy C++ portfolio loyihasi"]),
]

INTRO = {
    "Basics": "C++ kompilyator orqali mashina bajaradigan dasturga aylantiriladi. Har bir dastur odatda header, main funksiyasi va ko'rsatmalardan tuziladi.",
    "Variables": "O'zgaruvchi nomlangan xotira joyidir. Uning turi qanday qiymat saqlanishini belgilaydi; qiymat keyin qayta tayinlanishi mumkin.",
    "Data Types": "Ma'lumot turi qiymatning ko'rinishini va ruxsat etilgan amallarni belgilaydi. To'g'ri tur tanlash aniqlik va xotiradan foydalanishga ta'sir qiladi.",
    "Operators": "Operatorlar qiymatlar ustida hisoblash, taqqoslash va mantiqiy tekshiruv bajaradi. Ifodalar qavs va operator ustuvorligi bo'yicha hisoblanadi.",
    "Conditions": "Shartlar dasturga turli holatlarda turli yo'l tanlash imkonini beradi. Shart ifodasining natijasi true yoki false bo'ladi.",
    "Loops": "Sikl bir xil amallarni shart yoki takrorlanish soni bo'yicha bajaradi. To'xtash shartini to'g'ri yangilash cheksiz siklni oldini oladi.",
    "Functions": "Funksiya vazifani nomlangan, qayta ishlatiladigan qismga ajratadi. Parametrlar kirishni, return esa natijani ifodalaydi.",
    "Arrays": "Massiv bir xil turdagi bir nechta qiymatni ketma-ket saqlaydi. Indeks 0 dan boshlanadi va chegaradan chiqmaslik kerak.",
    "Pointers": "Pointer boshqa obyektning xotira manzilini saqlaydi. Manzil va qiymatni farqlash hamda xotira egaligini aniq boshqarish muhim.",
    "OOP": "Obyektga yo'naltirilgan dasturlash ma'lumot va unga tegishli amallarni class ichida jamlaydi. Konstruktor obyektni tayyorlaydi, interfeys esa foydalanishni boshqaradi.",
    "STL": "STL tayyor konteynerlar va algoritmlarni beradi. Ular ma'lumotni saqlash va qayta ishlashni ishonchli, ixcham qiladi.",
    "Projects": "Loyiha talabni mayda qismlarga ajratish, ma'lumot modelini tanlash va modullarni birlashtirish orqali quriladi. Avval ishlaydigan sodda yechim, keyin yaxshilash.",
}

EXAMPLES = {
    "Basics": [
        ("Birinchi dastur", '#include <iostream>\n\nint main() {\n    std::cout << "Salom, C++!\\n";\n    return 0;\n}', "Salom, C++!", "iostream chiqarish vositasini beradi; main dastur boshlanadigan joy; cout matnni terminalga yuboradi."),
        ("Bir necha qator chiqarish", '#include <iostream>\n\nint main() {\n    std::cout << "C++17\\n";\n    std::cout << "Birinchi qadam\\n";\n}', "C++17\\nBirinchi qadam", "Har bir cout alohida qiymat chiqaradi. \\n yangi qatorga o'tkazadi."),
    ],
    "Variables": [
        ("Qiymat saqlash", '#include <iostream>\n#include <string>\n\nint main() {\n    std::string ism = "Aziza";\n    int yosh = 16;\n    std::cout << ism << ": " << yosh << "\\n";\n}', "Aziza: 16", "string matnni, int butun sonni saqlaydi. O'zgaruvchini ishlatishdan oldin e'lon qiling."),
        ("const va hisob", '#include <iostream>\n\nint main() {\n    const int narx = 12;\n    int soni{3};\n    std::cout << narx * soni << "\\n";\n}', "36", "const qiymat keyin o'zgarmaydi. Qavsli boshlang'ich qiymat C++ da aniq va xavfsiz e'lon qilish usulidir."),
    ],
    "Data Types": [
        ("Son va mantiqiy qiymat", '#include <iostream>\n\nint main() {\n    int dona = 4;\n    double narx = 2.5;\n    bool mavjud = true;\n    std::cout << dona * narx << " " << mavjud << "\\n";\n}', "10 1", "int butun son, double kasr, bool true yoki false saqlaydi. bool odatda 1 yoki 0 ko'rinishida chiqariladi."),
        ("Matn va belgi", '#include <iostream>\n#include <string>\n\nint main() {\n    std::string til = "C++";\n    char belgi = \'!\';\n    std::cout << til << belgi << "\\n";\n}', "C++!", "string bir nechta belgili matn; char bitta belgi. Matn uchun qo'shtirnoq, char uchun bittalik qo'shtirnoq ishlatiladi."),
    ],
    "Operators": [
        ("Hisoblash", '#include <iostream>\n\nint main() {\n    int a = 17, b = 5;\n    std::cout << a + b << " " << a % b << "\\n";\n    a += 3;\n    std::cout << a << "\\n";\n}', "22 2\\n20", "+ qo'shadi, % butun bo'linma qoldig'ini oladi, += mavjud qiymatga qo'shib saqlaydi."),
        ("Taqqoslash va mantiq", '#include <iostream>\n\nint main() {\n    int yosh = 16;\n    bool ruxsat = yosh >= 13 && yosh < 18;\n    std::cout << ruxsat << "\\n";\n}', "1", ">= taqqoslaydi, && ikkala shart rost bo'lishini talab qiladi. Taqqoslash natijasi bool bo'ladi."),
    ],
    "Conditions": [
        ("If va else", '#include <iostream>\n\nint main() {\n    int ball = 78;\n    if (ball >= 60) {\n        std::cout << "O\'tdi\\n";\n    } else {\n        std::cout << "Qayta urinib ko\'ring\\n";\n    }\n}', "O'tdi", "if shart rost bo'lsa birinchi blok bajariladi; aks holda else bloki tanlanadi."),
        ("Bir nechta variant", '#include <iostream>\n\nint main() {\n    int kun = 2;\n    switch (kun) {\n        case 1: std::cout << "Dushanba\\n"; break;\n        case 2: std::cout << "Seshanba\\n"; break;\n        default: std::cout << "Boshqa kun\\n";\n    }\n}', "Seshanba", "switch qiymatga mos case ni topadi. break keyingi case ga o'tib ketishni to'xtatadi; default moslik bo'lmaganda ishlaydi."),
    ],
    "Loops": [
        ("For bilan sanash", '#include <iostream>\n\nint main() {\n    int jami = 0;\n    for (int i = 1; i <= 5; ++i) {\n        jami += i;\n    }\n    std::cout << jami << "\\n";\n}', "15", "for boshlang'ich qiymat, davom etish sharti va yangilashni bir joyda ko'rsatadi."),
        ("While bilan takrorlash", '#include <iostream>\n\nint main() {\n    int n = 3;\n    while (n > 0) {\n        std::cout << n << " ";\n        --n;\n    }\n    std::cout << "Tayyor\\n";\n}', "3 2 1 Tayyor", "while shart rost bo'lganda ishlaydi. Sikl ichida n kamaygani sabab shart oxir-oqibat yolg'on bo'ladi."),
    ],
    "Functions": [
        ("Qiymat qaytaruvchi funksiya", '#include <iostream>\n\nint kvadrat(int son) {\n    return son * son;\n}\n\nint main() {\n    std::cout << kvadrat(6) << "\\n";\n}', "36", "Funksiya imzosi qaytish turini va parametrlarni belgilaydi. return natijani chaqirgan joyga qaytaradi."),
        ("Qiymat qabul qiluvchi funksiya", '#include <iostream>\n\nvoid salomBer(const char* ism) {\n    std::cout << "Salom, " << ism << "!\\n";\n}\n\nint main() {\n    salomBer("Ali");\n}', "Salom, Ali!", "void qiymat qaytarmaydi. Argument funksiya chaqirilganda parametrga uzatiladi."),
    ],
    "Arrays": [
        ("Massivni chiqarish", '#include <iostream>\n\nint main() {\n    int ballar[] = {85, 92, 78, 96, 88};\n    for (int i = 0; i < 5; ++i) {\n        std::cout << ballar[i] << "\\n";\n    }\n}', "85\\n92\\n78\\n96\\n88", "Indeks 0 dan boshlanadi; besh elementli massivning oxirgi indeksi 4. Sikl chegarasi 5 dan kichik."),
        ("Massiv yig'indisi", '#include <iostream>\n\nint main() {\n    int sonlar[] = {2, 4, 6};\n    int jami = 0;\n    for (int son : sonlar) jami += son;\n    std::cout << jami << "\\n";\n}', "12", "Range-based for massiv elementlarini ketma-ket beradi. Bu usul indeks kerak bo'lmaganda qulay."),
    ],
    "Pointers": [
        ("Manzil va dereference", '#include <iostream>\n\nint main() {\n    int ball = 90;\n    int* manzil = &ball;\n    std::cout << *manzil << "\\n";\n    *manzil = 95;\n    std::cout << ball << "\\n";\n}', "90\\n95", "& o'zgaruvchi manzilini oladi; * pointer saqlagan manzildagi qiymatni o'qiydi yoki o'zgartiradi."),
        ("Xavfsiz dinamik xotira", '#include <iostream>\n#include <memory>\n\nint main() {\n    auto son = std::make_unique<int>(42);\n    std::cout << *son << "\\n";\n}', "42", "unique_ptr resursni avtomatik bo'shatadi. Zamonaviy C++ da xom new/delete o'rniga RAII vositalari afzal."),
    ],
    "OOP": [
        ("Class va constructor", '#include <iostream>\n#include <string>\n\nclass Qahramon {\npublic:\n    Qahramon(std::string nom, int hp) : nom_(nom), hp_(hp) {}\n    void korsat() const { std::cout << nom_ << " HP=" << hp_ << "\\n"; }\nprivate:\n    std::string nom_;\n    int hp_;\n};\n\nint main() { Qahramon q("Ranger", 100); q.korsat(); }', "Ranger HP=100", "Class yangi tur yaratadi. Constructor obyekt yaratilganda a'zolarni boshlang'ich qiymat bilan ta'minlaydi."),
        ("Polymorphism", '#include <iostream>\n\nclass Hayvon { public: virtual void ovoz() const { std::cout << "...?\\n"; } virtual ~Hayvon() = default; };\nclass Mushuk : public Hayvon { public: void ovoz() const override { std::cout << "Miyov\\n"; } };\n\nint main() { Mushuk m; const Hayvon& h = m; h.ovoz(); }', "Miyov", "virtual funksiya murojaat qilinayotgan obyektning haqiqiy turiga mos bajarilishni tanlaydi."),
    ],
    "STL": [
        ("Vector va algoritm", '#include <algorithm>\n#include <iostream>\n#include <vector>\n\nint main() {\n    std::vector<int> sonlar{4, 1, 3};\n    std::sort(sonlar.begin(), sonlar.end());\n    for (int n : sonlar) std::cout << n << " ";\n}', "1 3 4", "vector o'lchami o'zgaradigan ketma-ketlik. sort iteratorlar oralig'ini tartiblaydi."),
        ("Map va Set", '#include <iostream>\n#include <map>\n#include <set>\n#include <string>\n\nint main() {\n    std::map<std::string, int> ball{{"Ali", 90}};\n    std::set<int> darajalar{1, 2, 2, 3};\n    std::cout << ball["Ali"] << " " << darajalar.size() << "\\n";\n}', "90 3", "map kalitni qiymatga bog'laydi. set takroriy elementlarni saqlamaydi."),
    ],
    "Projects": [
        ("Kichik kalkulyator", '#include <iostream>\n\nint main() {\n    double a = 12, b = 4;\n    char amal = \'*\';\n    if (amal == \'+\') std::cout << a + b;\n    else if (amal == \'-\') std::cout << a - b;\n    else if (amal == \'*\') std::cout << a * b;\n    else if (amal == \'/\' && b != 0) std::cout << a / b;\n    else std::cout << "Amal yaroqsiz";\n    std::cout << "\\n";\n}', "48", "Har bir amalni shart bilan tanlang. Bo'lishdan oldin nolga bo'lish holatini tekshiring."),
        ("Inventar ro'yxati", '#include <iostream>\n#include <string>\n\nint main() {\n    std::string qurol[] = {"Qilich", "Kamon", "Bolta", "Nayza", "Xanjar"};\n    int zarar[] = {25, 18, 32, 21, 14};\n    for (int i = 0; i < 5; ++i)\n        std::cout << i + 1 << ". " << qurol[i] << " (" << zarar[i] << ")\\n";\n}', "1. Qilich (25)\\n2. Kamon (18)\\n3. Bolta (32)\\n4. Nayza (21)\\n5. Xanjar (14)", "Bir xil indeksdagi qurol va zarar qiymatlari bog'langan. Murakkabroq loyihada ularni struct ichida jamlash mumkin."),
    ],
}

EXAMPLES["Projects"] = [
    ("Loyiha skeleti", '''#include <iostream>

int qosh(int a, int b) {
    return a + b;
}

int main() {
    std::cout << "Build tayyor: " << qosh(2, 3) << "\\n";
    return 0;
}''', "Build tayyor: 5", "Vazifa kichik funksiyaga ajratilgan. main funksiyasi yordamchi funksiyani chaqiradi."),
    ("Kalkulyator", '''#include <iostream>

int main() {
    double a = 12, b = 4;
    char amal = '*';
    if (amal == '+') std::cout << a + b;
    else if (amal == '-') std::cout << a - b;
    else if (amal == '*') std::cout << a * b;
    else if (amal == '/' && b != 0) std::cout << a / b;
    else std::cout << "Amal yaroqsiz";
    std::cout << "\\n";
}''', "48", "Amal shartlar bilan tanlanadi; bo'lishdan oldin nol tekshiriladi."),
    ("Talabalar ro'yxati", '''#include <iostream>
#include <string>
#include <vector>

struct Student { std::string ism; int ball; };

int main() {
    std::vector<Student> talabalar{{"Ali", 90}, {"Vali", 70}};
    int jami = 0;
    for (const Student& s : talabalar) {
        std::cout << s.ism << ": " << s.ball << "\\n";
        jami += s.ball;
    }
    std::cout << "Average: " << jami / talabalar.size() << "\\n";
}''', "Ali: 90\\nVali: 70\\nAverage: 80", "struct bitta talabaga oid maydonlarni jamlaydi; vector bir nechta yozuvni saqlaydi."),
    ("Ombor hisobi", '''#include <iostream>
#include <string>
#include <vector>

struct Item { std::string nom; int soni; };

int main() {
    std::vector<Item> ombor{{"Potion", 4}, {"Key", 1}};
    ombor[0].soni += 1;
    std::cout << ombor[0].nom << " x=" << ombor[0].soni << "\\n";
}''', "Potion x=5", "Mahsulot va miqdor bir struct ichida saqlanadi; tanlangan yozuv yangilanadi."),
    ("Bank hisob raqami", '''#include <iostream>

class Account {
public:
    explicit Account(int balance) : balance_(balance) {}
    void deposit(int amount) { if (amount > 0) balance_ += amount; }
    bool withdraw(int amount) {
        if (amount <= 0 || amount > balance_) return false;
        balance_ -= amount;
        return true;
    }
    int balance() const { return balance_; }
private:
    int balance_;
};

int main() {
    Account account(100);
    account.deposit(50);
    account.withdraw(30);
    std::cout << account.balance() << "\\n";
}''', "120", "Balans private; deposit va withdraw qoidalar orqali boshqariladi."),
    ("Matnli RPG jangi", '''#include <iostream>
#include <string>

struct Character { std::string name; int hp; };

int main() {
    Character hero{"Hero", 100};
    Character slime{"Slime", 65};
    int damage = 20;
    slime.hp -= damage;
    std::cout << slime.name << " HP=" << slime.hp << "\\n";
}''', "Slime HP=45", "Jang qahramoni va raqib holatini saqlaydi; hujum HP qiymatini kamaytiradi."),
    ("OOP o'yin qahramoni", '''#include <iostream>

class Character {
public:
    virtual int attack() const = 0;
    virtual const char* name() const = 0;
    virtual ~Character() = default;
};

class Archer : public Character {
public:
    int attack() const override { return 20; }
    const char* name() const override { return "Archer"; }
};

int main() {
    Archer archer;
    const Character& player = archer;
    std::cout << player.name() << " hits for " << player.attack() << "\\n";
}''', "Archer hits for 20", "Abstrakt interfeys va override o'yinchi turlariga alohida hujumni belgilaydi."),
    ("Portfolio vazifalar paneli", '''#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

struct Task { std::string name; bool done; };

int main() {
    std::vector<Task> tasks{{"Compiler", true}, {"Lesson", true}, {"README", false}};
    int done = static_cast<int>(std::count_if(tasks.begin(), tasks.end(),
        [](const Task& task) { return task.done; }));
    std::cout << "Tasks done: " << done << "/" << tasks.size() << "\\n";
}''', "Tasks done: 2/3", "Portfolio misoli struct, vector va STL algoritmini birlashtiradi."),
]

QUIZ_FACTS = {
    "Basics": [
        ("C++ dasturining kirish nuqtasi qaysi funksiya?", "main()", ["cout", "start()", "return"], "main() funksiyasidan bajarilish boshlanadi."),
        ("Chop etishda yangi qatorni qaysi belgi beradi?", "\\n", ["\\t", "//", "::"], "\\n oqimni keyingi qatorga o'tkazadi."),
    ],
    "Variables": [
        ("Butun son uchun mos tur qaysi?", "int", ["std::string", "char", "void"], "int butun son saqlaydi."),
        ("const int bilan e'lon qilingan qiymatni keyin qayta tayinlash mumkinmi?", "Yo'q", ["Ha, istalgancha", "Faqat cin orqali", "Faqat main ichida"], "const obyekt boshlang'ich qiymatidan keyin o'zgarmaydi."),
    ],
    "Data Types": [
        ("Kasrli sonni saqlash uchun qaysi tur qulay?", "double", ["bool", "char", "void"], "double kasrli sonlarni ifodalaydi."),
        ("char odatda nechta belgini saqlaydi?", "Bitta", ["Faqat raqam", "Bir nechta so'z", "Hech qanday qiymat"], "char bitta belgini saqlaydi; matn uchun std::string ishlatiladi."),
    ],
    "Operators": [
        ("17 % 5 ifodasi nima qaytaradi?", "2", ["3", "5", "85"], "% butun bo'lishdan qolgan qoldiqni qaytaradi."),
        ("a >= 10 && a < 20 nimani tekshiradi?", "Ikkala taqqoslash rostligini", ["Kamida bittasi rostligini", "Ikkalasi yolg'onligini", "Faqat a qiymatini chiqarishni"], "&& rost bo'lishi uchun ikkala operand ham rost bo'lishi kerak."),
    ],
    "Conditions": [
        ("if sharti yolg'on bo'lsa muqobil blokni nima bajaradi?", "else", ["break", "return", "include"], "else if shartiga mos kelmagan holatni qamrab oladi."),
        ("switch tanlangan case dan keyin chiqishi uchun ko'pincha qaysi so'z kerak?", "break", ["continue", "class", "const"], "break switch bajarilishini yakunlaydi."),
    ],
    "Loops": [
        ("for sarlavhasidagi odatiy uch qism qaysi?", "Boshlanish, shart, yangilash", ["Header, class, return", "Input, output, include", "Faqat shart"], "for uch qismni nuqtali vergul bilan ajratadi."),
        ("do while tanasi shart tekshirilishidan avval kamida necha marta bajariladi?", "Bir marta", ["Hech qachon", "Faqat shart rost bo'lsa", "Ikki marta"], "do while avval tanani bajaradi, keyin shartni tekshiradi."),
    ],
    "Functions": [
        ("Funksiyadan qiymatni qaysi kalit so'z qaytaradi?", "return", ["break", "cout", "public"], "return qiymatni chaqirgan kodga uzatadi."),
        ("Qiymat qaytarmaydigan funksiya qaysi tur bilan e'lon qilinadi?", "void", ["int", "double", "char"], "void funksiya natija qaytarmasligini bildiradi."),
    ],
    "Arrays": [
        ("5 elementli massivning oxirgi yaroqli indeksi qaysi?", "4", ["5", "-1", "6"], "Indeks 0 dan boshlanadi; oxirgi indeks uzunlikdan bir kichik."),
        ("5 elementni tekshirish uchun qaysi sikl sharti chegaradan chiqmaydi?", "i < 5", ["i <= 5", "i < 6", "i == 5"], "i < 5 faqat 0 dan 4 gacha bo'lgan indekslarni qamrab oladi."),
    ],
    "Pointers": [
        ("&qiymat ifodasi nimani oladi?", "qiymat o'zgaruvchisining xotira manzilini", ["qiymatning kvadratini", "qiymatning turini", "yangi massivni"], "& operatori obyekt manzilini oladi."),
        ("*ptr ifodasi pointer bilan nima qiladi?", "U ko'rsatgan qiymatga murojaat qiladi", ["Pointer nomini o'zgartiradi", "Yangi class yaratadi", "Dasturni tugatadi"], "* operatori pointer manzilidagi obyektni o'qiydi yoki o'zgartiradi."),
    ],
    "OOP": [
        ("Yangi obyektning boshlang'ich holatini qaysi maxsus funksiya o'rnatadi?", "Constructor", ["Destructor", "Iterator", "Namespace"], "Constructor obyekt yaratilganda ishlaydi."),
        ("Tashqaridan bevosita foydalanishni cheklaydigan class bo'limi qaysi?", "private", ["public", "return", "virtual"], "private a'zolarga faqat class ichidan murojaat qilinadi."),
    ],
    "STL": [
        ("Hajmi o'zgaradigan ketma-ketlik uchun qaysi STL konteyner mos?", "std::vector", ["std::set", "std::stack", "std::pair"], "vector ketma-ket qiymatlar saqlaydi va hajmi o'zgarishi mumkin."),
        ("std::set bir xil qiymatni qayta qo'shganda nima bo'ladi?", "Takroriy nusxa saqlanmaydi", ["Eski qiymat ikki baravar bo'ladi", "Dastur doim yopiladi", "Qiymat avtomatik vector bo'ladi"], "set noyob qiymatlar to'plamini saqlaydi."),
    ],
    "Projects": [
        ("Kalkulyatorda bo'lishdan oldin nimani tekshirish zarur?", "Bo'luvchi nol emasligini", ["Birinchi son musbatligini", "Natijani string ekanini", "Kompilyator nomini"], "Nolga bo'lish holatiga alohida javob qaytaring."),
        ("Bir obyektga tegishli nom, miqdor va narxni qayerda jamlash ma'qul?", "struct yoki class ichida", ["Har xil tasodifiy indekslarda", "Faqat global o'zgaruvchida", "Faqat cout ichida"], "Bog'liq maydonlarni bitta turga jamlash xatolarni kamaytiradi."),
    ],
}

PRACTICE_BANKS = {
    "Basics": [
        ("Salomlashish", "Ekranga Salom, C++! matnini chiqaring.", "Kirish yo'q", "Salom, C++!", "iostream kutubxonasini qo'shib std::cout ishlating."),
        ("Ikki qator", "Ism va kurs nomini ikkita alohida qatorda chiqaring.", "Kirish yo'q", "Ali\\nC++", "Ikki cout buyrug'i yoki \\n belgisi ishlaydi."),
        ("Dastur tuzilishi", "main funksiyasi ichida versiya va loyiha nomini chiqaradigan dastur tuzing.", "Kirish yo'q", "C++17\\nLearning Studio", "Dastur oqimi main ichidan boshlanadi."),
        ("Izoh qo'shish", "Chiqish buyrug'idan oldin bir qatorli izoh yozib dasturni kompilyatsiya qiling.", "Kirish yo'q", "O'zingiz tanlagan matn", "//dan keyingi matn kod sifatida bajarilmaydi."),
        ("O'zgartirilgan salom", "Salomlashuvga o'zingiz tanlagan shahar nomini qo'shing.", "Kirish yo'q", "Salom, Toshkent!", "Avval chiqariladigan matnni aniqlang."),
    ],
    "Variables": [
        ("Yig'indi", "Ikki int qiymatini cin bilan o'qib yig'indisini chiqaring.", "8 5", "13", "int a, b; deb e'lon qilib a+b ni chiqaring."),
        ("O'quvchi kartasi", "Ismni string, yoshni int sifatida saqlab bitta qatorda chiqaring.", "Aziza 16", "Aziza 16", "Har bir qiymat uchun mos tur tanlang."),
        ("O'zgarmas narx", "const birlik narx va miqdordan umumiy narx hisoblang.", "Narx 12, miqdor 3", "36", "const qiymatni e'lon qilish vaqtida bering."),
        ("Ballni yangilash", "Boshlang'ich ballga qo'shimcha ball qo'shib yangi qiymatni chiqaring.", "70 15", "85", "+= operatori qiymatni oshirib qayta saqlaydi."),
        ("Scope", "Funksiya ichidagi lokal o'zgaruvchini yarating va shu funksiyada chiqaring.", "Kirish yo'q", "Lokal qiymat", "Lokal o'zgaruvchi faqat o'z blokida ko'rinadi."),
    ],
    "Data Types": [
        ("Asosiy turlar", "int, double va bool qiymatlarini e'lon qilib chiqaring.", "Kirish yo'q", "4 2.5 1", "bool qiymati odatda 1 yoki 0 bo'lib ko'rinadi."),
        ("Matn va belgi", "std::string ism va char belgi qiymatlarini birga chiqaring.", "Ali !", "Ali !", "char bitta belgini, string matnni saqlaydi."),
        ("Turga o'tkazish", "3 ni 2 ga int va double ko'rinishida bo'lib natijalarni taqqoslang.", "Kirish yo'q", "1 va 1.5", "Bo'lishdan oldin static_cast<double> bajaring."),
        ("Harorat", "Celsius qiymatini Fahrenheitga (C*9.0/5.0)+32 formulasi bilan o'tkazing.", "20", "68", "9.0 kasrli literal bo'lgani uchun kasr qismi saqlanadi."),
        ("Noto'g'ri input", "Butun son o'qish muvaffaqiyatsiz bo'lsa xato xabari chiqaring.", "abc", "Kirish noto'g'ri", "cin holatini if (!std::cin) bilan tekshiring."),
    ],
    "Operators": [
        ("Arifmetika", "Ikki sonning yig'indi, ayirma, ko'paytma va bo'linmasini chiqaring.", "12 4", "16 8 48 3", "Bo'lishdan oldin ikkinchi son 0 emasligini tekshiring."),
        ("Juft son", "Son juft yoki toq ekanini % operatori bilan aniqlang.", "14", "Juft", "n % 2 == 0 bo'lsa son juft."),
        ("Oraliq", "Son 13 dan kam bo'lmagan va 18 dan kichikligini tekshiring.", "16", "1", "Ikki taqqoslashni && bilan ulang."),
        ("Ustuvorlik", "a+b*c va (a+b)*c ifodalarini bir xil a,b,c uchun chiqaring.", "2 3 4", "14 va 20", "Qavs amallar bajarilish tartibini o'zgartiradi."),
        ("Qo'shib tayinlash", "Ballga 10 qo'shib yangilangan qiymatni chiqaring.", "35", "45", "+= tayinlash operatoridan foydalaning."),
    ],
    "Conditions": [
        ("Son belgisi", "Son musbat, manfiy yoki nol ekanini aniqlang.", "-3", "Manfiy", "if, else if va else shoxlarini ishlating."),
        ("Baho", "0-100 ballni A, B, C, D yoki F bahoga aylantiring.", "88", "B", "Katta chegaradan kichik tomonga else if tekshiring."),
        ("Hafta kuni", "1-7 oralig'idagi sonni switch bilan hafta kuniga moslang.", "2", "Seshanba", "Har bir case oxirida break qo'ying."),
        ("PIN tekshiruvi", "Ism va PIN ikkalasi mos bo'lgandagina ruxsat bering.", "Ali 1234", "Ruxsat", "Ikkita shartni && bilan ulang."),
        ("Ternary", "Son musbat bo'lsa Musbat, aks holda Musbat emas deb chiqaring.", "5", "Musbat", "?: ?: operatorida shart, rost qiymat va yolg'on qiymat yoziladi."),
    ],
    "Loops": [
        ("Yig'indi", "1 dan n gacha bo'lgan sonlar yig'indisini for bilan toping.", "5", "15", "sum ni 0 dan boshlab har qadamda i ni qo'shing."),
        ("Orqaga sanash", "n dan 1 gacha sonlarni kamaytirib chiqaring.", "3", "3 2 1 Tayyor", "Sikl ichida sanoqni kamaytiring."),
        ("Do while menyu", "Kamida bir marta chiqadigan 1-5 tanlov menyusini yarating.", "2", "Tanlov: 2", "do while tanani shartdan oldin bajaradi."),
        ("Break va continue", "1 dan 10 gacha juft sonlarni chiqaring va 8 da siklni to'xtating.", "Kirish yo'q", "2 4 6", "continue joriy qadamni, break butun siklni o'tkazadi."),
        ("Ko'paytirish jadvali", "Ichma-ich for bilan 1 dan 3 gacha ko'paytirish jadvalini chiqaring.", "Kirish yo'q", "1x1 ... 3x3", "Tashqi sikl qatorni, ichki sikl ustunni boshqaradi."),
    ],
    "Functions": [
        ("Kvadrat", "int son qabul qilib kvadratini qaytaradigan funksiya yozing.", "6", "36", "Funksiya natijasini return son*son bilan bering."),
        ("Murojaat", "Ism qabul qiladigan funksiya muloqot salomini chiqarsin.", "Ali", "Salom, Ali!", "Argument chaqiruvda beriladi, parametr funksiya ichida ishlatiladi."),
        ("Kattasini topish", "Ikki sonning kattasini qaytaradigan funksiya yarating.", "8 5", "8", "Funksiya ichida if bilan taqqoslang."),
        ("Default parameter", "Ikkinchi qo'shiluvchi berilmasa 1 qiymati ishlaydigan add funksiya yozing.", "5", "6", "Parametr uchun = 1 standart qiymatini bering."),
        ("Overload", "int va double yig'indisini hisoblaydigan, bir xil nomli ikkita add funksiya yozing.", "2 3", "5", "Parametrlar soni yoki turi farq qiladi."),
    ],
    "Arrays": [
        ("Taqvim qurollari", "5 qurolni string massivga saqlab raqami va nomini for bilan chiqaring.", "Kirish yo'q", "1. Qilich ... 5. Xanjar", "Indeks 0 dan boshlanadi, shuning uchun i < 5 bo'lsin."),
        ("Qurol tanlash", "1-5 tanlovni o'qib mos qurolni chiqaring, noto'g'ri tanlovni rad eting.", "2", "Tanlandi: Kamon", "1-based tanlovni indeksga o'tkazish uchun 1 ayiring."),
        ("Damage yig'indisi", "5 ta damage qiymatining yig'indisini massivdan hisoblang.", "25 18 32 21 14", "110", "Har elementni for ichida jami ga qo'shing."),
        ("Eng katta ball", "5 ball ichidan eng kattasini toping.", "85 92 78 96 88", "96", "Eng kattasini birinchi elementdan boshlab yangilang."),
        ("Massivni funksiyaga", "Massiv va uzunligini funksiyaga uzatib o'rtacha qiymatni qaytaring.", "2 4 6", "4", "C++ massiv uzunligini o'zi bermaydi; uzunlik parametrini ham uzating."),
    ],
    "Pointers": [
        ("Manzilni saqlash", "int qiymat manzilini pointerda saqlab uning qiymatini chiqaring.", "90", "90", "int* p = &qiymat shaklidan foydalaning."),
        ("Pointer bilan yangilash", "Pointer orqali asl son qiymatiga 5 qo'shing.", "10", "15", "*p += 5 asl obyektni o'zgartiradi."),
        ("Array pointer", "Pointer arifmetikasi bilan massiv elementlarini ketma-ket chiqaring.", "2 4 6", "2 4 6", "*(p+i) massivning i-elementiga murojaat qiladi."),
        ("Reference swap", "Reference parametrli funksiyada ikki son o'rnini almashtiring.", "3 8", "8 3", "Reference parametr `int&` shaklida bo'ladi."),
        ("Smart pointer", "make_unique yordamida dinamik int yarating va qiymatini chiqaring.", "42", "42", "<memory> qo'shib std::make_unique<int>(42) ishlating."),
    ],
    "OOP": [
        ("Qahramon", "Ism va HP saqlaydigan, ularni ko'rsatadigan Qahramon class tuzing.", "Ranger 100", "Ranger HP=100", "Holat va tegishli funksiyani class ichida jamlang."),
        ("Bank hisobi", "Balans private bo'lgan class va qiymatni o'qiydigan getter yozing.", "500", "500", "Tashqi kodga to'g'ridan-to'g'ri balans o'zgartirishni bermang."),
        ("Student constructor", "Ism va ballni constructor orqali oladigan Student class yarating.", "Ali 90", "Ali: 90", "Member initializer list dan foydalaning."),
        ("Destructor", "Obyekt umrining oxirida xabar chiqaradigan destructorni yozing.", "Kirish yo'q", "Obyekt tugadi", "Destructor class nomidan oldin ~ belgisi oladi."),
        ("Composition", "Car class ichida Engine obyekt saqlab uning ma'lumotini chiqaring.", "120", "Engine: 120", "Bir obyektni boshqa obyektning a'zosi sifatida saqlash mumkin."),
    ],
    "STL": [
        ("Vector", "Vector ga uchta son qo'shib hammasini range-for bilan chiqaring.", "4 1 3", "4 1 3", "<vector> va push_back ishlating."),
        ("Tartiblash", "Vector elementlarini std::sort yordamida o'sish tartibida chiqaring.", "4 1 3", "1 3 4", "sort ga begin() va end() iteratorlarini uzating."),
        ("String amallari", "So'z uzunligi va birinchi belgisini ekranga chiqaring.", "studio", "6 s", "std::string ning size() va [0] amallaridan foydalaning."),
        ("So'z sanagich", "Map yordamida har bir so'z necha marta kelganini hisoblang.", "olma nok olma", "olma 2; nok 1", "map kaliti bo'yicha qiymatni oshiring."),
        ("Stack", "Stack ga 1 va 2 qo'shib LIFO tartibida chiqarishni ko'rsating.", "1 2", "2 1", "push, top va pop ishlating; pop dan oldin empty ni tekshiring."),
    ],
    "Projects": [
        ("Loyiha skeleti", "main va kamida ikkita yordamchi funksiyali ko'p qismli dastur tuzing.", "Kirish yo'q", "Salom loyiha", "Takror ishlatiladigan qismni alohida funksiya qiling."),
        ("Kalkulyator", "Ikki son va + - * / amalini qabul qilib natijani hisoblang.", "12 * 4", "48", "Amalni tanlang va bo'lishda nolni tekshiring."),
        ("Talabalar", "Ism va ballni struct da saqlab o'rtacha ballni hisoblang.", "Ali 90; Vali 70", "O'rtacha 80", "Talaba yozuvlarini bir struct turidagi vector da saqlang."),
        ("Ombor", "Mahsulot nomi va miqdorini saqlang, tanlangan mahsulot zaxirasini chiqaring.", "Olma 12", "Qoldiq: 12", "Nomi, soni, narxini bitta struct yoki class ichida jamlang."),
        ("RPG inventar", "Qurol nomi, damage va foydalanuvchi tanlovidan inventar qismi yarating.", "2", "Kamon tanlandi", "Bir xil indekslarga tayanmasdan qurol va damage ni struct ichida birlashtiring."),
    ],
}


def explain_code_line(line):
    text = line.strip()
    if not text:
        return "Bo'sh qator kod qismlarini ajratib, o'qishni yengillashtiradi."
    if text.startswith("#include"):
        return "Kerakli standart kutubxona e'lonlarini qo'shadi."
    if text.startswith("int main"):
        return "Dastur bajarilishi main funksiyasidan boshlanadi."
    if text.startswith("class ") or text.startswith("struct "):
        return "Yangi ma'lumot turini e'lon qiladi."
    if text.startswith("public:"):
        return "public qismidagi a'zolardan class tashqarisida foydalanish mumkin."
    if text.startswith("private:"):
        return "private a'zolarni class ichidagi kod boshqaradi."
    if text.startswith("for (") or text.startswith("while ("):
        return "Takrorlash sharti va siklni boshqarish qoidalarini belgilaydi."
    if text.startswith("if ") or text.startswith("if("):
        return "Shartga qarab bajariladigan kod yo'lini tanlaydi."
    if "std::cout" in text:
        return "Qiymatni terminaldagi chiqish oqimiga yuboradi."
    if "std::cin" in text:
        return "Foydalanuvchi kiritgan qiymatni o'qiydi."
    if "std::sort" in text:
        return "Iteratorlar oralig'idagi qiymatlarni tartiblaydi."
    if "return" in text:
        return "Funksiyadan natija qaytaradi yoki uni yakunlaydi."
    if text.startswith("const "):
        return "Keyin o'zgartirilmaydigan qiymatni e'lon qiladi."
    if "std::vector" in text or "std::map" in text or "std::set" in text:
        return "STL konteynerini e'lon qilib ma'lumotni saqlaydi."
    if "++" in text or "--" in text or "+=" in text or "-=" in text:
        return "O'zgaruvchi qiymatini yangilaydi."
    if text == "}":
        return "Joriy kod bloki shu yerda tugaydi."
    return "Qiymatni e'lon qiladi yoki joriy amalni bajaradi."


def build_curriculum():
    lessons = []
    number = 1
    for module_id, (module_name, uz_name, titles) in enumerate(MODULES, start=1):
        examples_source = EXAMPLES[module_name]
        for local, lesson_title in enumerate(titles, start=1):
            picked = [examples_source[(local - 1) % len(examples_source)], examples_source[local % len(examples_source)]]
            examples = []
            for name, code, output, explanation in picked:
                examples.append({
                    "title": name,
                    "code": code,
                    "output": output.replace("\\n", "\n"),
                    "explanation": explanation,
                    "line_notes": [f"{i}. `{line.strip()}` — {explain_code_line(line)}" for i, line in enumerate(code.splitlines(), start=1)],
                })
            practice = []
            for index, (label, statement, sample_input, expected, hint) in enumerate(PRACTICE_BANKS[module_name], start=1):
                practice.append({
                    "id": f"L{number}-P{index}",
                    "title": f"{lesson_title}: {label}",
                    "difficulty": "Oson" if index <= 2 else ("O'rta" if index <= 4 else "Qiyin"),
                    "statement": statement,
                    "input": sample_input,
                    "output": expected,
                    "hint": hint,
                    "solution": "",
                })
            first_fact, second_fact = QUIZ_FACTS[module_name]
            quiz = [
                {"type": "Multiple Choice", "question": first_fact[0],
                 "choices": [first_fact[1], *first_fact[2]], "answer": 0, "explanation": first_fact[3]},
                {"type": "True / False", "question": "Kichik misollar va chekka qiymatlarni tekshirish xatoni erta topishga yordam beradi.",
                 "choices": ["To'g'ri", "Noto'g'ri"], "answer": 0,
                 "explanation": "Kichik testlar xato sababini toraytirib, tushunchani mustahkamlaydi."},
                {"type": "Code Output", "question": f"{examples[0]['title']} misoli ishga tushsa, terminalda nima chiqadi?",
                 "choices": [examples[0]["output"] or "(bo'sh qator)", "Compiler error", "Hech narsa", "0"],
                 "answer": 0, "explanation": "Natijani misoldagi boshlang'ich qiymat va amallar bo'yicha hisoblang."},
                {"type": "Multiple Choice", "question": second_fact[0],
                 "choices": [second_fact[1], *second_fact[2]], "answer": 0, "explanation": second_fact[3]},
                {"type": "Code Output", "question": f"{examples[1]['title']} misoli ishga tushsa, terminalda nima chiqadi?",
                 "choices": [examples[1]["output"] or "(bo'sh qator)", "Compiler error", "Hech narsa", "0"],
                 "answer": 0, "explanation": "Koddagi qiymatlar va bajarilish tartibini kuzatib natijani toping."},
            ]
            lessons.append({
                "id": number, "module_id": module_id, "module": module_name,
                "module_uz": uz_name, "title": lesson_title,
                "difficulty": "Boshlang'ich" if module_id <= 4 else ("O'rta" if module_id <= 8 else "Ilg'or"),
                "minutes": 20 + (number % 4) * 5,
                "goal": f"{lesson_title} mavzusini tushunib, kichik C++ dasturida mustaqil qo'llang.",
                "objectives": [
                    f"{lesson_title} atamasini o'z so'zingiz bilan tushuntirish",
                    f"{module_name} modulidagi C++ sintaksisini ishlatish",
                    "Misol natijasini oldindan taxmin qilib compiler bilan tekshirish",
                ],
                "theory": {
                    "intro": INTRO[module_name],
                    "concepts": [f"{lesson_title}: asosiy ta'rif va ishlatilish holati.",
                                 "Qiymat turi, qavslar va chegaralarni aniq tekshiring.",
                                 "Kichik misolni o'zgartirib, o'zgarishni natijada kuzating."],
                    "syntax": examples[0]["code"],
                    "note": "C++17 bilan kompilyatsiya qiling. Compiler xabarini o'qib, chekka qiymatlarni ham sinang.",
                },
                "examples": examples,
                "practice": practice,
                "summary": [f"{lesson_title} mavzusining muhim tushunchalarini ko'rib chiqing.",
                            "Kod natijasini oldindan aytib, kompilyatsiya bilan taqqoslang.",
                            "Keyingi darsdan oldin kamida bitta mashqni bajaring."],
                "next_prep": "Keyingi darsdagi yangi sintaksisni bugungi misollar bilan solishtiring.",
                "quiz": quiz,
            })
            number += 1
    return lessons
