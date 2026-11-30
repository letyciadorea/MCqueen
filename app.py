from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime
from math import ceil
import os

app = Flask(__name__)
DB_NAME = "database.db"

AGORA_SQL = "(datetime('now','localtime'))"  # data/hora local gravada pelo próprio banco

def coluna_existe(cursor, tabela, coluna):
    cursor.execute(f"PRAGMA table_info({tabela})")
    return any(c[1] == coluna for c in cursor.fetchall())

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Tabela de Clientes
    cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            tipo_plano TEXT DEFAULT 'Rotativo',
            data_cadastro DATETIME DEFAULT {AGORA_SQL}
        )
    ''')

    # Tabela de Veículos
    cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS veiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_cliente INTEGER,
            placa TEXT UNIQUE NOT NULL,
            modelo TEXT,
            cor TEXT,
            tipo TEXT,
            data_cadastro DATETIME DEFAULT {AGORA_SQL},
            FOREIGN KEY(id_cliente) REFERENCES clientes(id)
        )
    ''')

    # Tabela de Registros (entrada/saída do cliente + carro)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_cliente INTEGER,
            placa TEXT NOT NULL,
            tipo_vaga TEXT,
            entrada DATETIME NOT NULL,
            saida DATETIME,
            valor_pago REAL,
            FOREIGN KEY(id_cliente) REFERENCES clientes(id)
        )
    ''')

    # Migração: bancos antigos ganham as colunas novas sem perder dados
    # (ALTER TABLE no SQLite não aceita DEFAULT não-constante, por isso sem default aqui)
    if not coluna_existe(cursor, 'registros', 'id_cliente'):
        cursor.execute("ALTER TABLE registros ADD COLUMN id_cliente INTEGER REFERENCES clientes(id)")
    if not coluna_existe(cursor, 'clientes', 'data_cadastro'):
        cursor.execute("ALTER TABLE clientes ADD COLUMN data_cadastro DATETIME")
    if not coluna_existe(cursor, 'veiculos', 'data_cadastro'):
        cursor.execute("ALTER TABLE veiculos ADD COLUMN data_cadastro DATETIME")

    conn.commit()
    conn.close()
    print("✅ Banco de dados pronto!")

# Inicializa o banco de dados
init_db()

# CONFIGURAÇÃO DE PREÇOS
PRECO_HORA = 10.00
PRECO_DIARIA = 60.00

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/relatorios_page')
def relatorios_page():
    return render_template('relatorios.html')

# ==================== ROTA DE TESTE ====================
@app.route('/api/teste', methods=['GET', 'POST'])
def teste_api():
    if request.method == 'POST':
        print("📥 Teste POST recebido!")
        print("Dados:", request.json)
        return jsonify({
            "status": "sucesso", 
            "mensagem": "API está funcionando!", 
            "dados_recebidos": request.json
        })
    else:
        return jsonify({
            "status": "sucesso", 
            "mensagem": "API GET está funcionando!"
        })

# ==================== API: Registrar Entrada de Veículo ====================
@app.route('/api/entrada', methods=['POST'])
def entrada_veiculo():
    try:
        dados = request.json
        print(f"📥 Entrada recebida: {dados}")
        
        placa = dados.get('placa', '').strip().upper()
        tipo_vaga = dados.get('tipo_vaga', 'Normal')
        
        if not placa:
            return jsonify({"status": "erro", "mensagem": "Placa é obrigatória!"}), 400
        
        hora_entrada = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Verifica se o veículo já está no pátio
        cursor.execute("SELECT id FROM registros WHERE placa = ? AND saida IS NULL", (placa,))
        if cursor.fetchone():
            conn.close()
            return jsonify({"status": "erro", "mensagem": f"Veículo {placa} já está no pátio!"}), 400
        
        # Descobre o cliente dono do veículo (se estiver cadastrado)
        cursor.execute("SELECT id_cliente FROM veiculos WHERE placa = ?", (placa,))
        v = cursor.fetchone()
        id_cliente = v[0] if v else None

        cursor.execute("INSERT INTO registros (id_cliente, placa, tipo_vaga, entrada) VALUES (?, ?, ?, ?)", 
                       (id_cliente, placa, tipo_vaga, hora_entrada))
        conn.commit()
        conn.close()
        
        print(f"✅ Entrada registrada: {placa} às {hora_entrada}")
        return jsonify({"status": "sucesso", "mensagem": f"Entrada da placa {placa} registrada às {hora_entrada}!"})
    
    except Exception as e:
        print(f"❌ Erro na entrada: {str(e)}")
        return jsonify({"status": "erro", "mensagem": f"Erro interno: {str(e)}"}), 500

# ==================== API: Registrar Saída ====================
@app.route('/api/saida', methods=['POST'])
def saida_veiculo():
    try:
        dados = request.json
        print(f"📥 Saída recebida: {dados}")
        
        placa = dados.get('placa', '').strip().upper()
        
        if not placa:
            return jsonify({"status": "erro", "mensagem": "Placa é obrigatória!"}), 400
        
        hora_saida = datetime.now()
        hora_saida_str = hora_saida.strftime('%Y-%m-%d %H:%M:%S')

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, entrada FROM registros WHERE placa = ? AND saida IS NULL ORDER BY id DESC LIMIT 1", (placa,))
        registro = cursor.fetchone()

        if not registro:
            conn.close()
            return jsonify({"status": "erro", "mensagem": "Placa não encontrada ou já saiu."}), 404

        reg_id, entrada_str = registro
        entrada = datetime.strptime(entrada_str, '%Y-%m-%d %H:%M:%S')
        
        duracao = hora_saida - entrada
        horas = max(1, ceil(duracao.total_seconds() / 3600))
        
        valor_total = horas * PRECO_HORA
        if valor_total > PRECO_DIARIA:
            valor_total = PRECO_DIARIA

        cursor.execute("UPDATE registros SET saida = ?, valor_pago = ? WHERE id = ?", 
                      (hora_saida_str, valor_total, reg_id))
        conn.commit()
        conn.close()

        print(f"✅ Saída registrada: {placa} - {horas}h - R$ {valor_total:.2f}")
        
        return jsonify({
            "status": "sucesso",
            "mensagem": f"Saída liberada. Tempo: {horas}h. Valor a pagar: R$ {valor_total:.2f}"
        })
    
    except Exception as e:
        print(f"❌ Erro na saída: {str(e)}")
        return jsonify({"status": "erro", "mensagem": f"Erro interno: {str(e)}"}), 500

# ==================== API: Cadastrar Cliente e Veículo ====================
@app.route('/api/cadastro', methods=['POST'])
def cadastrar_cliente_veiculo():
    try:
        dados = request.json
        print(f"📥 Cadastro recebido: {dados}")
        
        nome = dados.get('nome', '').strip()
        placa = dados.get('placa', '').strip().upper()
        
        if not nome:
            return jsonify({"status": "erro", "mensagem": "Nome do cliente é obrigatório!"}), 400
        
        if not placa:
            return jsonify({"status": "erro", "mensagem": "Placa do veículo é obrigatória!"}), 400
        
        telefone = dados.get('telefone', '').strip()
        plano = dados.get('plano', 'Rotativo')
        modelo = dados.get('modelo', '').strip()
        cor = dados.get('cor', '').strip()
        tipo = dados.get('tipo', 'Normal')
        agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM veiculos WHERE placa = ?", (placa,))
        if cursor.fetchone():
            conn.close()
            return jsonify({"status": "erro", "mensagem": f"Placa {placa} já está cadastrada!"}), 400
        
        cursor.execute(
            "INSERT INTO clientes (nome, telefone, tipo_plano, data_cadastro) VALUES (?, ?, ?, ?)", 
            (nome, telefone, plano, agora)
        )
        cliente_id = cursor.lastrowid
        print(f"✅ Cliente inserido ID: {cliente_id}")
        
        cursor.execute(
            "INSERT INTO veiculos (id_cliente, placa, modelo, cor, tipo, data_cadastro) VALUES (?, ?, ?, ?, ?, ?)", 
            (cliente_id, placa, modelo, cor, tipo, agora)
        )
        conn.commit()
        conn.close()
        
        print(f"✅ Cadastro completo: {nome} - {placa}")
        return jsonify({
            "status": "sucesso", 
            "mensagem": f"Cliente {nome} e veículo {placa} cadastrados com sucesso!"
        })
    
    except sqlite3.IntegrityError as e:
        print(f"❌ Erro de integridade: {str(e)}")
        return jsonify({"status": "erro", "mensagem": "Erro de integridade: verifique se a placa é única."}), 400
    
    except Exception as e:
        print(f"❌ Erro no cadastro: {str(e)}")
        return jsonify({"status": "erro", "mensagem": f"Erro interno: {str(e)}"}), 500

# ==================== API: Relatório ====================
@app.route('/api/relatorio', methods=['GET'])
def obter_relatorio():
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT r.placa, c.nome, r.tipo_vaga, r.entrada, r.saida, r.valor_pago
            FROM registros r
            LEFT JOIN clientes c ON c.id = r.id_cliente
            ORDER BY r.entrada DESC
        """)
        dados = cursor.fetchall()
        conn.close()

        def fmt(dt):
            return datetime.strptime(dt, '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y %H:%M:%S')

        relatorio = []
        for placa, nome, tipo_vaga, entrada, saida, valor in dados:
            permanencia = "-"
            if saida:
                seg = int((datetime.strptime(saida, '%Y-%m-%d %H:%M:%S') -
                           datetime.strptime(entrada, '%Y-%m-%d %H:%M:%S')).total_seconds())
                permanencia = f"{seg // 3600}h {(seg % 3600) // 60}min"
            relatorio.append({
                "placa": placa,
                "cliente": nome or "Não cadastrado",
                "tipo_vaga": tipo_vaga,
                "entrada": fmt(entrada),
                "saida": fmt(saida) if saida else "No pátio",
                "permanencia": permanencia,
                "valor": f"R$ {valor:.2f}" if valor else "-"
            })
        
        print(f"📊 Relatório gerado: {len(relatorio)} registros")
        return jsonify(relatorio)
    
    except Exception as e:
        print(f"❌ Erro no relatório: {str(e)}")
        return jsonify({"status": "erro", "mensagem": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)