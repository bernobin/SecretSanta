from typing import TypeAlias

JsonType: TypeAlias = (
    None | bool | int | float | str |
    list["JsonType"] |
    dict[str, "JsonType"]
)


SessionPostRequest = dict[str, JsonType]