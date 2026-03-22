def format_cpf(digits: str) -> str:
    d = digits.zfill(11)
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"
