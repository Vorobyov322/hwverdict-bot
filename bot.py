import logging
import sys
import time
from os import getenv

import requests
from dotenv import load_dotenv
from telebot import TeleBot, apihelper
from http import HTTPStatus

from exceptions import MissingTokenError

logger = logging.getLogger("logger")
logger.setLevel(logging.DEBUG)
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

load_dotenv()


PRACTICUM_TOKEN = getenv("PRACTICUM_TOKEN")
TELEGRAM_TOKEN = getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = getenv("TELEGRAM_CHAT_ID")


RETRY_PERIOD = 600
ENDPOINT = "https://practicum.yandex.ru/api/user_api/homework_statuses/"
HEADERS = {"Authorization": f"OAuth {PRACTICUM_TOKEN}"}


HOMEWORK_VERDICTS = {
    "approved": "Работа проверена: ревьюеру всё понравилось. Ура!",
    "reviewing": "Работа взята на проверку ревьюером.",
    "rejected": "Работа проверена: у ревьюера есть замечания.",
}


def check_tokens():
    """Проверяет доступность переменных окружения программы."""
    tokens = {
        "PRACTICUM_TOKEN": PRACTICUM_TOKEN,
        "TELEGRAM_TOKEN": TELEGRAM_TOKEN,
        "TELEGRAM_CHAT_ID": TELEGRAM_CHAT_ID,
    }
    miss_token = [token for token in tokens if tokens[token] is None]
    if miss_token:
        error_massage = (
            'Не доступна(ы) переменная(ые) окружения:'
            f'{', '.join(miss_token)}'
        )
        logger.critical(error_massage)
        raise MissingTokenError(error_massage)

    logger.debug("Все переменные окружения доступны")


def send_message(bot, message):
    """Отправляет сообщение в Telegram-чат."""
    logger.debug('Старт отправки сообщения')
    try:
        bot.send_message(TELEGRAM_CHAT_ID, message)
        logger.debug("Сообщение отправлено")
    except (apihelper.ApiException, requests.RequestException) as e:
        logger.error(f"Сообщение не отрпавлено {e}")


def get_api_answer(timestamp):
    """Делает запрос к единственному эндпоинту API-сервиса."""
    logger.debug(f'''Старт запроса к ресурсу: {ENDPOINT},
        параметры: from_date={timestamp}''')
    try:
        response = requests.get(
            ENDPOINT, headers=HEADERS, params={'from_date': timestamp}
        )
    except requests.exceptions.RequestException as e:
        raise ConnectionError(f'''Ошибка доступа к ресурсу: {ENDPOINT},
            параметры: from_date:{timestamp}: {e}''')

    if response.status_code != HTTPStatus.OK:
        raise ValueError(f'''Ошибка доступа к ресурсу {ENDPOINT}.
            Код:{response.status_code} | {response.reason}''')

    logger.debug(f'''Успешный запрос к ресурсу: {ENDPOINT}.
        Параметры: from_date={timestamp}''')
    return response.json()


def check_response(response):
    """Проверяет ответ API на соответствие документации."""
    logger.debug("Старт проверки ответа сервера")
    if not isinstance(response, dict):
        raise TypeError(f'''Объект: {type(response)} не является экземпляром
            класса {type(dict())}''')

    if 'homeworks' not in response:
        raise KeyError(f'Объект: {response} не содержит ключа "homeworks"')

    homeworks = response['homeworks']
    if not isinstance(homeworks, list):
        raise TypeError(f'''Объект: {type(homeworks)} не является экемпляром
            класса {type(list())}''')

    logger.debug("Проверка ответа сервера прошла успешно")
    return homeworks


def parse_status(homework):
    """
    Извлекает из информации о конкретной домашней работе статус этой работы.
    Возвращает подготовленную для отправки в Telegram строку, содержащую один
    из вердиктов словаря HOMEWORK_VERDICTS.
    """
    logger.debug('Старт проверки статуса работы')
    if 'homework_name' not in homework:
        raise KeyError(f'Отсутстует ключ: "homework_name" в {homework}')

    if 'status' not in homework:
        raise KeyError(f'Отсутстует ключ: "status" в {homework}')

    status = homework['status']
    if status not in HOMEWORK_VERDICTS:
        raise KeyError(f'Ключ:{status} отсутствует в {HOMEWORK_VERDICTS}')

    homework_name = homework['homework_name']
    verdict = HOMEWORK_VERDICTS[status]

    logger.debug('Проверка статуса работы прошла успешно')
    return f'Изменился статус проверки работы "{homework_name}".\n{verdict}'


def main():
    """Основная логика работы бота."""
    check_tokens()

    bot = TeleBot(token=TELEGRAM_TOKEN)
    timestamp = int(time.time())

    last_error_message = ''
    while True:
        try:
            response = get_api_answer(timestamp)
            homeworks = check_response(response)
            if homeworks:
                message = parse_status(homeworks[0])
                send_message(bot, message)
                last_error_message = ''
            else:
                logger.debug('В ответе нет новых статусов')
            timestamp = response.get('current_date', int(time.time()))
        except Exception as e:
            error_massage = f'Сбой в работе программы: {e}'
            logger.error(error_massage)
            if last_error_message != error_massage:
                send_message(bot, error_massage)
                last_error_message = error_massage
        finally:
            time.sleep(RETRY_PERIOD)


if __name__ == '__main__':
    main()
