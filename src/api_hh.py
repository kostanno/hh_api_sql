import requests


class HeadHunterAPI:
    """
    Класс для работы с API HeadHunter
    """

    def __init__(self):
        self.base_url = "https://api.hh.ru/"

    def get_employer(self, employer_id: int) -> dict:
        """
        Получает информацию о работодателе по его ID.
        """
        url = f"{self.base_url}employers/{employer_id}"
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Ошибка при запросе работодателя ")

    def get_vacancies(self, employer_id: int) -> list:
        """
        Получает список вакансий для заданного работодателя.
        """
        vacancies = []
        page = 0
        per_page = 50
        while True:
            url = f"{self.base_url}vacancies"
            params = {
                "employer_id": employer_id,
                "page": page,
                "per_page": per_page
            }
            response = requests.get(url, params=params)
            if response.status_code != 200:
                break
            data = response.json()
            vacancies.extend(data.get("items", []))
            if page >= data.get("pages", 1) - 1:
                break
            page += 1
        return vacancies


