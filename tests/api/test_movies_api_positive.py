from utils.data_generator import DataGenerator


class TestMoviesPositive:
    """Позитивные тесты для Movies API"""

    def test_get_all_movies(self, api_manager):
        """Тест: получения списка всех фильмов"""
        response = api_manager.movies_api.get_all_movies()
        data = response.json()

        assert "movies" in data
        assert "count" in data
        assert "page" in data
        assert "pageSize" in data
        assert isinstance(data["movies"], list)
        assert data['count'] >= 0
        assert data['page'] >= 1
        assert data['pageSize'] > 0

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
            data = response.json()
            assert isinstance(data["movies"], list)

    def test_get_movie_by_id(self, api_manager):
        """Тест: получения фильма по ID"""
        movies_response = api_manager.movies_api.get_all_movies()
        movies_data = movies_response.json()

        if movies_data["movies"]:
            movie_id = movies_data["movies"][0]["id"]
            response = api_manager.movies_api.get_movie_by_id(movie_id)

            movie = response.json()
            assert movie["id"] == movie_id
            assert "name" in movie
            assert "price" in movie
            assert "description" in movie
            assert "location" in movie
            assert movie["location"] in ["MSK", "SPB"]

    def test_create_movie(self, api_manager):
        """Тест: создания фильма"""
        # Генерируем новые данные специально для этого теста
        movie_data = DataGenerator.generate_movie_data()

        response = api_manager.movies_api.create_movie(movie_data)
        created_movie = response.json()
        movie_id = created_movie['id']

        try:
            get_response = api_manager.movies_api.get_movie_by_id(movie_id)
            fetched_movie = get_response.json()

            assert fetched_movie['name'] == movie_data['name']
            assert fetched_movie['price'] == movie_data['price']
            assert fetched_movie['location'] == movie_data['location']

        finally:
            # Очистка
            api_manager.movies_api.delete_movie(movie_id)

    def test_update_movie(self, api_manager, created_movie):
        """Тест: обновления фильма"""
        if created_movie:
            movie_id = created_movie["id"]
            update_data = DataGenerator.generate_movie_update_data()

            api_manager.movies_api.update_movie(movie_id, update_data)

            get_response = api_manager.movies_api.get_movie_by_id(movie_id)
            updated_movie = get_response.json()

            assert updated_movie["name"] == update_data["name"]
            assert updated_movie["price"] == update_data["price"]

    def test_delete_movie(self, api_manager, created_movie):
        """Тест: удаления фильма"""
        if created_movie:
            movie_id = created_movie['id']

            api_manager.movies_api.delete_movie(movie_id)

            #Пробуем получить удаленный фильм
            get_response = api_manager.movies_api.get_movie_by_id(movie_id, expected_status=404)
            assert get_response.status_code == 404