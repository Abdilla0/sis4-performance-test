"""
locustfile.py - workload model for SIS 4.

Mix: 60% list, 30% detail, 10% search  (weights 6 : 3 : 1)
Think time: uniform 0.5-1.5 s (mean 1.0 s)
Source of the mix: ASSUMED - there are no analytics for this toy system.
Reasoning: browsing (list) is most common, opening an item is less common,
and searching is the least common action.

Interactive:  locust -f locustfile.py --host http://127.0.0.1:8000
Headless:     python run_tests.py
"""
import random

from locust import HttpUser, between, task


class ShopUser(HttpUser):
    wait_time = between(0.5, 1.5)

    @task(6)
    def list_items(self):
        self.client.get("/items", name="GET /items")

    @task(3)
    def view_item(self):
        item_id = random.randint(1, 1000)
        self.client.get(f"/items/{item_id}", name="GET /items/[id]")

    @task(1)
    def search(self):
        self.client.get("/search?q=phone", name="GET /search")
