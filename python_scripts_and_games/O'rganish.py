# Pythonda ma'lumot turlari
# print("Assalomu aleykum!!!")
# "satr" , 15 , 15.7 , True , False #str , int , float , bool
#"Assalomu aleykum" , "15" "15.7"#"Assalomu aleykum , 15,15.7" Bular satr hisoblanadi.
#name = "Olim"#Bu "name = "Olim" o'zgaruchi deb ataladi."O'zgaruvchilar kompyuter xotirasida saqlanyotgan ma'lumotga havola hisoblanadi.
# (3-dars)
#Pythonda satr metodlari bilan ishlash.
#Metod deb , ma'lum bir obyekt bilan ishlovchi funksiyaga aytiladi(Dastulashda).

# Formatlash:
    # format()
    # capitalize() -Satrni (birinchi harfi kichik bo'lsa)birinchi harfini bosh harf bilan yozib beradi.Masalan:"Pythonda satr metodlari bilan ishlash".capitalize.Har bir formatlash buyrug'idan oldin .(nuqta) qo'yilishi shart.Bo'lmasa xato hisoblanadi.                                                 
    # title()
    # upper()
    # lower()
#Tekshirish:
    # isalnum()
    # isdigit()
    # istitle()
    # isupper()
    # islower()
    # startswith()
    # endswith()
# Qidiruv:
    # find()
    # index()
    # count()
# O'zgartirish:
    # replace()
    # split()
    # strip()
# ...
#Shartlar:
#if,elif,else.
#name = input("Ismingizni kiriting!")
# if (len(name))>=3:
    # print("Qabul qilindi!")
# else:
    # print("Qabul qilinmadi,Xato!Qaytadan urinib ko'ring!")


# Qo'shimcha o'rganish uchun:
# Python - class va object

# object oriented programming (OOP) - bu dasturlash paradigmasi bo'lib, u obyektlar va ularning o'zaro aloqalariga asoslanadi. OOP asosiy tushunchalari quyidagilar:
# 1. Class (Sinf): Obyektlarning xususiyatlari va metodlarini belgilovchi shablon. Masalan, "Avtomobil" sinfi.
# 2. Object (Obyekt): Sinfdan yaratilgan aniq nusxa. Masalan, "Mening avtomobilim" obyekt.
# 3. Inheritance (Merosi): Bir sinfning boshqa sinfdan xususiyatlarni va metodlarni meros qilib olish imkoniyati. Masalan, "Elektr avtomobil" "Avtomobil" sinfidagi xususiyatlarni olishi mumkin.
# 4. Polymorphism (Polimorfizm): Bir metodning bir nechta turli shakllarda ishlashi. Masalan, "Avtomobil" sinfidagi "harakatlanish" metodi "Elektr avtomobil" va "Benzi avtomobil" uchun turlicha ishlashi mumkin.
# 5. Encapsulation (Kapsulyatsiya): Obyektning ichki    xususiyatlarini va metodlarini tashqi dunyodan yashirish. Masalan, "Avtomobil" sinfidagi "muharrir" xususiyati faqat sinf ichida ishlatilishi mumkin.                   
# class -> object
# properties -> nouns - otlari
# methods    -> verbs - fe'llar

class Mashina:
    def __init__(self, model, rang, narx):
        self.model = model  # Obyektning modeli
        self.rang = rang    # Obyektning rangi
        self.narx = narx    # Obyektning narxi
    
    def boshlash(self):\
        print("Mashina boshlandi")
    def signal(self):   
        print("Mashina signal berdi")
    

jentra = Mashina("Jentra", "oq", 120000000)
#print(jentra)
jentra.boshlash()  # Obyektning boshlash metodini chaqirish
jentra.signal()



















