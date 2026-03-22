import json
import os

DATA_FILE = 'mocked_data.json'

def _load() -> dict:
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def _save(data: dict) -> None:
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def salvar_cliente(pessoa) -> None:
    data = _load()
    data['clientes'].append({
        'cpf': pessoa.cpf,
        'nome': pessoa.nome,
        'data_nascimento': str(pessoa.data_nascimento),
        'endereco': pessoa.endereco
    })
    _save(data)


def carregar_clientes() -> list:
    return _load()['clientes']


def cpf_existe(cpf: str) -> bool:
    return any(c['cpf'] == cpf for c in carregar_clientes())

def salvar_conta(conta, tipo: str, cpf_cliente: str) -> None:
    data = _load()
    data['contas'].append({
        'numero': conta.numero,
        'agencia': conta.agencia,
        'tipo': tipo,
        'limite': getattr(conta, 'limite', 0.0),
        'limite_saques': getattr(conta, 'limite_saques', 0),
        'saldo': conta.saldo,           
        'cpf_cliente': cpf_cliente
    })
    _save(data)


def carregar_contas() -> list:
    return _load()['contas']


def atualizar_senha(numero_conta: int, nova_senha: str) -> None:
    data = _load()
    for conta in data['contas']:
        if conta['numero'] == numero_conta:
            conta['senha'] = nova_senha
            break
    _save(data)


def atualizar_saldo(numero_conta: int, novo_saldo: float) -> None:
    data = _load()
    for conta in data['contas']:
        if conta['numero'] == numero_conta:
            conta['saldo'] = round(novo_saldo, 2)
            break
    _save(data)


def proximo_numero_conta() -> int:
    contas = carregar_contas()
    if not contas:
        return 1
    return max(c['numero'] for c in contas) + 1


def salvar_transacao(transacao: dict, numero_conta: int) -> None:
    data = _load()
    data['transacoes'].append({**transacao, 'numero_conta': numero_conta})
    _save(data)


def carregar_transacoes(numero_conta: int) -> list:
    todas = _load()['transacoes']
    return [t for t in todas if t['numero_conta'] == numero_conta]
