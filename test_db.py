import sqlite3

def verificar_banco():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Verifica todas as tabelas
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tabelas = cursor.fetchall()
    print("📋 Tabelas no banco:")
    for tabela in tabelas:
        print(f"  - {tabela[0]}")
    
    # Verifica clientes
    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()
    print(f"\n👤 Clientes cadastrados: {len(clientes)}")
    for cliente in clientes:
        print(f"  ID: {cliente[0]}, Nome: {cliente[1]}, Telefone: {cliente[2]}, Plano: {cliente[3]}")
    
    # Verifica veículos
    cursor.execute("SELECT * FROM veiculos")
    veiculos = cursor.fetchall()
    print(f"\n🚗 Veículos cadastrados: {len(veiculos)}")
    for veiculo in veiculos:
        print(f"  ID: {veiculo[0]}, Cliente ID: {veiculo[1]}, Placa: {veiculo[2]}, Modelo: {veiculo[3]}")
    
    # Verifica registros
    cursor.execute("SELECT * FROM registros")
    registros = cursor.fetchall()
    print(f"\n📝 Registros: {len(registros)}")
    for registro in registros:
        print(f"  ID: {registro[0]}, Placa: {registro[1]}, Entrada: {registro[3]}, Saída: {registro[4] or 'Aberto'}")
    
    conn.close()

if __name__ == "__main__":
    verificar_banco()