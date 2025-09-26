import json
from flask import Blueprint, render_template, redirect
# from flask_table import Table, Col, LinkCol
from sqlalchemy import desc
from flask import session, request, flash
import hh_parser.parser_app.hhrequest as hr
from ..models import Request
from ..database import db_session

from datetime import datetime



parser_blueprint = Blueprint("flask_parser", __name__)


@parser_blueprint.route("/")
def root():
    """
       Функция обработки запроса к корневой странице
    :return Страница Index
    """
    return render_template("index.html")


@parser_blueprint.route("/index")
def index():
    """
       Функция обработки запроса к странице Index
    :return Страница Index
    """
    return render_template("index.html")


@parser_blueprint.route("/requests", methods=["GET","POST"])
def requests():
    """
        Функция обработки запроса к странице Запросы
    :return: Обработанную страницу Запросы
    """
    # Эта страница доступна только авторизованному пользователю
    if session.get("user_id"):
        # Обработка формы по запросу
        if request.method == "POST":
            # Достаем нужные данные из формы запроса
            region = request.form.get("Region", "").strip()
            text_request = request.form.get("Request", "").strip()
            
            # Валидация входных данных
            if not region or len(region) < 2 or len(region) > 100:
                flash("Пожалуйста, укажите корректное название региона")
                return render_template("requests.html")
            
            if not text_request or len(text_request) < 2 or len(text_request) > 150:
                flash("Пожалуйста, укажите корректный запрос (2-150 символов)")
                return render_template("requests.html")
            o_hhrequest = hr.HHRequest(None)
            try:
                # Проверяем правильность задания региона
                j_result = o_hhrequest.set_region(region)
            except ValueError as ex:
                flash("Регион указан не правильно")
                return render_template("requests.html")
            # Берем регион из проверки
            region = j_result["items"][0]["text"]
            # Вставляем запрос в БД для обработки
            request_db = Request(user_id=session["user_id"],
                                 region=region,
                                 text_request=text_request,
                                 status=0,
                                 created=datetime.now())
            db_session.add(request_db)
            db_session.commit()
            flash("Запрос отправлен на обработку."
                  " Его состояние можно отслеживать в истории.")
    else:
        # Если пользователь не авторизован то отправляем его в Login
        return redirect("login")
    return render_template("requests.html")


@parser_blueprint.route("/history")
def history():
    """
        Функция обработки запроса к странице История
    :return:
    """
    # Если пользователь не авторизовался, то возвращаем его к странице авторизации
    if session.get("user_id"):
        # Читаем из БД список запросов
        items = Item.get_elements(session["user_id"])
        # Возвращаем страницу с элементами вместо таблицы
        return render_template("history.html", items=items)
    else:
        return redirect("login")



class Item(object):
    """
        Класс описывающий элемент таблицы
    """
    def __init__(self, tab_id, req_id, region, text_request, status, vac_number, created):
        self.tab_id = tab_id
        self.request_id = req_id
        self.region = region
        self.text_request = text_request
        self.vacancies_numbers = vac_number
        self.status = status
        self.created = created

    @classmethod
    def get_elements(cls, user_id):
        """
            Метод для получения списка запросов из БД
        :param user_id: ID пользователя
        :return: список запросов
        """
        # Читаем из БД список запросов для текущего пользователя
        rows = db_session.query(Request).filter(Request.user_id == user_id).order_by(desc(Request.created)).all()
        id_n = 1
        items_for_table = []
        # Обрабатываем полученный список
        for row_request in rows:
            # Вместо None устанавливаем количество вакансий в 0
            vac_numbers = row_request.vacancy_number
            if not row_request.vacancy_number:
                vac_numbers = 0
            # Обрабатываем статус запроса
            if row_request.status == 0:
                status = 'Инициализирован'
            elif row_request.status == 1:
                status = "В обработке"
            elif row_request.status == 2:
                status = "Завершен"
            else:
                status = "Неопределен"
            # Добавляем элемент в таблицу
            items_for_table.append(Item(id_n, row_request.id, row_request.region,
                                        row_request.text_request, status, vac_numbers, row_request.created))
            id_n += 1
        return items_for_table

    @classmethod
    def get_element_by_id(cls, tab_id, user_id):
        """
            Получаем конкретный элемент из таблицы
        :param tab_id: номер требуемого элемента
        :param user_id: ID пользователя
        :return: элемент из таблицы
        """
        items = cls.get_elements(user_id)
        return [i for i in items if i.tab_id == tab_id][0]

# Пока отключаем flask-table из-за проблем совместимости
# class ItemTable(Table):
#     classes = ["table", "table-bordered"]
#     tab_id = Col("Номер запроса")
#     region = Col('Регион')
#     text_request = Col('Запрос')
#     vacancies_numbers = Col("Кол-во вакансий")
#     status = Col("Статус")
#     created = Col("Создан")
#     name = LinkCol('Смотреть', 'flask_parser.single_item', url_kwargs=dict(id='tab_id'))



@parser_blueprint.route("/item/<int:id>",methods=["GET", "POST"])
def single_item(id):
    # Эта страница доступна только для авторизованного пользователя
    if session["user_id"]:
        # Достаем из списка требуемый элемент
        element = Item.get_element_by_id(id, session["user_id"])
        # Достаем из БД имя файла с результатами обработки запроса
        try:
            row: Request = db_session.query(Request).filter(
                Request.id == element.request_id,
                Request.user_id == session["user_id"]  # Проверяем права доступа
            ).one()
        except Exception:
            flash("Запрос не найден или нет прав доступа")
            return redirect("/history")
            
        if row.file_name is not None:
            # Читаем результаты обработки запроса из файла
            try:
                import os
                if not os.path.exists(row.file_name):
                    flash("Файл с результатами не найден")
                    return render_template("request-view.html", description=[], keyskills=[], salaries=[])
                    
                with open(row.file_name, "r", encoding='utf-8') as f:
                    result: json = json.load(f)
            except (IOError, json.JSONDecodeError) as e:
                flash(f"Ошибка при чтении результатов: {e}")
                return render_template("request-view.html", description=[], keyskills=[], salaries=[])
            # Обрабатываем результаты запроса
            description_skills: dict = result['description']
            key_skills: dict = result['keyskills']
            salary_average: dict = result['salary']
            # Для навыков из описания
            sum_description: list = []
            for key, value in list(description_skills.items())[:10]:
                sum_description.append( key + " - " + str(value) + "%")
            # Для навыков из ключевых навыков
            sum_keyskills: list = []
            for key, value in list(key_skills.items())[:10]:
                sum_keyskills.append(key + " - " + str(value) + "%")
            sum_salaries: list = []
            # Для зарплат
            for key, value in salary_average.items():
                sum_salaries.append(key + "   от: " + '{:6.0f}'.format(value[0]) + "₽.  до: " + '{:6.0f}'.format(value[1]) + "₽.")

            # Возвращаем страницу с результатами запроса
            return render_template("request-view.html", description=sum_description,
                                   keyskills=sum_keyskills, salaries=sum_salaries)
        else:
            return render_template("request-view.html", description=[],
                                   keyskills=[], salaries=[])
    else:
        return redirect("/login")
