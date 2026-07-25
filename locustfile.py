# from locust import HttpUser, task, between


# class JsonPlaceholderUser(HttpUser):

#     host = "https://jsonplaceholder.typicode.com"

#     wait_time = between(1, 3)

#     @task(5)
#     def get_posts(self):
#         self.client.get("/posts")

#     @task(3)
#     def get_comments(self):
#         self.client.get("/comments")

#     @task(2)
#     def get_users(self):
#         self.client.get("/users")



# from locust import HttpUser, task, between


# class JsonPlaceholderUser(HttpUser):

#     host = "https://jsonplaceholder.typicode.com"

#     wait_time = between(1, 3)

#     @task(5)
#     def get_posts(self):
#         self.client.get("/posts")

#     @task(3)
#     def get_comments(self):
#         self.client.get("/comments")

#     @task(2)
#     def create_post(self):

#         payload = {
#             "title": "Locust Performance Test",
#             "body": "Testing POST request",
#             "userId": 1
#         }

#         with self.client.post(
#             "/posts",
#             json=payload,
#             catch_response=True
#         ) as response:

#             if response.status_code == 201:
#                 response.success()
#             else:
#                 response.failure(
#                     f"Expected 201 but got {response.status_code}"
#                 )






# from locust import HttpUser, task, between


# class JsonPlaceholderUser(HttpUser):

#     host = "https://jsonplaceholder.typicode.com"

#     wait_time = between(1, 3)

#     def on_start(self):
#         print("User started")

#     def on_stop(self):
#         print("User stopped")

#     @task(5)
#     def get_posts(self):
#         self.client.get("/posts")

#     @task(3)
#     def get_comments(self):
#         self.client.get("/comments")

#     @task(2)
#     def create_post(self):

#         payload = {
#             "title": "Locust Performance Test",
#             "body": "Testing POST request",
#             "userId": 1
#         }

#         with self.client.post(
#             "/posts",
#             json=payload,
#             catch_response=True
#         ) as response:

#             if response.status_code == 201:
#                 response.success()
#             else:
#                 response.failure(
#                     f"Expected 201 but got {response.status_code}"
#                 )



# from locust import HttpUser, task, between


# class DummyUser(HttpUser):

#     host = "https://dummyjson.com"

#     wait_time = between(1, 3)

#     def on_start(self):

#         payload = {
#             "username": "emilys",
#             "password": "emilyspass"
#         }

#         response = self.client.post(
#             "/auth/login",
#             json=payload
#         )

#         print(response.json())

#         self.token = response.json()["accessToken"]

#     @task
#     def get_me(self):

#         headers = {
#             "Authorization": f"Bearer {self.token}"
#         }

#         self.client.get(
#             "/auth/me",
#             headers=headers
#         )










from locust import HttpUser, SequentialTaskSet, task, between
from locust.exception import StopUser
from itertools import cycle
import csv

# Load test users from CSV
test_users = []

with open("users.csv", newline="") as csvfile:
    reader = csv.DictReader(csvfile)

    for row in reader:
        test_users.append(row)

# Create an infinite iterator that cycles through the users
user_iterator = cycle(test_users)


class ShoppingJourney(SequentialTaskSet):

    @task
    def browse_products(self):
        self.client.get("/products")

    @task
    def view_product(self):
        self.client.get("/products/1")

    @task
    def search_product(self):
        self.client.get("/products/search?q=phone")

    @task
    def add_to_cart(self):

        payload = {
            "userId": self.user.user_id,
            "products": [
                {
                    "id": 1,
                    "quantity": 2
                }
            ]
        }

        self.client.post(
            "/carts/add",
            json=payload
        )

    @task
    def view_cart(self):

        self.client.get(f"/carts/{self.user.user_id}")


class DummyUser(HttpUser):

    host = "https://dummyjson.com"

    wait_time = between(1, 3)

    tasks = [ShoppingJourney]

    def on_start(self):

        # Get the next user from the CSV (loops forever)
        user = next(user_iterator)

        # Login payload
        payload = {
            "username": user["username"],
            "password": user["password"]
        }

        print(f"Logging in as: {user['username']}")

        response = self.client.post(
            "/auth/login",
            json=payload
        )

        if response.status_code == 200:

            data = response.json()

            if "accessToken" in data:

                self.token = data["accessToken"]
                self.user_id = data["id"]

                print(f"{user['username']} Login Successful")
                print(f"User ID: {self.user_id}")

            else:

                print("Token not found!")

                raise StopUser()

        else:

            print(f"{user['username']} Login Failed")

            raise StopUser()