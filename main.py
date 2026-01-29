# Задание № 1


import os
from datetime import datetime
from wsgiref.headers import Headers


def logger(old_function):
    def new_function(*args, **kwargs):
        call_time = datetime.now().strftime('%d-%m-%Y время %H:%M:%S')
        old_func_name = old_function.__name__
        res = old_function(*args, **kwargs)
        with open('main.log', 'a', encoding='utf-8') as file:
            file.write(f'Время вызова функции - {call_time}, '
                       f'имя функции - {old_func_name}, '
                       f'аргументы функции - {args, kwargs}, '
                       f'значение функции - {res}')
        return res

    return new_function


def test_1():
    path = 'main.log'
    if os.path.exists(path):
        os.remove(path)

    @logger
    def hello_world():
        return 'Hello World'

    @logger
    def summator(a, b=0):
        return a + b

    @logger
    def div(a, b):
        return a / b

    assert 'Hello World' == hello_world(), "Функция возвращает 'Hello World'"
    result = summator(2, 2)
    assert isinstance(result, int), 'Должно вернуться целое число'
    assert result == 4, '2 + 2 = 4'
    result = div(6, 2)
    assert result == 3, '6 / 2 = 3'

    assert os.path.exists(path), 'файл main.log должен существовать'

    summator(4.3, b=2.2)
    summator(a=0, b=0)

    with open(path) as log_file:
        log_file_content = log_file.read()

    assert 'summator' in log_file_content, 'должно записаться имя функции'
    for item in (4.3, 2.2, 6.5):
        assert str(item) in log_file_content, f'{item} должен быть записан в файл'


if __name__ == '__main__':
    test_1()


# Задание № 2


import os


def logger(path):
    def __logger(old_function):
        def new_function(*args, **kwargs):
            call_time = datetime.now().strftime('%d-%m-%Y время %H:%M:%S')
            old_func_name = old_function.__name__
            res = old_function(*args, **kwargs)
            with open(path, 'a', encoding='utf-8') as file:
                file.write(f'Время вызова функции - {call_time}, '
                           f'имя функции - {old_func_name}, '
                           f'аргументы функции - {args, kwargs}, '
                           f'значение функции - {res}')
            return res

        return new_function

    return __logger


def test_2():
    paths = ('log_1.log', 'log_2.log', 'log_3.log')

    for path in paths:
        if os.path.exists(path):
            os.remove(path)

        @logger(path)
        def hello_world():
            return 'Hello World'

        @logger(path)
        def summator(a, b=0):
            return a + b

        @logger(path)
        def div(a, b):
            return a / b

        assert 'Hello World' == hello_world(), "Функция возвращает 'Hello World'"
        result = summator(2, 2)
        assert isinstance(result, int), 'Должно вернуться целое число'
        assert result == 4, '2 + 2 = 4'
        result = div(6, 2)
        assert result == 3, '6 / 2 = 3'
        summator(4.3, b=2.2)

    for path in paths:

        assert os.path.exists(path), f'файл {path} должен существовать'

        with open(path) as log_file:
            log_file_content = log_file.read()

        assert 'summator' in log_file_content, 'должно записаться имя функции'

        for item in (4.3, 2.2, 6.5):
            assert str(item) in log_file_content, f'{item} должен быть записан в файл'


if __name__ == '__main__':
    test_2()


# Задание № 3



import requests
import bs4



@logger
def _get_response(some_url):
    fake_headers = Headers(os='win').generate()
    response = requests.get(some_url, headers=fake_headers)
    return response


def make_soup(some_url):
    res = _get_response(some_url).text
    return bs4.BeautifulSoup(res, features='html.parser')


def get_article_date(article):
    return article.find('time').attrs.get('title')


def get_article_header(article):
    header_class = 'tm-article-snippet__title tm-article-snippet__title_h1'
    return article.find(class_=header_class).find('span').text


def get_actual_link(article):
    url = 'https://habr.com/ru'
    full_text_link = article.find('h2').find('a').attrs.get('href')
    return f'{url}{full_text_link[3:]}'  # delete a part '/ru' from href


def check_article_body(full_article_soup):
    res_set = set()
    body_class_1 = 'article-formatted-body article-formatted-body article-formatted-body_version-2'
    article_soup = full_article_soup.find(class_=body_class_1)
    if article_soup is None:
        body_class_2 = 'article-formatted-body article-formatted-body article-formatted-body_version-1'
        article_soup = full_article_soup.find(class_=body_class_2)

    temp_list = article_soup.text.split()
    for word in temp_list:
        new_word = word.strip(',.«»!?#*').lower()
        res_set.add(new_word)

    return res_set


KEYWORDS = ['дизайн', 'фото', 'web', 'python', 'Wasteland', 'ViRush', 'нейросеть', 'робот']



def test_3():  # тест по старой ДЗ
    url = 'https://habr.com/ru'
    response = _get_response(some_url=url)
    soup = make_soup(some_url=url)

    articles = soup.findAll('article')
    for article in articles:
        full_article_url = get_actual_link(article=article)
        article_soup = make_soup(full_article_url)
        article_word_set = check_article_body(full_article_soup=article_soup)

        for word in KEYWORDS:  # проверка вхождения требуемых слов в тело полной статьи
            if word.lower() in article_word_set:
                article_date = get_article_date(article=article_soup)
                header = get_article_header(article=article_soup)
                print(f'Дата: {article_date}. Название статьи - {header}, '
                      f'ссылка - {full_article_url}')