// ============================================
// BACK-END - Regras de Negócio
// ============================================

const Backend = {
    // ----- REGRAS DE NEGÓCIO -----

    // 1. Cadastro de cliente com validação
    cadastrarCliente(nome, telefone) {
        if (!nome || nome.trim() === '') {
            return { sucesso: false, mensagem: 'Nome é obrigatório' };
        }
        if (!telefone || telefone.trim() === '') {
            return { sucesso: false, mensagem: 'Telefone é obrigatório' };
        }

        const cliente = Database.insertCliente(nome, telefone);
        return { sucesso: true, mensagem: 'Cliente cadastrado com sucesso!', dados: cliente };
    },

    // 2. Cadastro de veículo com validação
    cadastrarVeiculo(placa, modelo, cor, ano, tipo, tamanho) {
        if (!placa || placa.trim() === '') {
            return { sucesso: false, mensagem: 'Placa é obrigatória' };
        }
        if (!modelo || modelo.trim() === '') {
            return { sucesso: false, mensagem: 'Modelo é obrigatório' };
        }
        if (!cor || cor.trim() === '') {
            return { sucesso: false, mensagem: 'Cor é obrigatória' };
        }
        if (!ano || isNaN(ano) || ano < 1900 || ano > 2100) {
            return { sucesso: false, mensagem: 'Ano inválido' };
        }

        // Verifica se placa já existe
        const existente = Database.findVeiculoByPlaca(placa);
        if (existente) {
            return { sucesso: false, mensagem: `Placa ${placa} já está cadastrada` };
        }

        const veiculo = Database.insertVeiculo(placa, modelo, cor, ano, tipo, tamanho);
        return { sucesso: true, mensagem: 'Veículo cadastrado com sucesso!', dados: veiculo };
    },

    // 3. Ocupar vaga (com regras de preferencial)
    ocuparVaga(tipo, placa) {
        if (!placa || placa.trim() === '') {
            return { sucesso: false, mensagem: 'Placa é obrigatória' };
        }

        // Verifica se o veículo existe no cadastro
        const veiculo = Database.findVeiculoByPlaca(placa);
        if (!veiculo) {
            return { sucesso: false, mensagem: `Veículo com placa ${placa} não encontrado. Cadastre-o primeiro.` };
        }

        // Verifica se já está em alguma vaga
        const ocupadas = Database.findVagasOcupadas();
        const jaOcupa = ocupadas.find(v => v.placa === placa.trim().toUpperCase());
        if (jaOcupa) {
            return { sucesso: false, mensagem: `Veículo ${placa} já está ocupando uma vaga` };
        }

        // Regra: veículos grandes só podem ocupar vagas normais (exemplo)
        if (veiculo.tamanho === 'Grande' && tipo === 'preferencial') {
            return { sucesso: false, mensagem: 'Veículos grandes não podem ocupar vagas preferenciais' };
        }

        const vaga = Database.insertVaga(tipo, placa);
        if (!vaga) {
            return { sucesso: false, mensagem: `Veículo ${placa} já está em uma vaga` };
        }

        return { sucesso: true, mensagem: `Vaga ${tipo} ocupada com sucesso!`, dados: vaga };
    },

    // 4. Liberar vaga
    liberarVaga(placa) {
        if (!placa || placa.trim() === '') {
            return { sucesso: false, mensagem: 'Placa é obrigatória' };
        }

        const removido = Database.liberarVagaPorPlaca(placa);
        if (!removido) {
            return { sucesso: false, mensagem: `Nenhuma vaga encontrada para a placa ${placa}` };
        }

        return { sucesso: true, mensagem: `Vaga liberada para o veículo ${placa}` };
    },

    // 5. Remover cliente
    removerCliente(id) {
        const removido = Database.deleteCliente(id);
        if (!removido) {
            return { sucesso: false, mensagem: 'Cliente não encontrado' };
        }
        return { sucesso: true, mensagem: 'Cliente removido com sucesso' };
    },

    // 6. Remover veículo
    removerVeiculo(id) {
        // Verifica se o veículo está ocupando alguma vaga
        const veiculo = Database.findVeiculos().find(v => v.id === id);
        if (veiculo) {
            const ocupado = Database.findVagasOcupadas().find(v => v.placa === veiculo.placa);
            if (ocupado) {
                return { sucesso: false, mensagem: 'Não é possível remover: veículo está em uma vaga' };
            }
        }

        const removido = Database.deleteVeiculo(id);
        if (!removido) {
            return { sucesso: false, mensagem: 'Veículo não encontrado' };
        }
        return { sucesso: true, mensagem: 'Veículo removido com sucesso' };
    },

    // 7. Obter relatório
    obterRelatorio() {
        return Database.getRelatorio();
    },

    // 8. Buscar todos os dados (para o front-end)
    getAllData() {
        return {
            clientes: Database.findAllClientes(),
            veiculos: Database.findAllVeiculos(),
            vagas: Database.findVagasOcupadas()
        };
    }
};