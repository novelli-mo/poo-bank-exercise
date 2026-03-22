# poo-bank

A simple banking system built as an OOP exercise in Python, with a small Flask web interface on top.

---

## OOP Concepts Applied

* Classes, Objects, and Attributes: Every entity in the system is modeled as a class.

* Encapsulation + Property + Setters: Attributes that should not be changed freely from outside are set as private by naming convention. The access and changes to this attributes only happen through property and setters methods (the public interface of the object).

`@property` will allow us to get a private attribute, while `@<attr>.setter` adds a controlled write path with validation baked in, so changes only happen through controlled, validated paths.This is worked only as an initial idea in this project (for example, "saldo" attribute in Conta class has a setter method because we should not be able to change saldo as we want, but in this project I only implemented a simple validation of the value being above 0). In our flask app, when we need to set the saldo value for an account we use this setter method. 

If this was a real program, the value in adding this is for example: JSON has no concept of types, so nothing stops a saldo field from being saved as a string "250.50" instead of a float 250.50, or even null if something went wrong during a write. Without a setter, that value lands silently inside _saldo and your program will keep running with bad data that can cause wrong balances, wrong charges, or a crash. With the setter validating type and range at the moment the object is built, the program fails immediately at the exact point the bad data tries to enter, instead of quietly somewhere downstream.

* Inheritance + Abstraction

The child classes inherit all attributes and methods from the parent, and only add or override what is specific to them.

This is also done via abstract classes, that will create contracts on the child classes implementation.

* Class Methods: are methods that creates an instance of whatever class it is called on, without needing an existing instance.

## Modelling

```mermaid
classDiagram
    class Historico {
        +adicionar_transacao(transacao : Transacao)
    }
    class Transacao {
        <<interface>>
        +registrar(conta : Conta)*
    }
    class Deposito {
        - valor : float
    }
    class Saque {
        - valor : float
    }
    class Conta {
        - saldo : float
        - numero : int
        - agencia : str
        - cliente : Cliente
        - historico : Historico
        +saldo() float
        +nova_conta(cliente : Cliente, numero : int) Conta
        +sacar(valor : float) bool
        +depositar(valor : float) bool
    }
    class Cliente {
        - endereco : str
        - contas : list
        +realizar_transacao(conta : Conta, transacao : Transacao)
        +adicionar_conta(conta : Conta)
    }
    class ContaCorrente {
        - limite : float
        - limite_saques : int
    }
    class PessoaFisica {
        - cpf : str
        - nome : str
        - data_nascimento : date
    }

    Transacao <|.. Deposito : implements
    Transacao <|.. Saque : implements
    Conta *-- Historico : -historico 1
    Historico o-- Transacao : -transacoes *
    Cliente *-- Conta : -contas *
    Cliente --> Transacao : realiza *
    Conta <|-- ContaCorrente
    Cliente <|-- PessoaFisica
```


## How to Run

**1. Clone**
```bash
git clone <repo-url>
cd poo-bank
```

**2. Set the virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**4. Set up environment variables**

Create .env and set a random SECRET_KEY

**5. Set up initial data**

Copy `mocked_data/mocked_data.json` to `src/mocked_data.json` (or create mock data with the same structure).

```bash
cp mocked_data/mocked_data.json src/
```

This step is to be able to run the interface with a clear transaction history.

**6. Run **
```bash
cd src 
flask run
```

Open `http://127.0.0.1:5000` in your browser.
