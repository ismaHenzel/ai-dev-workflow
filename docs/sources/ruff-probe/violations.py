import asyncio
import datetime
import logging
import os
import sqlite3
import subprocess
import time
from typing import Optional

import requests

logger = logging.getLogger(__name__)


def no_hints(a, b):
    return a + b


def old_optional(value: Optional[str]) -> Optional[str]:
    return value


def prints(value: str) -> None:
    print(value)


def eager_log(attempt: int) -> None:
    logger.info(f"retry {attempt}")
    logging.info("root logger")


def blind(value: str) -> int:
    try:
        return int(value)
    except Exception:
        return 0


def bare(value: str) -> int:
    try:
        return int(value)
    except:
        return 0


def no_cause(value: str) -> int:
    try:
        return int(value)
    except ValueError:
        raise RuntimeError("bad")


def vanilla() -> None:
    raise Exception("boom")


def shell(cmd: str) -> None:
    subprocess.run(cmd, shell=True, check=True)
    os.system(cmd)


def sql(conn: sqlite3.Connection, name: str) -> None:
    conn.execute("SELECT * FROM users WHERE name = '%s'" % name)
    conn.execute(f"SELECT * FROM users WHERE name = '{name}'")


def no_timeout(url: str) -> str:
    return requests.get(url).text


def naive() -> datetime.datetime:
    return datetime.datetime.now()


def pairs(a: list[int], b: list[int]) -> list[tuple[int, int]]:
    return list(zip(a, b))


def mutable_default(items: list[int] = []) -> list[int]:
    return items


def none_cmp(value: str | None) -> bool:
    return value != None


def append_loop(values: list[int]) -> list[int]:
    result = []
    for value in values:
        if value > 0:
            result.append(value * 2)
    return result


async def blocking(url: str) -> str:
    time.sleep(1)
    with open("/tmp/x") as handle:
        handle.read()
    return requests.get(url, timeout=5).text


def flag(value: str, strict: bool = False) -> str:
    return value


def bare_generic(data: dict) -> list:
    return list(data)


async def gather_all(urls: list[str]) -> None:
    await asyncio.gather(*[asyncio.sleep(1) for _ in urls])
