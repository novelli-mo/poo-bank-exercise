from datetime import date, datetime
from typing import List
from abc import ABC, abstractmethod


class Cliente:
    def __init__(self, endereco: str):
        self.endereco = endereco
        self.contas: List = []

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self, conta) -> None:
        self.contas.append(conta)


class PessoaFisica(Cliente):
    def __init__(self, cpf: str, nome: str, data_nascimento: date, **kw):
        super().__init__(**kw)
        self.cpf = cpf
        self.nome = nome
        self.data_nascimento = data_nascimento


class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar_transacao(self, transacao):
        self._transacoes.append({
            'tipo': transacao.__class__.__name__,
            'valor': transacao.valor,
            'dispatch_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })

    def carregar_historico(self, transacoes: list) -> None:
        self._transacoes.extend(transacoes)


class Conta:
    def __init__(self, numero: int, cliente, senha: str):
        self._saldo = 0.0
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = Historico()
        self._senha = senha

    @property
    def saldo(self) -> float:
        return self._saldo

    @saldo.setter
    def saldo(self, valor: float):
        if not isinstance(valor, (int, float)):
            raise TypeError('Saldo must be a number.')
        if valor < 0:
            raise ValueError('Saldo cannot be negative.')
        self._saldo = valor

    @property
    def numero(self) -> int:
        return self._numero

    @property
    def agencia(self) -> str:
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico
    
    @property
    def senha(self):
        return self._senha
    
    @senha.setter
    def senha(self, nova_senha: str):
        if nova_senha == self._senha:
            raise ValueError('The new password must be different from the current password.')
        self._senha = nova_senha

    @classmethod
    def nova_conta(cls, cliente, numero: int, **kw):
        return cls(numero=numero, cliente=cliente, **kw)

    def sacar(self, valor: float) -> bool:
        if (self._saldo >= valor) and (valor > 0):
            self._saldo -= valor
            return True
        print('Operation not allowed.')
        return False

    def depositar(self, valor: float) -> bool:
        if valor > 0:
            self._saldo += valor
            return True
        print('Operation not allowed.')
        return False


class ContaCorrente(Conta):
    def __init__(self, limite: float, limite_saques: int, **kw):
        super().__init__(**kw)
        self._limite = limite
        self._limite_saques = limite_saques

    @property
    def limite(self) -> float:
        return self._limite

    @property
    def limite_saques(self) -> int:
        return self._limite_saques

    def sacar(self, valor: float) -> bool:
        current_month = datetime.now().month
        saques_mes_atual = 0
        valor_sacado_mes_atual = 0.0

        for t in self.historico.transacoes:
            ts = datetime.strptime(t['dispatch_timestamp'], '%Y-%m-%d %H:%M:%S')
            if ts.month == current_month and t['tipo'] == 'Saque':
                saques_mes_atual += 1
                valor_sacado_mes_atual += float(t['valor'])

        limite_disponivel = self.limite - valor_sacado_mes_atual
        limite_saque_disponivel = self.limite_saques - saques_mes_atual

        if limite_saque_disponivel < 1:
            print('You are out of allowed withdraw operations this month.')
            return False
        elif valor > limite_disponivel:
            print('You are out of withdraw limit this month.')
            return False
        elif valor <= 0 or self._saldo < valor:
            print('Operation not allowed.')
            return False
        else:
            self._saldo -= valor
            return True


class Transacao(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def registrar(self, conta) -> bool:
        pass


class Deposito(Transacao):
    def __init__(self, valor: float):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta) -> bool:
        sucesso = conta.depositar(valor=self.valor)
        if sucesso:
            conta.historico.adicionar_transacao(self)
        return sucesso


class Saque(Transacao):
    def __init__(self, valor: float):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta) -> bool:
        sucesso = conta.sacar(valor=self.valor)
        if sucesso:
            conta.historico.adicionar_transacao(self)
        return sucesso
