import pytest
import requests
from utils.data_generator import DataGenerator


class TestMoviesPositive:
    """Позитивные тесты для Movies API"""

    def test_get_all_movies(self, api_manager):
        """Тест: получения списка всех фильмов"""
        response = api_manager.movies_api.get_all_movies()
        assert response.status_code == 200
        data = response.json()

        assert "movies" in data
        assert "count" in data
        assert "page" in data
        assert "pageSize" in data
        assert isinstance(data["movies"], list)
        assert data['count'] >= 0
        assert data['page'] >= 1
        assert data['pageSize'] > 0

        print(f"Получено {len(data['movies'])} фильмов, всего: {data['count']}")

    def test_get_movies_with_filters(self, api_manager):
        """Тест: получения фильмов с фильтрами"""
        filters = [
            {"location": "MSK"},
            {"location": "SPB"},
            {"published": True},
            {"published": False},
            {"genreId": 1},
            {"page": 2, "pageSize": 5},
            {"minPrice": 100, "maxPrice": 500}
        ]

        for filter_params in filters:
            response = api_manager.movies_api.get_all_movies(params=filter_params)
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data["movies"], list)

            if "location" in filter_params:
                # Можно проверить что все фильмы имеют правильную локацию
                locations = set(movie["location"] for movie in data["movies"])
                print(f"   Локации в ответе: {locations}")
            if "published" in filter_params:
                published_status = set(movie["published"] for movie in data["movies"])
                print(f"   Статусы published: {published_status}")

            if "genreId" in filter_params:
                genre_ids = set(movie["genreId"] for movie in data["movies"])
                print(f"   Genre IDs в ответе: {genre_ids}")

    def test_get_movie_by_id(self, api_manager):
        """Тест: получения фильма по ID"""
        movies_response = api_manager.movies_api.get_all_movies()
        movies_data = movies_response.json()

        if movies_data["movies"]:
            movie_id = movies_data["movies"][0]["id"]
            response = api_manager.movies_api.get_movie_by_id(movie_id)
            assert response.status_code == 200

            movie = response.json()
            assert movie["id"] == movie_id
            assert "name" in movie
            assert "price" in movie
            assert "description" in movie
            assert "location" in movie
            assert movie["location"] in ["MSK", "SPB"]

            print(f"Получен фильм по ID: {movie_id}")

    def test_create_movie(self, api_manager):
        """Тест: создания фильма"""
        # Генерируем новые данные специально для этого теста
        movie_data = DataGenerator.generate_movie_data()

        response = api_manager.movies_api.create_movie(movie_data)
        assert response.status_code == 201, f"Create failed: {response.text}"

        created_movie = response.json()

        assert created_movie["name"] == movie_data["name"]
        assert created_movie["price"] == movie_data["price"]
        assert created_movie["location"] == movie_data["location"]
        assert created_movie["published"] == movie_data["published"]
        assert created_movie["genreId"] == movie_data["genreId"]
        assert "id" in created_movie
        assert "createdAt" in created_movie

        print(f"Фильм создан с ID: {created_movie['id']}")

        # Очистка
        delete_response = api_manager.movies_api.delete_movie(created_movie["id"])
        assert delete_response.status_code == 200

    def test_update_movie(self, api_manager, created_movie):
        """Тест: обновления фильма"""
        if created_movie:
            movie_id = created_movie["id"]
            update_data = DataGenerator.generate_movie_update_data()

            response = api_manager.movies_api.update_movie(movie_id, update_data)
            assert response.status_code == 200
            updated_movie = response.json()

            assert updated_movie["name"] == update_data["name"]
            assert updated_movie["price"] == update_data["price"]
            print(f"Фильм {movie_id} успешно обновлен")

    def test_delete_movie(self, api_manager, movie_data):
        """Тест: удаления фильма"""
        create_response = api_manager.movies_api.create_movie(movie_data)
        assert create_response.status_code == 201

        movie_id = create_response.json()["id"]

        delete_response = api_manager.movies_api.delete_movie(movie_id)
        assert delete_response.status_code == 200

        get_response = api_manager.movies_api.get_movie_by_id(movie_id, expected_status=404)
        assert get_response.status_code == 404
        print(f"Фильм {movie_id} успешно удален")
