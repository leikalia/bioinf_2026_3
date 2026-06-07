from redun import task

redun_namespace = "variant_hw.hello"


@task()
def hello(name: str = "world") -> str:
    return f"Hello, {name}!"


@task()
def main() -> str:
    return hello("redun")
