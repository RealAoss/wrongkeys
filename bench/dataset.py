"""Development set for wrongkeys.

IMPORTANT: this set was written by the same author as the word lists and
sample sentences inside the package, and the detection thresholds were tuned
on it.  Numbers measured here are optimistic.  A blind set written by someone
else (bench/blind.py) is the fair test.

Contents
--------
PHRASES[lang]   200 correct phrases per language: 60 with four or more words,
                70 with two or three words, 70 single words (50 common words,
                10 names, 10 very short words).  The six lists are rough
                translations of each other.
LEAVE_ALONE     correct text that must never be changed: code, URLs, e-mail
                addresses, numbers, short tokens and abbreviations, names and
                Latin-script text in other languages, mixed-language sentences.

Every phrase is used twice: as written (must be left alone) and remapped with
``convert`` to simulate typing it on the wrong layout (must be repaired).
English phrases are mistyped on each of the five other layouts; phrases in
the other languages are mistyped on the US layout.
"""

from __future__ import annotations

PHRASES: dict[str, str] = {}

PHRASES["en"] = """
are you coming home tonight
I will be there in ten minutes
what do you want for dinner
did you see the game last night
I can't talk right now, call you later
where did you put my keys
please send me the address again
we should meet for coffee next week
I am on my way to work
do you have time to talk tomorrow
thank you so much for the gift
the meeting was moved to three o'clock
I don't understand what you mean
how do I get to the airport
it has been raining here since the morning
my phone battery is almost dead
can you help me with my homework
I missed the last bus home
let me know when you arrive
what is the name of this song
I am looking for a cheap hotel near the beach
how to make bread at home
best places to visit in summer
what time does the bank open
how to learn a new language fast
where can I buy tickets online
how many days are left until the holiday
the doctor said I need to rest
my sister is getting married next month
I have not slept well for two days
the food in this restaurant is very good
I think you are right about that
don't forget to bring your passport
we went to the sea with the kids
I am learning to play the guitar
the shop closes at nine in the evening
can I pay with a credit card
he is the best teacher in our school
I lost my wallet on the train
the movie starts in half an hour
who is going to drive the car
I love you more than anything
see you tomorrow at the office
this is the best day of my life
why did you not answer the phone
I need a new pair of shoes
she speaks three languages very well
the internet is not working again
please open the window, it is hot
good morning everyone, have a nice day
I want to order a large pizza
my father works in a big hospital
what is the weather like tomorrow
it was a long and hard week
we are waiting for you outside
I bought a new phone yesterday
could you repeat that more slowly please
the children went to bed early
how old is your little brother
I will write to you after lunch
good morning
thank you
see you soon
how are you
I love you
where are you
what's up
no problem
of course
good night
happy birthday
I don't know
call me
wait a minute
come here
let's go
me too
not now
very good
one moment please
I am tired
are you sure
what happened
see you tomorrow
well done
I am hungry
it is late
good luck
never mind
sounds good
weather tomorrow
cheap flights
pizza recipe
football results
train schedule
online dictionary
free music
new movies
chicken soup recipe
phone repair
best restaurants
city map
used cars
job offers
news today
my friend
big house
red car
cold water
hot coffee
new phone
old city
little girl
black cat
long road
open the door
close the window
send a message
buy bread
read this book
I'm at home
in the morning
after work
with my family
on the table
next week
last year
every day
too expensive
almost done
hello
thanks
yes
no
please
sorry
today
tomorrow
good
why
where
when
home
work
school
water
coffee
bread
friend
family
mother
father
brother
sister
love
time
money
city
street
house
book
phone
car
weather
music
movie
game
morning
night
week
year
big
small
new
beautiful
fast
maybe
always
never
now
John
Mary
David
Sarah
Michael
Emma
James
Anna
Robert
Linda
I
a
we
he
it
is
do
go
me
up
"""

PHRASES["ru"] = """
ты придешь сегодня домой вечером
я буду там через десять минут
что ты хочешь на ужин
ты видел вчера вечером игру
я сейчас не могу говорить, перезвоню позже
куда ты положил мои ключи
пожалуйста, пришли мне адрес еще раз
нам надо встретиться на кофе на следующей неделе
я уже еду на работу
у тебя есть время поговорить завтра
большое тебе спасибо за подарок
встречу перенесли на три часа
я не понимаю, что ты имеешь в виду
как мне добраться до аэропорта
здесь с самого утра идет дождь
у меня почти сел телефон
ты можешь помочь мне с домашним заданием
я опоздал на последний автобус домой
дай мне знать, когда приедешь
как называется эта песня
я ищу недорогой отель рядом с пляжем
как испечь хлеб в домашних условиях
лучшие места для отдыха летом
во сколько открывается банк
как быстро выучить новый язык
где можно купить билеты онлайн
сколько дней осталось до праздника
врач сказал, что мне нужно отдохнуть
моя сестра выходит замуж в следующем месяце
я плохо сплю уже два дня
еда в этом ресторане очень вкусная
я думаю, ты прав насчет этого
не забудь взять с собой паспорт
мы ездили на море с детьми
я учусь играть на гитаре
магазин закрывается в девять вечера
можно заплатить кредитной картой
он лучший учитель в нашей школе
я потерял кошелек в поезде
фильм начинается через полчаса
кто будет вести машину
я люблю тебя больше всего на свете
увидимся завтра в офисе
это лучший день в моей жизни
почему ты не ответил на звонок
мне нужна новая пара обуви
она очень хорошо говорит на трех языках
интернет опять не работает
открой, пожалуйста, окно, здесь жарко
всем доброе утро, хорошего дня
я хочу заказать большую пиццу
мой отец работает в большой больнице
какая завтра будет погода
это была длинная и тяжелая неделя
мы ждем тебя на улице
я вчера купил новый телефон
повторите, пожалуйста, еще раз помедленнее
дети рано легли спать
сколько лет твоему младшему брату
я напишу тебе после обеда
доброе утро
спасибо большое
до скорой встречи
как твои дела
я тебя люблю
ты где сейчас
что нового
без проблем
конечно да
спокойной ночи
с днем рождения
я не знаю
позвони мне
подожди минутку
иди сюда
пошли скорее
я тоже
не сейчас
очень хорошо
одну минуту пожалуйста
я очень устал
ты уверен
что случилось
увидимся завтра
отличная работа
я хочу есть
уже поздно
желаю удачи
ничего страшного
звучит неплохо
погода на завтра
дешевые авиабилеты
рецепт пиццы
результаты футбольных матчей
расписание поездов
онлайн словарь
бесплатная музыка
новые фильмы
рецепт куриного супа
ремонт телефонов
лучшие рестораны
карта города
подержанные автомобили
вакансии и работа
новости сегодня
мой друг
большой дом
красная машина
холодная вода
горячий кофе
новый телефон
старый город
маленькая девочка
черная кошка
длинная дорога
открой дверь
закрой окно
отправь сообщение
купи хлеба
прочитай эту книгу
я сейчас дома
завтра утром
после работы
с моей семьей
на столе
на следующей неделе
в прошлом году
каждый день
слишком дорого
почти готово
привет
спасибо
да
нет
пожалуйста
извините
сегодня
завтра
хорошо
почему
где
когда
дом
работа
школа
вода
кофе
хлеб
друг
семья
мама
папа
брат
сестра
любовь
время
деньги
город
улица
квартира
книга
телефон
машина
погода
музыка
фильм
игра
утро
ночь
неделя
год
большой
маленький
новый
красивый
быстро
наверное
всегда
никогда
сейчас
Иван
Мария
Сергей
Ольга
Дмитрий
Наташа
Андрей
Елена
Алексей
Татьяна
я
ты
он
мы
не
на
и
в
но
вот
"""

PHRASES["uk"] = """
ти прийдеш сьогодні додому ввечері
я буду там через десять хвилин
що ти хочеш на вечерю
ти бачив учора ввечері гру
я зараз не можу говорити, передзвоню пізніше
куди ти поклав мої ключі
будь ласка, надішли мені адресу ще раз
нам треба зустрітися на каву наступного тижня
я вже їду на роботу
у тебе є час поговорити завтра
дуже тобі дякую за подарунок
зустріч перенесли на третю годину
я не розумію, що ти маєш на увазі
як мені дістатися до аеропорту
тут із самого ранку йде дощ
у мене майже розрядився телефон
ти можеш допомогти мені з домашнім завданням
я запізнився на останній автобус додому
дай мені знати, коли приїдеш
як називається ця пісня
я шукаю недорогий готель біля пляжу
як спекти хліб у домашніх умовах
найкращі місця для відпочинку влітку
о котрій відкривається банк
як швидко вивчити нову мову
де можна купити квитки онлайн
скільки днів залишилося до свята
лікар сказав, що мені треба відпочити
моя сестра виходить заміж наступного місяця
я погано сплю вже два дні
їжа в цьому ресторані дуже смачна
я думаю, ти маєш рацію щодо цього
не забудь взяти з собою паспорт
ми їздили на море з дітьми
я вчуся грати на гітарі
магазин зачиняється о дев'ятій вечора
можна заплатити кредитною карткою
він найкращий учитель у нашій школі
я загубив гаманець у потязі
фільм починається через пів години
хто буде вести машину
я кохаю тебе понад усе на світі
побачимося завтра в офісі
це найкращий день у моєму житті
чому ти не відповів на дзвінок
мені потрібна нова пара взуття
вона дуже добре розмовляє трьома мовами
інтернет знову не працює
відчини, будь ласка, вікно, тут спекотно
усім доброго ранку, гарного дня
я хочу замовити велику піцу
мій батько працює у великій лікарні
яка завтра буде погода
це був довгий і важкий тиждень
ми чекаємо на тебе на вулиці
я вчора купив новий телефон
повторіть, будь ласка, ще раз повільніше
діти рано лягли спати
скільки років твоєму молодшому братові
я напишу тобі після обіду
доброго ранку
дуже дякую
до скорої зустрічі
як твої справи
я тебе кохаю
ти де зараз
що нового
без проблем
звичайно так
на добраніч
з днем народження
я не знаю
подзвони мені
зачекай хвилинку
йди сюди
ходімо швидше
я теж
не зараз
дуже добре
одну хвилину будь ласка
я дуже втомився
ти впевнений
що сталося
побачимося завтра
чудова робота
я хочу їсти
вже пізно
бажаю успіху
нічого страшного
звучить непогано
погода на завтра
дешеві авіаквитки
рецепт піци
результати футбольних матчів
розклад потягів
онлайн словник
безкоштовна музика
нові фільми
рецепт курячого супу
ремонт телефонів
найкращі ресторани
карта міста
вживані автомобілі
вакансії та робота
новини сьогодні
мій друг
великий будинок
червона машина
холодна вода
гаряча кава
новий телефон
старе місто
маленька дівчинка
чорна кішка
довга дорога
відчини двері
зачини вікно
надішли повідомлення
купи хліба
прочитай цю книгу
я зараз вдома
завтра вранці
після роботи
з моєю родиною
на столі
наступного тижня
минулого року
кожного дня
занадто дорого
майже готово
привіт
дякую
так
ні
прошу
вибачте
сьогодні
завтра
добре
чому
де
коли
дім
робота
школа
вода
кава
хліб
друг
родина
мама
тато
брат
сестра
любов
час
гроші
місто
вулиця
квартира
книга
телефон
машина
погода
музика
фільм
гра
ранок
ніч
тиждень
рік
великий
маленький
новий
гарний
швидко
мабуть
завжди
ніколи
зараз
Іван
Марія
Сергій
Ольга
Дмитро
Наталя
Андрій
Олена
Тарас
Оксана
я
ти
він
ми
не
на
і
в
але
ось
"""

PHRASES["el"] = """
θα έρθεις σπίτι απόψε το βράδυ
θα είμαι εκεί σε δέκα λεπτά
τι θέλεις να φάμε για βραδινό
είδες το παιχνίδι χθες το βράδυ
δεν μπορώ να μιλήσω τώρα, θα σε πάρω αργότερα
πού έβαλες τα κλειδιά μου
σε παρακαλώ στείλε μου ξανά τη διεύθυνση
πρέπει να βρεθούμε για καφέ την άλλη εβδομάδα
είμαι στον δρόμο για τη δουλειά
έχεις χρόνο να μιλήσουμε αύριο
σε ευχαριστώ πάρα πολύ για το δώρο
η συνάντηση μεταφέρθηκε στις τρεις η ώρα
δεν καταλαβαίνω τι εννοείς
πώς μπορώ να πάω στο αεροδρόμιο
εδώ βρέχει από το πρωί
η μπαταρία του κινητού μου σχεδόν τελείωσε
μπορείς να με βοηθήσεις με τα μαθήματά μου
έχασα το τελευταίο λεωφορείο για το σπίτι
πες μου όταν φτάσεις
πώς λέγεται αυτό το τραγούδι
ψάχνω ένα φθηνό ξενοδοχείο κοντά στην παραλία
πώς να φτιάξω ψωμί στο σπίτι
τα καλύτερα μέρη για διακοπές το καλοκαίρι
τι ώρα ανοίγει η τράπεζα
πώς να μάθω γρήγορα μια νέα γλώσσα
πού μπορώ να αγοράσω εισιτήρια στο διαδίκτυο
πόσες μέρες έμειναν μέχρι τη γιορτή
ο γιατρός είπε ότι πρέπει να ξεκουραστώ
η αδελφή μου παντρεύεται τον άλλο μήνα
δεν έχω κοιμηθεί καλά εδώ και δύο μέρες
το φαγητό σε αυτό το εστιατόριο είναι πολύ νόστιμο
νομίζω ότι έχεις δίκιο σε αυτό
μην ξεχάσεις να πάρεις το διαβατήριό σου
πήγαμε στη θάλασσα με τα παιδιά
μαθαίνω να παίζω κιθάρα
το μαγαζί κλείνει στις εννιά το βράδυ
μπορώ να πληρώσω με πιστωτική κάρτα
είναι ο καλύτερος δάσκαλος στο σχολείο μας
έχασα το πορτοφόλι μου στο τρένο
η ταινία αρχίζει σε μισή ώρα
ποιος θα οδηγήσει το αυτοκίνητο
σε αγαπώ πιο πολύ από οτιδήποτε
τα λέμε αύριο στο γραφείο
αυτή είναι η καλύτερη μέρα της ζωής μου
γιατί δεν σήκωσες το τηλέφωνο
χρειάζομαι ένα καινούριο ζευγάρι παπούτσια
μιλάει πολύ καλά τρεις γλώσσες
το ίντερνετ πάλι δεν δουλεύει
άνοιξε το παράθυρο σε παρακαλώ, κάνει ζέστη
καλημέρα σε όλους, να έχετε μια όμορφη μέρα
θέλω να παραγγείλω μια μεγάλη πίτσα
ο πατέρας μου δουλεύει σε ένα μεγάλο νοσοκομείο
τι καιρό θα κάνει αύριο
ήταν μια μεγάλη και δύσκολη εβδομάδα
σε περιμένουμε έξω στον δρόμο
αγόρασα καινούριο κινητό χθες
μπορείτε να το επαναλάβετε πιο αργά παρακαλώ
τα παιδιά πήγαν νωρίς για ύπνο
πόσων χρονών είναι ο μικρός σου αδελφός
θα σου γράψω μετά το μεσημεριανό
καλημέρα σας
ευχαριστώ πολύ
τα λέμε σύντομα
τι κάνεις
σε αγαπώ
πού είσαι
τι νέα
κανένα πρόβλημα
φυσικά ναι
καληνύχτα σας
χρόνια πολλά
δεν ξέρω
πάρε με τηλέφωνο
περίμενε ένα λεπτό
έλα εδώ
πάμε γρήγορα
κι εγώ
όχι τώρα
πολύ καλά
μια στιγμή παρακαλώ
είμαι πολύ κουρασμένος
είσαι σίγουρος
τι έγινε
τα λέμε αύριο
μπράβο σου
πεινάω πολύ
είναι αργά
καλή επιτυχία
δεν πειράζει
ακούγεται καλό
καιρός αύριο
φθηνές πτήσεις
συνταγή για πίτσα
αποτελέσματα ποδοσφαίρου
δρομολόγια τρένων
λεξικό στο διαδίκτυο
δωρεάν μουσική
νέες ταινίες
συνταγή για κοτόσουπα
επισκευή κινητών
τα καλύτερα εστιατόρια
χάρτης της πόλης
μεταχειρισμένα αυτοκίνητα
αγγελίες για δουλειά
ειδήσεις σήμερα
ο φίλος μου
μεγάλο σπίτι
κόκκινο αυτοκίνητο
κρύο νερό
ζεστός καφές
καινούριο τηλέφωνο
παλιά πόλη
μικρό κορίτσι
μαύρη γάτα
μακρύς δρόμος
άνοιξε την πόρτα
κλείσε το παράθυρο
στείλε ένα μήνυμα
αγόρασε ψωμί
διάβασε αυτό το βιβλίο
είμαι στο σπίτι
αύριο το πρωί
μετά τη δουλειά
με την οικογένειά μου
πάνω στο τραπέζι
την άλλη εβδομάδα
πέρσι το καλοκαίρι
κάθε μέρα
πολύ ακριβό
σχεδόν έτοιμο
γεια
ευχαριστώ
ναι
όχι
παρακαλώ
συγγνώμη
σήμερα
αύριο
καλά
γιατί
πού
πότε
σπίτι
δουλειά
σχολείο
νερό
καφές
ψωμί
φίλος
οικογένεια
μητέρα
πατέρας
αδελφός
αδελφή
αγάπη
χρόνος
χρήματα
πόλη
δρόμος
διαμέρισμα
βιβλίο
τηλέφωνο
αυτοκίνητο
καιρός
μουσική
ταινία
παιχνίδι
πρωί
νύχτα
εβδομάδα
χρόνια
μεγάλος
μικρός
καινούριος
όμορφος
γρήγορα
ίσως
πάντα
ποτέ
τώρα
Γιάννης
Μαρία
Γιώργος
Ελένη
Νίκος
Κατερίνα
Κώστας
Σοφία
Δημήτρης
Άννα
εγώ
εσύ
και
να
το
με
σε
θα
δεν
τι
"""

PHRASES["he"] = """
אתה בא הביתה הערב
אני אהיה שם בעוד עשר דקות
מה אתה רוצה לארוחת ערב
ראית את המשחק אתמול בלילה
אני לא יכול לדבר עכשיו, אתקשר אחר כך
איפה שמת את המפתחות שלי
בבקשה תשלח לי שוב את הכתובת
אנחנו צריכים להיפגש לקפה בשבוע הבא
אני בדרך לעבודה עכשיו
יש לך זמן לדבר מחר
תודה רבה לך על המתנה
הפגישה נדחתה לשעה שלוש
אני לא מבין למה אתה מתכוון
איך אני מגיע לשדה התעופה
יורד כאן גשם מהבוקר
הסוללה בטלפון שלי כמעט נגמרה
אתה יכול לעזור לי בשיעורי הבית
פספסתי את האוטובוס האחרון הביתה
תודיע לי כשאתה מגיע
איך קוראים לשיר הזה
אני מחפש מלון זול ליד החוף
איך מכינים לחם בבית
המקומות הכי יפים לטייל בקיץ
באיזו שעה נפתח הבנק
איך לומדים שפה חדשה מהר
איפה אפשר לקנות כרטיסים באינטרנט
כמה ימים נשארו עד החג
הרופא אמר שאני צריך לנוח
אחותי מתחתנת בחודש הבא
לא ישנתי טוב כבר יומיים
האוכל במסעדה הזאת מאוד טעים
אני חושב שאתה צודק בעניין הזה
אל תשכח להביא את הדרכון שלך
נסענו לים עם הילדים
אני לומד לנגן בגיטרה
החנות נסגרת בתשע בערב
אפשר לשלם בכרטיס אשראי
הוא המורה הכי טוב בבית הספר שלנו
איבדתי את הארנק שלי ברכבת
הסרט מתחיל בעוד חצי שעה
מי הולך לנהוג במכונית
אני אוהב אותך יותר מכל דבר
נתראה מחר במשרד
זה היום הכי טוב בחיים שלי
למה לא ענית לטלפון
אני צריך זוג נעליים חדש
היא מדברת שלוש שפות טוב מאוד
האינטרנט שוב לא עובד
תפתח בבקשה את החלון, חם פה
בוקר טוב לכולם, שיהיה יום נעים
אני רוצה להזמין פיצה גדולה
אבא שלי עובד בבית חולים גדול
איך יהיה מזג האוויר מחר
זה היה שבוע ארוך וקשה
אנחנו מחכים לך בחוץ
קניתי טלפון חדש אתמול
אפשר לחזור על זה יותר לאט בבקשה
הילדים הלכו לישון מוקדם
בן כמה אח שלך הקטן
אני אכתוב לך אחרי ארוחת הצהריים
בוקר טוב
תודה רבה
נתראה בקרוב
מה שלומך
אני אוהב אותך
איפה אתה
מה נשמע
אין בעיה
ברור שכן
לילה טוב
יום הולדת שמח
אני לא יודע
תתקשר אליי
חכה רגע
בוא הנה
יאללה הולכים
גם אני
לא עכשיו
טוב מאוד
רגע אחד בבקשה
אני עייף מאוד
אתה בטוח
מה קרה
נתראה מחר
כל הכבוד
אני רעב
כבר מאוחר
בהצלחה רבה
לא נורא
נשמע טוב
מזג האוויר מחר
טיסות זולות
מתכון לפיצה
תוצאות כדורגל
לוח זמנים רכבת
מילון אונליין
מוזיקה בחינם
סרטים חדשים
מתכון למרק עוף
תיקון טלפונים
המסעדות הכי טובות
מפה של העיר
מכוניות יד שנייה
הצעות עבודה
חדשות היום
חבר שלי
בית גדול
מכונית אדומה
מים קרים
קפה חם
טלפון חדש
העיר העתיקה
ילדה קטנה
חתול שחור
דרך ארוכה
תפתח את הדלת
תסגור את החלון
תשלח הודעה
תקנה לחם
תקרא את הספר הזה
אני בבית
מחר בבוקר
אחרי העבודה
עם המשפחה שלי
על השולחן
בשבוע הבא
בשנה שעברה
כל יום
יקר מדי
כמעט מוכן
שלום
תודה
כן
לא
בבקשה
סליחה
היום
מחר
טוב
למה
איפה
מתי
בית
עבודה
לימודים
מים
קפה
לחם
חבר
משפחה
אמא
אבא
אח
אחות
אהבה
זמן
כסף
עיר
רחוב
דירה
ספר
טלפון
מכונית
חורף
מוזיקה
סרט
משחק
בוקר
לילה
שבוע
שנה
גדול
קטן
חדש
יפה
מהר
אולי
תמיד
אף
עכשיו
דוד
שרה
משה
רחל
יוסי
נועה
דניאל
תמר
אבי
מיכל
אני
את
הוא
זה
של
על
עם
מה
כי
גם
"""

PHRASES["ar"] = """
هل ستأتي إلى البيت الليلة
سأكون هناك بعد عشر دقائق
ماذا تريد على العشاء
هل شاهدت المباراة أمس في الليل
لا أستطيع الكلام الآن، سأتصل بك لاحقا
أين وضعت مفاتيحي
من فضلك أرسل لي العنوان مرة ثانية
يجب أن نلتقي على فنجان قهوة الأسبوع القادم
أنا في الطريق إلى العمل
هل عندك وقت للحديث غدا
شكرا جزيلا لك على الهدية
تم تأجيل الاجتماع إلى الساعة الثالثة
لا أفهم ماذا تقصد
كيف أصل إلى المطار
المطر ينزل هنا منذ الصباح
بطارية هاتفي على وشك أن تنتهي
هل يمكنك مساعدتي في الواجب المدرسي
فاتتني آخر حافلة إلى البيت
أخبرني عندما تصل
ما اسم هذه الأغنية
أبحث عن فندق رخيص قريب من الشاطئ
طريقة عمل الخبز في البيت
أفضل الأماكن للسفر في الصيف
متى يفتح البنك أبوابه
كيف أتعلم لغة جديدة بسرعة
أين يمكنني شراء التذاكر عبر الإنترنت
كم يوما بقي حتى العيد
قال الطبيب إنني بحاجة إلى الراحة
أختي ستتزوج في الشهر القادم
لم أنم جيدا منذ يومين
الطعام في هذا المطعم لذيذ جدا
أعتقد أنك محق في هذا الأمر
لا تنس أن تحضر جواز سفرك
ذهبنا إلى البحر مع الأولاد
أتعلم العزف على الجيتار
المحل يغلق في الساعة التاسعة مساء
هل يمكنني الدفع ببطاقة الائتمان
هو أفضل معلم في مدرستنا
أضعت محفظتي في القطار
الفيلم يبدأ بعد نصف ساعة
من الذي سيقود السيارة
أحبك أكثر من أي شيء
أراك غدا في المكتب
هذا أجمل يوم في حياتي
لماذا لم ترد على الهاتف
أحتاج إلى حذاء جديد
هي تتكلم ثلاث لغات بشكل جيد جدا
الإنترنت لا يعمل مرة أخرى
افتح النافذة من فضلك، الجو حار
صباح الخير للجميع، أتمنى لكم يوما سعيدا
أريد أن أطلب بيتزا كبيرة
أبي يعمل في مستشفى كبير
كيف سيكون الطقس غدا
كان أسبوعا طويلا وصعبا
نحن ننتظرك في الخارج
اشتريت هاتفا جديدا أمس
هل يمكنك أن تعيد ذلك ببطء من فضلك
ذهب الأطفال إلى النوم مبكرا
كم عمر أخيك الصغير
سأكتب لك بعد الغداء
صباح الخير
شكرا جزيلا
أراك قريبا
كيف حالك
أنا أحبك
أين أنت
ما الأخبار
لا مشكلة
بالتأكيد نعم
تصبح على خير
عيد ميلاد سعيد
لا أعرف
اتصل بي
انتظر دقيقة
تعال هنا
هيا بنا
وأنا أيضا
ليس الآن
جيد جدا
لحظة من فضلك
أنا متعب جدا
هل أنت متأكد
ماذا حدث
أراك غدا
أحسنت صنعا
أنا جائع
الوقت متأخر
حظا سعيدا
لا بأس
يبدو جيدا
الطقس غدا
تذاكر طيران رخيصة
طريقة عمل البيتزا
نتائج مباريات اليوم
مواعيد القطارات
قاموس عربي إنجليزي
أغاني مجانا
أفلام جديدة
طريقة شوربة الدجاج
تصليح الهواتف
أفضل المطاعم
خريطة المدينة
سيارات مستعملة للبيع
وظائف شاغرة
أخبار اليوم
صديقي العزيز
بيت كبير
سيارة حمراء
ماء بارد
قهوة ساخنة
هاتف جديد
المدينة القديمة
بنت صغيرة
قطة سوداء
طريق طويل
افتح الباب
أغلق النافذة
أرسل رسالة
اشتر خبزا
اقرأ هذا الكتاب
أنا في البيت
غدا في الصباح
بعد العمل
مع عائلتي
على الطاولة
الأسبوع القادم
السنة الماضية
كل يوم
غالي جدا
تقريبا جاهز
مرحبا
شكرا
نعم
لا
تفضل
آسف
اليوم
غدا
جيد
لماذا
أين
متى
بيت
عمل
مدرسة
ماء
قهوة
خبز
صديق
عائلة
أمي
أبي
أخي
أختي
حب
وقت
مال
مدينة
شارع
شقة
كتاب
هاتف
سيارة
الطقس
موسيقى
فيلم
لعبة
صباح
ليل
أسبوع
سنة
كبير
صغير
جديد
جميل
بسرعة
ربما
دائما
أبدا
الآن
محمد
فاطمة
أحمد
مريم
علي
سارة
يوسف
ليلى
خالد
نور
أنا
هو
هي
من
في
ما
قد
يا
عن
مع
"""

# Category -> correct texts that must be returned unchanged.
LEAVE_ALONE: dict[str, list[str]] = {
    "code": [
        "for i in range(10): print(i)",
        "git commit -m 'fix typo'",
        "npm install --save-dev typescript",
        "SELECT * FROM users WHERE id = 5;",
        "const x = arr.map(v => v * 2);",
        "pip install requests",
        "cd /usr/local/bin && ls -la",
        "if (x == null) return;",
        "def main(argv=None):",
        "docker run -it ubuntu bash",
        "x += 1",
        "import numpy as np",
        "std::vector<int> v;",
        'printf("%d\\n", n);',
        "chmod +x run.sh",
        "sudo apt update",
        "kubectl get pods",
        "grep -rn TODO src",
        "ssh root@localhost",
        "ls -la ~/Downloads",
        "use `git status` to check",
        "run `pip list` first",
        "var_name = other_var",
        "C:\\Windows\\System32",
        "#include <stdio.h>",
        "</div>",
        '{ "key": "value" }',
        "0x1F4A9",
        "v2.3.1",
        "sha256sum file.iso",
        "while true; do sleep 1; done",
        "let mut count = 0;",
        "return None",
        "echo $PATH",
        "git push origin main",
    ],
    "url_email_handle": [
        "https://example.com/path?q=1",
        "www.example.org",
        "user@example.com",
        "see example.com for details",
        "mail me at user@example.com please",
        "@someone thanks for the tip",
        "#mondaymotivation",
        "ftp://files.example.net/pub",
        "index.html",
        "README.md",
        "http://localhost:8080/api",
        "follow @wrongkeys on github.com",
        "пиши на user@example.com",
        "الموقع https://example.com",
        "האתר www.example.org",
    ],
    "number": [
        "12345", "3.14159", "12:30", "2026-11-24", "+1 555 0100", "100%", "1,000,000", "50 kg", "10 km",
        "24/7", "5 + 5 = 10", "№ 5", "2 + 2", "1.", "(1)", "$20", "9:00 am", "room 101",
    ],
    "short_token": [
        "ok", "id", "no", "hi", "yo", "k", "lol", "omg", "btw", "idk", "thx", "pls", "brb", "np", "gg",
        "tbh", "fyi", "asap", "wtf", "imo", "tv", "pc", "usb", "wifi", "gps", "atm", "ceo", "faq", "diy",
        "rip", "vs", "etc", "aka", "ps", "pm", "am", "hmm", "ugh", "xd", "zzz", "abc", "xyz", "qwerty",
        "asdf", "aaa", "hahaha", "mmm", "brr", "psst", "shh", "tl;dr", "w/o", "n/a", "a.m.", "e.g.",
        "i.e.", "x", "y", "z", "q", "DNA", "NASA", "USA", "HTML", "OK", "FBI", "ок", "да", "نعم", "כן",
        "ναι", "так", "хм", "ха-ха", "ههههه", "חחח", "χαχα",
    ],
    "name_or_latin_foreign": [
        "Nguyen", "Krzysztof", "Dmitri", "Mohammed", "Yossi", "Giorgos", "Tokyo", "Zürich", "São Paulo",
        "Jörg", "bonjour tout le monde", "guten Morgen", "hola amigo", "ciao bella", "merci beaucoup",
        "habibi yalla", "spasibo bolshoe", "privet kak dela", "shalom chaverim", "kalimera file mou",
        "inshallah bukra", "mabrouk", "sayonara", "danke schön", "je ne sais pas", "wie geht es dir",
        "que tal", "arigato", "dziękuję bardzo", "merhaba nasılsın", "xin chào", "tschüss",
        "grazie mille", "obrigado", "skål", "kubernetes", "nginx", "postgresql", "typescript", "linux",
        "iphone", "wikipedia", "youtube", "gmail", "whatsapp", "bluetooth", "photoshop", "javascript",
        "github", "stackoverflow", "ubuntu", "xbox", "playstation", "ikea", "pfizer",
    ],
    "english_words": """
gym pub zip tax fox owl ant bee cow pig hen egg jam pie tea ice oil gas ink mud fog dew sky hut inn
map bag box cup jar lid mug pan pot rug toy van jet oar axe bow gun net web hub fan fur gem ivy oak
elm ash bay cap dam den dig dip dot dry due dye ear elk era eve fee fig fin fit flu fry gap gum guy
hat hay hip hit hop hug jaw jog joy kid kit lab lap law leg lip log mat mix mob mop nap nod nun nut
odd pad pal paw pea peg pet pin pit pub rag ram rat raw rib rim rob rod rot row rub rye sad sap sew
shy sip ski sly sob spy sum tab tag tan tap tar tie tin tip toe ton tub tug urn vet vow wax wig wit
yak yam zoo able acid aged also area army atom aunt axis bake bald band bark barn bath beam bean bear
beef bell belt bend bike bill bite blow boat bold bone boot bowl bulb bulk burn bush calm camp cane
card cart cash cave chef chin chip clay clip club coal coat coin comb cord cork corn crab crew crop
crow cube curl dawn deck deer desk dial diet dirt dish dock doll dose dove drum duck dust duty
airport balcony blanket cabbage cabinet captain ceiling chicken climate compass concert cottage
curtain diamond dolphin elephant engineer factory festival fountain furniture gardener grateful
hamster harvest horizon journey kitchen ladder lantern library magazine mountain mushroom necklace
notebook operator painting passenger pharmacy pineapple platform pumpkin quarter rainbow sandwich
scissors shoulder skeleton sparrow squirrel staircase strawberry telescope thunder umbrella vacation
village volcano whisper wizard yoghurt zipper absolutely beautiful comfortable dangerous exciting
fantastic generous horrible incredible jealous knowledge language marvelous necessary ordinary
peaceful question remarkable schedule terrible unusual valuable wonderful yesterday
algorithm database developer framework interface keyboard literal middleware namespace operator
pipeline protocol recursive runtime sandbox terminal variable viewport webhook wrapper
banana drama idea panorama photo tone problem program system method energy pilot atom ocean
""".split(),
    "mixed": [
        "I learned the word привет today",
        "как сказать hello по-русски",
        "my name in Arabic is محمد",
        "кто такой John Smith",
        "установить Windows на новый ноутбук",
        "ما معنى كلمة keyboard بالعربي",
        "تحميل برنامج Photoshop مجانا",
        "איך אומרים thank you בעברית",
        "להוריד את Chrome למחשב",
        "τι σημαίνει η λέξη download",
        "πώς να κάνω install το Python",
        "як встановити Linux на ноутбук",
        "купити iPhone у Києві",
        "she said شكرا and left",
        "the Greek word λόγος means word",
        "שלום and welcome to the show",
        "скинь мне link на видео",
        "اشتريت laptop جديد امس",
        "wifi не работает",
        "git push не работает",
        "мій email user@example.com",
        "το wifi δεν δουλεύει",
        "ה wifi לא עובד",
        "OK спасибо",
        "ok شكرا",
        "ок thanks",
        "привет John",
        "hello Мария",
        "URL сайта example.com",
        "Python это язык программирования",
    ],
}

LANGS = ("en", "ar", "he", "ru", "uk", "el")
OTHER = tuple(code for code in LANGS if code != "en")


def phrases(lang: str) -> list[str]:
    return [line.strip() for line in PHRASES[lang].strip().splitlines() if line.strip()]


def bucket(text: str) -> str:
    n = len(text.split())
    return "1 word" if n == 1 else "2-3 words" if n <= 3 else "4+ words"


def mistyped_items() -> list[dict]:
    """Phrases remapped to the wrong layout.  Each item: text (what was typed),
    expected (what was meant), lang (intended), typed (layout that was active)."""
    from wrongkeys import conversions

    items = []
    for lang in LANGS:
        layouts = OTHER if lang == "en" else ("en",)
        for phrase in phrases(lang):
            for typed in layouts:
                # Arabic lam-alef can be typed with one key (B) or two (G, H).
                # Both ways of typing are included: the first variant uses the
                # single key everywhere, the last one never uses it.
                variants = conversions(phrase, lang, typed, limit=64)
                for wrong in dict.fromkeys((variants[0], variants[-1])):
                    if wrong == phrase:
                        continue
                    items.append({"text": wrong, "expected": phrase, "lang": lang, "typed": typed,
                                  "bucket": bucket(phrase)})
    return items


def correct_items() -> list[dict]:
    """Text that is right as written.  Each item: text, category, bucket."""
    items = []
    for lang in LANGS:
        for phrase in phrases(lang):
            items.append({"text": phrase, "category": "correct " + lang, "bucket": bucket(phrase)})
    for category, texts in LEAVE_ALONE.items():
        for text in texts:
            items.append({"text": text, "category": category, "bucket": bucket(text)})
    return items
