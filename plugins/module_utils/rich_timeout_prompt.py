## The following has been originally authored by [miloszmat123](https://github.com/miloszmat123), from [their fork](https://github.com/miloszmat123/rich/commit/2cbbe2c8f6edbfa9d2c3831be557a4b8ac7605fe),
## while waiting for [their PR](https://github.com/Textualize/rich/pull/3615) to be merged upstream. Many thanks to them.
## A small fix has been added (`daemon=True`) while I was debugging its integration into RLO.

import threading
from typing import Any, TextIO

from rich.console import Console
from rich.prompt import Confirm, FloatPrompt, IntPrompt, InvalidResponse, Prompt, PromptError
from rich.text import TextType

class PromptTimeout(PromptError):
    pass

class TimeoutMixin:
    def __init__(self, *args: Any, timeout: float | None = None, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.timeout = timeout

    @classmethod
    def ask(cls, prompt: TextType = "", *, timeout: float | None = None,
            default: Any = ..., stream: TextIO | None = None, **kwargs: Any) -> Any:
        return cls(prompt, timeout=timeout, **kwargs)(default=default, stream=stream)

    def get_input(self, console: Console, prompt: TextType, password: bool,
                  stream: TextIO | None = None) -> str:
        result: list[str] = []
        finished = threading.Event()

        def read() -> None:
            try:
                result.append(console.input(prompt, password=password, stream=stream))
            finally:
                finished.set()

        threading.Thread(target=read, daemon=True).start()
        if not finished.wait(self.timeout):
            raise PromptTimeout("Prompt timed out.")
        return result[0] if result else ""

    def __call__(self, *, default: Any = ..., stream: TextIO | None = None) -> Any:
        while True:
            self.pre_prompt()
            prompt = self.make_prompt(default)
            try:
                value = self.get_input(self.console, prompt, self.password, stream=stream)
            except PromptTimeout as error:
                self.console.print(f"\n{error}")
                return None if default is ... else default
            if value == "" and default is not ...:
                return default
            try:
                return_value = self.process_response(value)
            except InvalidResponse as error:
                self.on_validate_error(value, error)
                continue
            return return_value


class TimedPrompt(TimeoutMixin, Prompt): pass
class TimedIntPrompt(TimeoutMixin, IntPrompt): pass
class TimedFloatPrompt(TimeoutMixin, FloatPrompt): pass
class TimedConfirm(TimeoutMixin, Confirm): pass
