# C++ Learning Studio

Windows 10 desktop dasturi. C++ darslari, mashqlar, testlar va statistikalar offline ishlaydi. Natijalar foydalanuvchining lokal SQLite bazasida saqlanadi. Kod muharriri C++17 ni G++ orqali kompilyatsiya qiladi.

## Talablar

- Windows 10
- Python 3.11 yoki yangiroq
- MSYS2 UCRT64 G++ (tavsiya qilinadi)

## Manba koddan ishga tushirish

Loyiha papkasida PowerShell yoki CMD oching:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

`requirements.txt` da Qt Widgets uchun PySide6 Essentials va Windows EXE yig'ish uchun PyInstaller bor. Dars, statistika, qayd, tema va backup uchun internet kerak emas. Python paketlarini birinchi marta o'rnatish internet talab qilishi mumkin.

## Eski o'quv jarayoni

Ilova oldingi 6 ta darsni tugallangan, Lesson 7 dagi RPG Inventory System vazifasini esa jarayonda deb alohida saqlaydi. Eski darslar yangi roadmap ga avtomatik qo'shilmaydi. Dashboard dan moslashtirish yoki 65 darsni boshidan boshlash mumkin.

## G++ ulash

Ilova avval `C:\msys64\ucrt64\bin\g++.exe` faylini tekshiradi. Topilmasa, **Settings** sahifasida G++ manzilini tanlang. Muharrirda `main.cpp` yoki `practice.cpp` faylini yozib, Compile yoki Run Code tugmasini bosing. Dastur 10 soniyagacha bajariladi. Run Code tugmasini birinchi marta bosganda kod kompyuteringizda ishlashi haqida ogohlantirish chiqadi.

## Kurs tarkibi va saqlanadigan fayllar

- `app/data/curriculum.json`: 12 modul, 65 dars, 130 misol, 325 mashq va 325 mini test.
- `app/assets/themes/`: dark va light QSS.
- Windows ma'lumotlar bazasi: `%LOCALAPPDATA%\CppLearningStudio\studio.sqlite3`.
- Dars holati, editor fayllari, urinishlar, testlar, study time, qaydlar va sozlamalar SQLite da qoladi.

## Backup va eksport

**Settings** sahifasida SQLite backup yoki JSON eksport tugmasidan foydalaning. Reset Progress oldidan nusxa oling. Baza ilova papkasidan alohida Windows foydalanuvchi profilida turadi; EXE yangilanganda ham saqlanadi.

## Windows EXE yig'ish

```bat
build_windows.bat
```

EXE quyidagi manzilda yaratiladi:

```text
dist\C++ Learning Studio\C++ Learning Studio.exe
```

PyInstaller papkasini EXE bilan birga saqlang. G++ alohida o'rnatilgan bo'lishi kerak. Foydalanuvchi bazasi EXE papkasida emas, Windows profilida yaratiladi.

