from flask import render_template, request, redirect, url_for, flash, session
from app import app
import storage
from utils import format_cpf
from main import Cliente, ContaCorrente, Deposito, Saque


@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        cpf_digits = request.form['cpf'].strip()
        senha = request.form['senha']

        cpf = format_cpf(cpf_digits)

        contas = storage.carregar_contas()
        conta_data = next(
            (c for c in contas
             if c['cpf_cliente'] == cpf
             and c.get('senha') == senha),
            None
        )

        if not conta_data:
            flash('CPF ou senha incorretos.', 'error')
            return redirect(url_for('login'))

        clientes = storage.carregar_clientes()
        cliente_data = next((c for c in clientes if c['cpf'] == cpf), None)
        
        conta_session = {k: v for k, v in conta_data.items() if k != 'senha'}
        session['conta'] = conta_session
        session['cliente'] = cliente_data
        return redirect(url_for('dashboard'))

    return render_template('index.html')


@app.route('/dashboard')
def dashboard():
    if 'conta' not in session:
        return redirect(url_for('login'))

    numero_conta = session['conta']['numero']
    contas = storage.carregar_contas()
    conta_data = next((c for c in contas if c['numero'] == numero_conta), None)
    session['conta'] = conta_data

    transacoes = storage.carregar_transacoes(numero_conta)
    return render_template('dashboard.html', conta=conta_data, cliente=session['cliente'], transacoes=transacoes)


@app.route('/transacao', methods=['POST'])
def fazer_transacao():
    if 'conta' not in session:
        return redirect(url_for('login'))

    numero_conta = session['conta']['numero']
    valor = float(request.form['valor'])
    tipo = request.form['tipo']

    contas = storage.carregar_contas()
    conta_data = next((c for c in contas if c['numero'] == numero_conta), None)

    cliente_temp = Cliente(endereco='')
    conta = ContaCorrente.nova_conta(
        cliente=cliente_temp,
        numero=numero_conta,
        limite=float(conta_data['limite']),
        limite_saques=int(conta_data['limite_saques']),
        senha=conta_data['senha']
    )
    conta.saldo = float(conta_data['saldo'])

    conta.historico.carregar_historico(storage.carregar_transacoes(numero_conta))

    transacao = Deposito(valor) if tipo == 'Deposito' else Saque(valor)
    sucesso = transacao.registrar(conta)

    if sucesso:
        storage.atualizar_saldo(numero_conta, conta.saldo)
        storage.salvar_transacao(conta.historico.transacoes[-1], numero_conta)
        flash(f'{tipo} de R${valor:.2f} realizado. Novo saldo: R${conta.saldo:.2f}', 'success')
    else:
        flash(f'{tipo} de R${valor:.2f} recusado. Verifique saldo ou limite de saques.', 'error')

    return redirect(url_for('dashboard'))


@app.route('/trocar-senha', methods=['POST'])
def trocar_senha():
    if 'conta' not in session:
        return redirect(url_for('login'))

    numero_conta = session['conta']['numero']
    nova_senha = request.form['nova_senha']

    contas = storage.carregar_contas()
    conta_data = next((c for c in contas if c['numero'] == numero_conta), None)

    cliente_temp = Cliente(endereco='')
    conta = ContaCorrente.nova_conta(
        cliente=cliente_temp,
        numero=numero_conta,
        limite=float(conta_data['limite']),
        limite_saques=int(conta_data['limite_saques']),
        senha=conta_data['senha']
    )

    try:
        conta.senha = nova_senha
    except ValueError as e:
        flash(str(e), 'error')
        return redirect(url_for('dashboard'))

    storage.atualizar_senha(numero_conta, conta.senha)
    session['conta']['senha'] = conta.senha
    flash('Senha alterada com sucesso!', 'success')
    return redirect(url_for('dashboard'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
