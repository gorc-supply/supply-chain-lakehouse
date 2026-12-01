"""Stub de `exceptions` do dbt, só para o lint com o templater jinja do sqlfluff (sem dbt e sem conexão).
No lint as vars viram um placeholder ("item"), então validações de var não podem interromper a renderização."""


def raise_compiler_error(msg: str = "") -> str:  # noqa: ARG001 - mesma assinatura do dbt
    return ""


def warn(msg: str = "") -> str:  # noqa: ARG001
    return ""
