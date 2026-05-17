-- NNgo: исправленная схема SQL Server.
-- Исправлена ошибка в конце оригинала: было END(SELECT 1 FROM categories) -> корректные END;

CREATE TABLE users
(
  id_user INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  surname_user TEXT NOT NULL,
  name_user TEXT NOT NULL,
  vk_user_id NVARCHAR(32) NULL
);

CREATE UNIQUE INDEX UX_users_vk_user_id ON users(vk_user_id) WHERE vk_user_id IS NOT NULL;

CREATE TABLE companies_types
(
  id_company_type INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  name_company_type TEXT NOT NULL
);

CREATE TABLE statuses_walk
(
  id_status_walk INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  name_status_walk TEXT NOT NULL
);

CREATE TABLE application_statuses
(
  id_application_status INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  name_application_status TEXT NOT NULL
);

CREATE TABLE categories
(
  id_category INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  name_category TEXT NOT NULL,
  description_category TEXT
);

CREATE TABLE spots
(
  id_spot INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  name_spot TEXT NOT NULL,
  description_spot TEXT NOT NULL,
  latitude FLOAT NULL,
  longitude FLOAT NULL
);

CREATE TABLE budgets_types
(
  id_budget_type INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  name_budget_type TEXT NOT NULL,
  description_budget_type TEXT
);

CREATE TABLE unknown_walk
(
  id_unknown_walk INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  user_involved_unknown_walk INT NOT NULL REFERENCES users(id_user),
  status_status_walk_unknown_walk INT NOT NULL REFERENCES statuses_walk(id_status_walk),
  walk_walk_unknown_walk INT NOT NULL,
  application_status_unknown_walk INT NOT NULL REFERENCES application_statuses(id_application_status)
);

CREATE TABLE walks
(
  id_walk INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  time_start_walk DATETIME2 NOT NULL,
  time_end_walk DATETIME2 NOT NULL,
  id_user_first_walk INT REFERENCES users(id_user),
  id_user_second_walk INT REFERENCES users(id_user),
  status_status_walk_walk INT REFERENCES statuses_walk(id_status_walk),
  company_type_companies_type_walk INT REFERENCES companies_types(id_company_type),
  walking_route_route_walk INT
);

CREATE TABLE routes
(
  id_route INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  name_route TEXT NOT NULL,
  description_route TEXT NOT NULL,
  budget_type_route INT REFERENCES budgets_types(id_budget_type),
  category_category_route INT REFERENCES categories(id_category),
  status_status_walk_walk INT REFERENCES statuses_walk(id_status_walk),
  status_walk_route INT REFERENCES walks(id_walk)
);

CREATE TABLE spots_in_the_routes
(
  id_spot_in_the_rout INT PRIMARY KEY IDENTITY(1,1) NOT NULL,
  spots_in_the_route_spot_in_the_route INT REFERENCES routes(id_route),
  index_spot_in_the_rout_spot INT REFERENCES spots(id_spot)
);

ALTER TABLE unknown_walk
ADD CONSTRAINT fk_unknown_walk_walk
FOREIGN KEY (walk_walk_unknown_walk)
REFERENCES walks(id_walk);

ALTER TABLE walks
ADD CONSTRAINT fk_walks_route
FOREIGN KEY (walking_route_route_walk)
REFERENCES routes(id_route);

IF NOT EXISTS (SELECT 1 FROM companies_types)
BEGIN
    INSERT INTO companies_types (name_company_type) VALUES
    (N'С семьей/ детьми'),
    (N'С друзьями'),
    (N'Со второй половинкой'),
    (N'С незнакомцем'),
    (N'Один');
END;

IF NOT EXISTS (SELECT 1 FROM statuses_walk)
BEGIN
    INSERT INTO statuses_walk (name_status_walk) VALUES
    (N'Запланирована'),
    (N'В процессе'),
    (N'Завершена'),
    (N'Отменена');
END;

IF NOT EXISTS (SELECT 1 FROM application_statuses)
BEGIN
    INSERT INTO application_statuses (name_application_status) VALUES
    (N'Одобрена'),
    (N'Отклонена'),
    (N'На рассмотрении');
END;

IF NOT EXISTS (SELECT 1 FROM categories)
BEGIN
    INSERT INTO categories (name_category, description_category) VALUES
    (N'Движение к природе', N'Парки, набережные, виды на Волгу и Оку'),
    (N'Культурный код', N'Музеи, театры, выставочные площадки'),
    (N'Нижегородская классика', N'Кремль, исторический центр, главные улицы'),
    (N'Стрит-арт и дворики', N'Неочевидные маршруты и городская среда'),
    (N'Духовное наследие', N'Храмы и места памяти'),
    (N'Гастрономический Нижний', N'Кафе, рынки, локальные вкусы'),
    (N'Ритмы Нижнего: события города', N'Площадки для прогулок с городскими событиями'),
    (N'Индустриальный Нижний', N'Постиндустриальные локации и архитектура');
END;

IF NOT EXISTS (SELECT 1 FROM budgets_types)
BEGIN
    INSERT INTO budgets_types (name_budget_type, description_budget_type) VALUES
    (N'до 1000 руб.', N'Прогулка с минимальными тратами'),
    (N'1000-4000 руб.', N'Комфортный бюджет на кофе и входные билеты'),
    (N'от 5000 руб.', N'Расширенный бюджет на гастрономию и активности');
END;

IF NOT EXISTS (SELECT 1 FROM spots WHERE name_spot = N'Нижегородский кремль')
BEGIN
    INSERT INTO spots (name_spot, description_spot, latitude, longitude) VALUES
    (N'Нижегородский кремль', N'Главная крепость города на высоком берегу Волги, музеи и панорамы.', 56.32817, 43.99983),
    (N'Чкаловская лестница', N'Монументальная лестница к Волге, символ Нижнего и вид на реку.', 56.32610, 44.00524),
    (N'Улица Большая Покровская', N'Пешеходная улица с кафе, театрами и городской атмосферой.', 56.32090, 44.00190),
    (N'Усадьба Рукавишниковых', N'Дворянская усадьба XIX века, музей и архитектурный ансамбль.', 56.32340, 44.00610),
    (N'Строгановская (Рождественская) церковь', N'Строгановское барокко на Рождественской улице.', 56.32800, 44.00850),
    (N'Канатная дорога через Волгу', N'Канатная дорога с видами на Волгу и город.', 56.33020, 43.99810),
    (N'Нижегородская ярмарка', N'Исторический комплекс ярмарки и выставочные пространства.', 56.34010, 43.95420),
    (N'Стрелка (место слияния Оки и Волги)', N'Смотровая площадка у слияния Оки и Волги.', 56.33620, 43.98150),
    (N'Собор Александра Невского', N'Купольный собор на Стрелке, один из символов города.', 56.31460, 44.05280),
    (N'Пакгаузы (концертные залы)', N'Культурный кластер на набережной, концерты и фестивали.', 56.33650, 43.97700),
    (N'Здание Госбанка', N'Архитектурный памятник конструктивизма на площади Минина.', 56.32650, 44.00550),
    (N'Верхне-Волжская набережная', N'Набережная с видами на Волгу, прогулочная зона.', 56.33400, 43.98900),
    (N'Площадь Минина и Пожарского', N'Главная площадь города у Кремля.', 56.32850, 44.00200),
    (N'Пешеходный мост через Почаинский овраг', N'Пешеходный мост и вид на исторический овраг.', 56.32500, 44.00400),
    (N'Церковь Ильи Пророка', N'Памятник древнерусского зодчества на Ильинской улице.', 56.32780, 44.00950);
END;
