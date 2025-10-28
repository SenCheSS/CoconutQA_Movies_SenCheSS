import pytest
import requests
import json
from constants import MOVIES_BASE_URL, AUTH_BASE_URL
from api.api_manager import ApiManager
from utils.data_generator import DataGenerator


def get_auth_token():
    """Получение JWT токена"""
    auth_url = f"{AUTH_BASE_URL}login"
    auth_data = {
        "email": "api1@gmail.com",
        "password": "asdqwe123Q"
    }

    try:
        response = requests.post(auth_url, json=auth_data, timeout=10)
        if response.status_code == 201:
            data = response.json()
            token = data.get('accessToken')
            print("Token obtained successfully")
            return token
        else:
            print(f"Auth failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Auth error: {e}")
        return None


@pytest.fixture(scope='session')
def auth_token():
    """Фикстура для получения auth token"""
    return get_auth_token()


@pytest.fixture(scope='session')
def session(auth_token):
    """Фикстура для создания HTTP-сессии с авторизацией"""
    http_session = requests.Session()
    http_session.base_url = MOVIES_BASE_URL
    http_session.headers.update({
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    })

    # Добавляем авторизацию если токен получен
    if auth_token:
        http_session.headers.update({"Authorization": f"Bearer {auth_token}"})
        print("✅ Authorization header added to session")
    else:
        print("⚠️ No authorization token - only public endpoints will work")

    yield http_session
    http_session.close()


@pytest.fixture(scope='session')
def api_manager(session):
    """Фикстура для создания экземпляра ApiManager."""
    return ApiManager(session)


@pytest.fixture
def movie_data():
    """Фикстура с данными для создания фильма"""
    return DataGenerator.generate_movie_data()


@pytest.fixture
def created_movie(api_manager, movie_data):
    """Фикстура для создания тестового фильма с последующим удалением"""
    movie_id = None
    try:
        response = api_manager.movies_api.create_movie(movie_data)
        if response.status_code == 201:
            movie_data = response.json()
            movie_id = movie_data["id"]
            yield movie_data
        else:
            yield None

    finally:
        # Удаляем фильм после теста
        if movie_id:
            try:
                api_manager.movies_api.delete_movie(movie_id)
            except:
                pass
