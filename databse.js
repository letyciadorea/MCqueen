// ============================================
// BANCO DE DADOS (em memória)
// ============================================

const Database = {
    // Tabelas
    clientes: [],
    veiculos: [],
    vagas: [],

    // Contadores de ID
    _nextClienteId: 1,
    _nextVeiculoId: 1,
    _nextVagaId: 1,

    // ----- CLIENTES -----
    insertCliente(nome, telefone) {
        const cliente = {
            id: this._nextClienteId++,
            nome: nome.trim(),
            telefone: telefone.trim()
        };
        this.clientes.push(cliente);
        return cliente;
    },

    findAllClientes() {
        return this.clientes.slice();
    },

    deleteCliente(id) {
        const index = this.clientes.findIndex(c => c.id === id);
        if (index !== -1) {
            this.clientes.splice(index, 1);
            return true;
        }
        return false;
    },

    // ----- VEÍCULOS -----
    insertVeiculo(placa, modelo, cor, ano, tipo, tamanho) {
        const veiculo = {
            id: this._nextVeiculoId++,
            placa: placa.trim().toUpperCase(),
            modelo: modelo.trim(),
            cor: cor.trim(),
            ano: parseInt(ano),
            tipo: tipo,
            tamanho: tamanho
        };
        this.veiculos.push(veiculo);
        return veiculo;
    },

    findAllVeiculos() {
        return this.veiculos.slice();
    },

    deleteVeiculo(id) {
        const index = this.veiculos.findIndex(v => v.id === id);
        if (index !== -1) {
            this.veiculos.splice(index, 1);
            return true;
        }
        return false;
    },

    findVeiculoByPlaca(placa) {
        return this.veiculos.find(v => v.placa === placa.trim().toUpperCase());
    },

    // ----- VAGAS -----
    insertVaga(tipo, placa) {
        // Verifica se a placa já está ocupando alguma vaga
        const ocupada = this.vagas.find(v => v.placa === placa.trim().toUpperCase() && v.ocupada === true);
        if (ocupada) {
            return null; // Placa já ocupada
        }

        const vaga = {
            id: this._nextVagaId++,
            tipo: tipo,
            placa: placa.trim().toUpperCase(),
            ocupada: true
        };
        this.vagas.push(vaga);
        return vaga;
    },

    findAllVagas() {
        return this.vagas.slice();
    },

    findVagasOcupadas() {
        return this.vagas.filter(v => v.ocupada === true);
    },

    liberarVaga(id) {
        const index = this.vagas.findIndex(v => v.id === id && v.ocupada === true);
        if (index !== -1) {
            this.vagas.splice(index, 1);
            return true;
        }
        return false;
    },

    liberarVagaPorPlaca(placa) {
        const index = this.vagas.findIndex(v => v.placa === placa.trim().toUpperCase() && v.ocupada === true);
        if (index !== -1) {
            this.vagas.splice(index, 1);
            return true;
        }
        return false;
    },

    // ----- RELATÓRIOS -----
    getRelatorio() {
        const vagasOcupadas = this.findVagasOcupadas();
        const pref = vagasOcupadas.filter(v => v.tipo === 'preferencial').length;
        const norm = vagasOcupadas.filter(v => v.tipo === 'normal').length;
        const placas = vagasOcupadas.map(v => v.placa).join(', ');

        return {
            totalClientes: this.clientes.length,
            totalVeiculos: this.veiculos.length,
            totalVagasOcupadas: vagasOcupadas.length,
            preferenciais: pref,
            normais: norm,
            placas: placas || '—'
        };
    },

    // ----- RESET (para testes) -----
    reset() {
        this.clientes = [];
        this.veiculos = [];
        this.vagas = [];
        this._nextClienteId = 1;
        this._nextVeiculoId = 1;
        this._nextVagaId = 1;
    }
};