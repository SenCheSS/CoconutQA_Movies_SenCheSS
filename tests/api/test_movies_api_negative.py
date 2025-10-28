import pytest


class TestMoviesNegative:
    """Негативные тесты для Movies API"""

    def test_create_movie_invalid_genre(self, api_manager):
        """Тест создания фильма с невалидным genreId"""
        invalid_data = {
            "name": "Фильм с невалидным жанром",
            "imageUrl": "https://example.com/test.jpg",
            "price": 100,
            "description": "Тест",
            "location": "MSK",
            "published": True,
            "genreId": 999  # Невалидный genreId
        }

        response = api_manager.movies_api.create_movie(invalid_data, expected_status=400)
        assert response.status_code == 400
        error_data = response.json()
        assert "message" in error_data or "error" in error_data
        print(f"Корректно отклонен невалидный genreId: {error_data}")

    def test_create_movie_invalid_data(self, api_manager):
        """Тест создания фильма с невалидными данными"""
        invalid_data = {
            "name": "",
            "price": -100,
            "location": "INVALID",
            "genreId": 999
        }

        response = api_manager.movies_api.create_movie(invalid_data, expected_status=400)
        assert response.status_code == 400
        print("Корректно отклонены невалидные данные")

    def test_create_movie_duplicate_name(self, api_manager, created_movie):
        """Тест создания фильма с существующим названием"""
        if created_movie:
            duplicate_data = {
                "name": created_movie["name"],  # существующее название
                "imageUrl": "https://example.com/duplicate.jpg",
                "price": 100,
                "description": "Дубликат фильма",
                "location": "MSK",
                "published": True,
                "genreId": 1
            }

        response = api_manager.movies_api.create_movie(duplicate_data, expected_status=409)
        assert response.status_code == 409
        print("Корректно отклонен фильм с дублирующимся названием")

    def test_update_nonexistent_movie(self, api_manager):
        """Тест обновления несуществующего фильма"""
        update_data = {"name": "Updated Name", "price": 100}
        response = api_manager.movies_api.update_movie(9999, update_data, expected_status=404)
        assert response.status_code == 404

    def test_delete_nonexistent_movie(self, api_manager):
        """Тест удаления несуществующего фильма"""
        response = api_manager.movies_api.delete_movie(9999, expected_status=404)
        assert response.status_code == 404

    def test_get_nonexistent_movie(self, api_manager):
        """Тест получения несуществующего фильма"""
        response = api_manager.movies_api.get_movie_by_id(9999, expected_status=404)
        assert response.status_code == 404

