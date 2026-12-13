# v0.4.0
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *


class HelloGenLayer(gl.Contract):
    greeting: str

    def __init__(self, greeting: str):
        self.greeting = greeting

    @gl.public.view
    def get_greeting(self) -> str:
        return self.greeting

    @gl.public.write
    def set_greeting(self, greeting: str) -> None:
        self.greeting = greeting
