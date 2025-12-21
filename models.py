# models.py
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reviews = db.relationship("Review", back_populates="user")

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Film(db.Model):
    __tablename__ = "films"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    genre = db.Column(db.String(80), nullable=False)
    film_type = db.Column(db.String(20), nullable=False)  # "Movie" or "Series"
    release_year = db.Column(db.Integer)
    description = db.Column(db.Text)
    # THIS is where poster is stored (just a text path or URL)
    poster_url = db.Column(db.String(300))
    avg_rating = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    director = db.Column(db.String(150))
    writer = db.Column(db.String(200))
    cast = db.Column(db.Text)

    

    reviews = db.relationship("Review", back_populates="film")

    @staticmethod
    def get_featured(limit=100):
        return Film.query.order_by(Film.created_at.desc()).limit(limit).all()

    @staticmethod
    def search(query=None, genre=None, film_type=None):
        q = Film.query
        if query:
            q = q.filter(Film.title.ilike(f"%{query}%"))
        if genre:
            q = q.filter(Film.genre == genre)
        if film_type:
            q = q.filter(Film.film_type == film_type)
        return q.order_by(Film.title.asc()).all()

    @staticmethod
    def top_rated(limit=10):
        return Film.query.order_by(Film.avg_rating.desc()).limit(limit).all()


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    film_id = db.Column(db.Integer, db.ForeignKey("films.id"), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1–5
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="reviews")
    film = db.relationship("Film", back_populates="reviews")

    @staticmethod
    def recalc_avg_rating(film_id: int):
        from sqlalchemy import func

        sub = db.session.query(func.avg(Review.rating)).filter(
            Review.film_id == film_id
        ).scalar() or 0.0

        film = Film.query.get(film_id)
        if film:
            film.avg_rating = round(float(sub), 2)
            db.session.commit()
def init_db(app):
    with app.app_context():
        db.create_all()

        # Seed an admin user (for basic content management in Phase 5)
        if User.query.filter_by(email="admin@filmverse.com").first() is None:
            admin = User(username="admin", email="admin@filmverse.com", is_admin=True)
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()

        if Film.query.count() == 0:
            sample_films = [
                Film(
                    title="الفيل الأزرق (The Blue Elephant)",
                    genre="Mystery",
                    film_type="Movie",
                    release_year=2014,
                    description=(
                        "بعد عودة الطبيب النفسي يحيى للعمل في العباسية، يُكلَّف بفحص صديق قديم متهم بقتل زوجته، "
                        "لتبدأ رحلة هلوسة وسحر وظلام تؤثر على حياته وعائلته."
                    ),
                    director="Marwan Hamed",
                    writer="Ahmed Mourad (novel & screenplay)",
                    cast="Karim Abdel Aziz, Khaled El Sawy, Nelly Karim, Sherine Reda, Mohamed Mamdouh",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/e/ec/The_Blue_Elephant_Poster.jpg",
                    avg_rating=4.8,
                ),
                Film(
                    title="الفيل الأزرق 2 (The Blue Elephant 2)",
                    genre="Mystery",
                    film_type="Movie",
                    release_year=2019,
                    description=(
                        "بعد خمس سنوات من أحداث الجزء الأول، يجد يحيى نفسه في مواجهة جديدة مع قوى غامضة "
                        "تتسلل إلى حياته وتهدد أسرته بشكل مباشر."
                    ),
                    director="Marwan Hamed",
                    writer="Ahmed Mourad",
                    cast="Karim Abdel Aziz, Nelly Karim, Hend Sabry, Eyad Nassar",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/6/66/%D9%85%D9%84%D8%B5%D9%82_%D9%81%D9%8A%D9%84%D9%85_%D8%A7%D9%84%D9%81%D9%8A%D9%84_%D8%A7%D9%84%D8%A3%D8%B2%D8%B1%D9%82_2_%282019%29.jpg",
                    avg_rating=4.7,
                ),
                Film(
                    title="هيبتا: المحاضرة الأخيرة (Hepta: The Last Lecture)",
                    genre="Romance",
                    film_type="Movie",
                    release_year=2016,
                    description=(
                        "الدكتور شكري مختار يلقي محاضرته الأخيرة عن الحب عبر أربع حكايات مختلفة "
                        "تجسد المراحل السبع للعلاقات العاطفية."
                    ),
                    director="Hadi El Bagoury",
                    writer="Wael Hamdy (based on novel by Mohamed Sadek)",
                    cast="Maged El Kedwany, Amr Youssef, Nelly Karim, Yasmine Raeis, Ahmed Dawood",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/8/85/%D9%87%D9%8A%D8%A8%D8%AA%D8%A7.jpg",
                    avg_rating=4.6,
                ),
                Film(
                    title="أسـمـاء (Asmaa)",
                    genre="Drama",
                    film_type="Movie",
                    release_year=2011,
                    description=(
                        "امرأة مصرية مصابة بفيروس الإيدز تحاول العيش بكرامة وسط مجتمع يرفض مرضها "
                        "ويحكم عليها بالوصم والعزلة."
                    ),
                    director="Amr Salama",
                    writer="Amr Salama",
                    cast="Hend Sabry, Maged El Kedwany, Hani Adel",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/e/e5/Assma.jpg",
                    avg_rating=4.5,
                ),
                Film(
                    title="تراب الماس (Diamond Dust)",
                    genre="Thriller",
                    film_type="Movie",
                    release_year=2018,
                    description=(
                        "صيدلي يعيش حياة روتينية يكتشف بعد موت والده أسرارًا مظلمة تقوده إلى شبكة من الفساد "
                        "والجريمة والانتقام."
                    ),
                    director="Marwan Hamed",
                    writer="Ahmed Mourad",
                    cast="Asser Yassin, Menna Shalaby, Maged El Kedwany, Sherine Reda, Eyad Nassar",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/1/1c/%D9%85%D9%84%D8%B5%D9%82_%D9%81%D9%8A%D9%84%D9%85_%D8%AA%D8%B1%D8%A7%D8%A8_%D8%A7%D9%84%D9%85%D8%A7%D8%B3.jpeg",
                    avg_rating=4.4,
                ),
                Film(
                    title="الأصليين (The Originals)",
                    genre="Mystery",
                    film_type="Movie",
                    release_year=2017,
                    description=(
                        "موظف بسيط يُفصل من عمله فيكتشف وجود تنظيم سري يراقب المصريين منذ عقود، "
                        "ويتم تجنيده للكشف عن أسرار جديدة."
                    ),
                    director="Marwan Hamed",
                    writer="Ahmed Mourad",
                    cast="Khaled El Sawy, Menna Shalaby, Maged El Kedwany, Kinda Alloush",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/8/85/%D9%85%D9%84%D8%B5%D9%82_%D9%81%D9%8A%D9%84%D9%85_%D8%A7%D9%84%D8%A3%D8%B5%D9%84%D9%8A%D9%8A%D9%86.jpeg",
                    avg_rating=4.3,
                ),
                Film(
                    title="ولاد رزق (Sons of Rizk)",
                    genre="Action",
                    film_type="Movie",
                    release_year=2015,
                    description=(
                        "أربعة إخوة من عالم الحرامية يحاولون تنفيذ عملية كبيرة لتأمين مستقبلهم، "
                        "لكن الخيانة والمخاطر تقلب كل شيء."
                    ),
                    director="Tarek El Eryan",
                    writer="Salah El Geheny",
                    cast="Ahmed Ezz, Amr Youssef, Ahmed Dawood, Karim Kassem, Mohamed Mamdouh",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/4/45/Welad_rizk.jpg",
                    avg_rating=4.4,
                ),
                Film(
                    title="ولاد رزق 2 (Sons of Rizk 2)",
                    genre="Action",
                    film_type="Movie",
                    release_year=2019,
                    description=(
                        "إخوة رزق يعودون في مغامرة جديدة أكثر خطورة، مع خصوم جدد وصراعات مع مافيات إقليمية "
                        "تضعهم في اختبار صعب."
                    ),
                    director="Tarek El Eryan",
                    writer="Salah El Geheny",
                    cast="Ahmed Ezz, Amr Youssef, Ahmed Dawood, Karim Kassem, Khaled El Sawy",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/2/22/%D9%85%D9%84%D8%B5%D9%82_%D9%81%D9%8A%D9%84%D9%85_%D9%88%D9%84%D8%A7%D8%AF_%D8%B1%D8%B2%D9%82_2_%282019%29.jpg",
                    avg_rating=4.3,
                ),
                Film(
                    title="الخلية (The Cell)",
                    genre="Action",
                    film_type="Movie",
                    release_year=2017,
                    description=(
                        "ضابط في العمليات الخاصة يطارد خلية إرهابية خطيرة، في سباق مع الزمن لمنع عمليات تفجير "
                        "تستهدف المدنيين."
                    ),
                    director="Tarek El Eryan",
                    writer="Salah El Geheny",
                    cast="Ahmed Ezz, Mohamed Mamdouh, Samer El Masry, Reem Moustafa",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/b/b7/%D9%85%D9%84%D8%B5%D9%82_%D9%81%D9%8A%D9%84%D9%85_%D8%A7%D9%84%D8%AE%D9%84%D9%8A%D8%A9_2017.jpg",
                    avg_rating=4.2,
                ),
                Film(
                    title="كازابلانكا (Casablanca)",
                    genre="Action",
                    film_type="Movie",
                    release_year=2019,
                    description=(
                        "مجموعة من المهربين المصريين تتشابك طرقهم في عملية سرقة شحنة ألماس من سفينة "
                        "ترسو في الدار البيضاء."
                    ),
                    director="Peter Mimi",
                    writer="Hisham Helal, Peter Mimi",
                    cast="Amir Karara, Ghada Adel, Eyad Nassar, Amr Abdelgelil",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/0/05/%D9%85%D9%84%D8%B5%D9%82_%D9%81%D9%8A%D9%84%D9%85_%D9%83%D8%A7%D8%B2%D8%A7%D8%A8%D9%84%D8%A7%D9%86%D9%83%D8%A7_%282019%29.jpg",
                    avg_rating=4.1,
                ),
                Film(
                    title="الممر (The Passage)",
                    genre="War",
                    film_type="Movie",
                    release_year=2019,
                    description=(
                        "قصة مستوحاة من أحداث حقيقية عن قوات الصاعقة المصرية بعد نكسة 1967 "
                        "واستعدادهم لحرب الاستنزاف."
                    ),
                    director="Sherif Arafa",
                    writer="Sherif Arafa, Amr Abdel Hameed",
                    cast="Ahmed Ezz, Ahmed Rizk, Eyad Nassar, Asma Sherif Moneer, Hend Sabry",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/f/fb/%D8%A8%D9%88%D8%B3%D8%AA%D8%B1_%D9%81%D9%8A%D9%84%D9%85_%D8%A7%D9%84%D9%85%D9%85%D8%B1.jpg",
                    avg_rating=4.3,
                ),
                Film(
                    title="الجزيرة (El Gezira)",
                    genre="Action",
                    film_type="Movie",
                    release_year=2007,
                    description=(
                        "منصور الحفني يسيطر على جزيرة كاملة في الصعيد بتجارة المخدرات والسلاح، "
                        "ليدخل في صراع مباشر مع الدولة."
                    ),
                    director="Sherif Arafa",
                    writer="Mohamed Diab",
                    cast="Ahmed El Sakka, Mahmoud Yassin, Hend Sabry, Khaled El Sawy",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/d/d2/Al_Gezira_1_Poster.jpg",
                    avg_rating=4.4,
                ),
                Film(
                    title="الجزيرة 2 (El Gezira 2)",
                    genre="Action",
                    film_type="Movie",
                    release_year=2014,
                    description=(
                        "عودة منصور الحفني بعد أحداث الجزء الأول في أجواء ما بعد الثورة، "
                        "وسط تحالفات جديدة وصراعات دموية."
                    ),
                    director="Sherif Arafa",
                    writer="Mohamed Diab, Khaled Diab",
                    cast="Ahmed El Sakka, Hend Sabry, Khaled El Sawy",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/8/84/Aljazera.jpg",
                    avg_rating=4.1,
                ),
                Film(
                    title="شيخ جاكسون (Sheikh Jackson)",
                    genre="Drama",
                    film_type="Movie",
                    release_year=2017,
                    description=(
                        "داعية سلفي تهزه وفاة مايكل جاكسون فتعود إليه ذكريات مراهقته وهوسه بالرقص "
                        "وهويته الممزقة بين الماضي والحاضر."
                    ),
                    director="Amr Salama",
                    writer="Amr Salama",
                    cast="Ahmed El Fishawy, Ahmed Malek, Maged El Kedwany, Dorra",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/1/1e/%D9%85%D9%84%D8%B5%D9%82_%D9%81%D9%8A%D9%84%D9%85_%D8%B4%D9%8A%D8%AE_%D8%AC%D8%A7%D9%83%D8%B3%D9%88%D9%86.jpg",
                    avg_rating=4.0,
                ),
                # TV Series
                Film(
                    title="جراند أوتيل (Grand Hotel)",
                    genre="Drama",
                    film_type="Series",
                    release_year=2016,
                    description=(
                        "في الخمسينيات، يصل علي إلى فندق فاخر في أسوان بحثًا عن أخته المختفية "
                        "ليكتشف شبكة من الأسرار والعلاقات داخل الفندق."
                    ),
                    director="Mohamed Shaker Khodeir",
                    writer="Tamer Habib",
                    cast="Amr Youssef, Amina Khalil, Dina El Sherbiny, Ahmed Dawood, Sawsan Badr",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/3/3e/%D9%85%D9%84%D8%B5%D9%82_%D9%85%D8%B3%D9%84%D8%B3%D9%84_%D8%AC%D8%B1%D8%A7%D9%86%D8%AF_%D8%A3%D9%88%D8%AA%D9%8A%D9%84_%282016%29.jpg",
                    avg_rating=4.7,
                ),
                Film(
                    title="هذا المساء (Haza El Masaa)",
                    genre="Drama",
                    film_type="Series",
                    release_year=2017,
                    description=(
                        "دراما معاصرة عن العلاقات المعقدة بين مجموعة من الأزواج والأصدقاء "
                        "في عالم ملوّث بالأسرار والتكنولوجيا والسوشيال ميديا."
                    ),
                    director="Tamer Mohsen",
                    writer="Mohamed Farid",
                    cast="Eyad Nassar, Arwa Gouda, Ahmed Dawood, Hanan Motawie",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/f/fd/Haza_Al_Masaa.jpg",
                    avg_rating=4.6,
                ),
                Film(
                    title="كلبش (Kalabsh)",
                    genre="Action",
                    film_type="Series",
                    release_year=2017,
                    description=(
                        "ضابط شرطة صارم يُلفَّق له اتهام بجريمة قتل، فيقرر الهرب لإثبات براءته "
                        "وكشف من تورطوا في تدمير حياته."
                    ),
                    director="Peter Mimi",
                    writer="Baher Dweidar",
                    cast="Amir Karara, Hala Fakher, Reham Abdel Ghafour, Mohamed Lotfy",
                    poster_url="https://upload.wikimedia.org/wikipedia/ar/b/b5/%D9%85%D9%84%D8%B5%D9%82_%D9%85%D8%B3%D9%84%D8%B3%D9%84_%D9%83%D9%84%D8%A8%D8%B4.png",
                    avg_rating=4.2,
                ),
                Film(
                    title="أبو العروسة (Abou El Arousa)",
                    genre="Family",
                    film_type="Series",
                    release_year=2017,
                    description=(
                        "مسلسل عائلي يرصد حياة أسرة مصرية متوسطة قبل زواج الابنة الكبرى "
                        "وصدام الأجيال بين الآباء والأبناء."
                    ),
                    director="Kodous Mohamed",
                    writer="Hany Kamal",
                    cast="Sayed Ragab, Sawsan Badr, Nermin El-Fiqy, Medhat Saleh",
                    poster_url="https://encrypted-tbn2.gstatic.com/images?q=tbn:ANd9GcRa6HgMEwK9ExI2JJTirPmp0beayjJX99ZKobGsuuQct7hzU2LN",
                    avg_rating=4.3,
                ),
                Film(
                    title="لا تطفئ الشمس (La Totfe' El Shams)",
                    genre="Drama",
                    film_type="Series",
                    release_year=2017,
                    description=(
                        "إعادة تقديم لرواية إحسان عبد القدوس عن أسرة مصرية تعيش صراعات الحب والعمل "
                        "والاختيارات الصعبة لكل فرد فيها."
                    ),
                    director="Mohamed Shaker Khodeir",
                    writer="Tamer Habib",
                    cast="Amina Khalil, Mohamed Mamdouh, Ahmed Malek, Riham Abdel Ghafour, Jamila Awad",
                    poster_url="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTYPgU52Xf2ESlKkwWpPNWBPKtRMthb0fCji18hiMqWh9P4lqHE",
                    avg_rating=4.4,
                ),
            ]

            db.session.add_all(sample_films)
            db.session.commit()
